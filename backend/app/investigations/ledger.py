"""Typed trial scope and admissible records for the bounded verifier."""

import json
from enum import StrEnum
from hashlib import sha256

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.court.verdict import Gate, GateStatus
from app.verification.boundary import BoundaryCriterion, Verification


def fingerprint(payload: dict) -> str:
    return sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


class CriterionVersion(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    revision: int = Field(ge=1)
    digest: str
    value: BoundaryCriterion
    policy_version: str | None = None
    verifier_profile: str = "comparison"

    @model_validator(mode="after")
    def check_digest(self):
        payload = self.model_dump(mode="json", exclude={"digest"})
        if self.verifier_profile == "comparison":
            payload.pop("verifier_profile")
        if fingerprint(payload) != self.digest:
            raise ValueError("Criterion fingerprint mismatch.")
        return self

    @classmethod
    def confirmed(
        cls, value: BoundaryCriterion, revision: int, policy_version: str | None, verifier_profile: str = "comparison",
    ):
        payload = {"revision": revision, "value": value.model_dump(mode="json"), "policy_version": policy_version}
        if verifier_profile != "comparison":
            payload["verifier_profile"] = verifier_profile
        return cls(
            revision=revision, value=value, policy_version=policy_version, verifier_profile=verifier_profile,
            digest=fingerprint(payload),
        )


class TrialEnvelope(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    case_id: str
    mode: str
    criterion: CriterionVersion
    additional_criteria: tuple[CriterionVersion, ...] = ()
    schema_version: int = 1


class Revision(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    source: str
    content_hash: str
    source_path: str | None = None
    parent_id: str | None = None

    @model_validator(mode="after")
    def check_hash(self):
        if sha256(self.source.encode("utf-8")).hexdigest() != self.content_hash:
            raise ValueError("Source fingerprint mismatch.")
        return self


class OracleTier(StrEnum):
    CONFIRMED_CRITERION = "O2"
    DETERMINISTIC_CHECK = "O3"
    PROPOSED = "O4"


class RunStatus(StrEnum):
    COMPLETED = "COMPLETED"
    NOT_RUN = "NOT_RUN"
    EXECUTION_FAILED = "EXECUTION_FAILED"
    UNSUPPORTED = "UNSUPPORTED"


class EvidenceRecord(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    trial_id: str
    revision_id: str
    content_hash: str
    criterion_digest: str
    gate_id: str
    source_line: int | None
    tool: str
    summary: str
    oracle: OracleTier
    run_status: RunStatus
    observation: GateStatus


def record_verification(trial: TrialEnvelope, revision: Revision, report: Verification) -> tuple[EvidenceRecord, ...]:
    if report.revision_id != revision.id or report.content_hash != revision.content_hash:
        raise ValueError("Verifier report references different source.")
    by_gate = {evidence_id: gate for gate in report.gates for evidence_id in gate.evidence_ids}
    records: list[EvidenceRecord] = []
    for evidence in report.evidence:
        if evidence.revision_id != revision.id or evidence.content_hash != revision.content_hash:
            raise ValueError("Verifier observation references different source.")
        gate = by_gate.get(evidence.id)
        records.append(EvidenceRecord(
            id=evidence.id, trial_id=trial.id, revision_id=revision.id, content_hash=revision.content_hash,
            criterion_digest=trial.criterion.digest, gate_id=gate.id if gate else "diagnostic",
            source_line=evidence.source_line, tool=evidence.tool, summary=evidence.summary,
            oracle=OracleTier.CONFIRMED_CRITERION if gate and gate.id == "boundary" else OracleTier.DETERMINISTIC_CHECK,
            run_status=RunStatus.COMPLETED if gate else RunStatus.UNSUPPORTED,
            observation=gate.status if gate else GateStatus.UNKNOWN,
        ))
    return tuple(records)


def resolve_gates(
    trial: TrialEnvelope, revision: Revision, proposed: tuple[Gate, ...], records: tuple[EvidenceRecord, ...],
) -> tuple[Gate, ...]:
    by_id = {item.id: item for item in records}
    if len(by_id) != len(records):
        raise ValueError("Duplicate ledger identifier.")
    if len({gate.id for gate in proposed}) != len(proposed):
        raise ValueError("Duplicate gate identifier.")
    resolved = []
    for gate in proposed:
        matched = [
            item for item_id in gate.evidence_ids
            if (item := by_id.get(item_id)) is not None
            and item.trial_id == trial.id and item.revision_id == revision.id
            and item.content_hash == revision.content_hash and item.criterion_digest == trial.criterion.digest
            and item.gate_id == gate.id and item.run_status is RunStatus.COMPLETED
            and item.oracle in {OracleTier.CONFIRMED_CRITERION, OracleTier.DETERMINISTIC_CHECK}
            and item.observation is gate.status
        ]
        if matched and len(matched) == len(gate.evidence_ids):
            resolved.append(gate)
        else:
            resolved.append(gate.model_copy(update={"status": GateStatus.UNKNOWN, "evidence_ids": ()}))
    return tuple(resolved)


class TrialLedger(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    trial: TrialEnvelope
    revisions: tuple[Revision, ...]
    evidence: tuple[EvidenceRecord, ...]

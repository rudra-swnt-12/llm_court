"""Construct a minimal, redacted report from a sealed case."""

from pydantic import BaseModel

from app.court.verdict import Gate
from app.investigations.ledger import CriterionVersion, EvidenceRecord
from app.investigations.models import Investigation
from app.verification.boundary import BoundaryCriterion


class RevisionSummary(BaseModel):
    revision_id: str
    content_hash: str
    outcome: str
    gates: tuple[Gate, ...]


class RedactedReport(BaseModel):
    case_id: str
    supersedes_id: str | None
    mode: str
    scope: BoundaryCriterion
    criterion_version: int | None
    additional_criteria: tuple[CriterionVersion, ...] = ()
    revisions: tuple[RevisionSummary, ...]
    evidence: tuple[EvidenceRecord, ...]
    synthetic_deliberation: bool


def create_report(
    case: Investigation, version: CriterionVersion | None, evidence: tuple[EvidenceRecord, ...],
    additional_criteria: tuple[CriterionVersion, ...] = (),
) -> RedactedReport:
    result = case.result or {}
    # Explicit allowlist. Neither advisory text, prompts, raw candidate source nor model profiles are copied.
    return RedactedReport(
        case_id=case.id, supersedes_id=case.supersedes_id, mode=case.request["mode"],
        scope=BoundaryCriterion.model_validate(case.request["criterion"]),
        criterion_version=version.revision if version else None, additional_criteria=additional_criteria,
        revisions=tuple(RevisionSummary.model_validate(item) for item in result.get("candidates", ())),
        evidence=evidence, synthetic_deliberation=bool(result.get("deliberation", {}).get("synthetic")),
    )

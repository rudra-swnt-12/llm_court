from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session
from uuid_utils import uuid7

from app.court.lex import MAX_PRECEDENT_CANDIDATES, Precedent
from app.court.verdict import GateStatus
from app.investigations.contracts import request_from_snapshot
from app.investigations.ledger import (
    CriterionVersion,
    EvidenceRecord,
    OracleTier,
    Revision,
    RunStatus,
    TrialEnvelope,
    TrialLedger,
)
from app.investigations.models import (
    Investigation,
    InvestigationTrial,
    PrecedentExclusion,
    TrialObservation,
    TrialRevision,
)


def persisted_envelope(db: Session, case: Investigation) -> TrialEnvelope:
    row = db.get(InvestigationTrial, case.id)
    if row is None:
        request = request_from_snapshot(case.request)
        version = CriterionVersion.confirmed(
            request.criterion, 2 if case.supersedes_id else 1, request.policy_version, request.verifier_profile,
        )
        row = InvestigationTrial(
            case_id=case.id, id=str(uuid7()), criterion=version.model_dump(mode="json"),
            additional_criteria=[
                CriterionVersion.confirmed(item, version.revision, request.policy_version, request.verifier_profile)
                .model_dump(mode="json") for item in request.additional_criteria
            ],
        )
        db.add(row)
    return TrialEnvelope(
        id=row.id, case_id=case.id, mode=case.request["mode"], criterion=CriterionVersion.model_validate(row.criterion),
        additional_criteria=tuple(CriterionVersion.model_validate(item) for item in row.additional_criteria or ()),
    )


def store_ledger(db: Session, trial: TrialEnvelope, data: dict) -> None:
    revisions = tuple(Revision.model_validate(revision) for revision in data["revisions"])
    evidence = tuple(EvidenceRecord.model_validate(item) for item in data["evidence"])
    by_revision = {revision.id: revision.content_hash for revision in revisions}
    allowed_criteria = {item.digest for item in (trial.criterion, *trial.additional_criteria)}
    if len(by_revision) != len(revisions) or any(
        item.trial_id != trial.id or item.criterion_digest not in allowed_criteria
        or item.content_hash != by_revision.get(item.revision_id) for item in evidence
    ):
        raise ValueError("Cannot publish ledger entries outside the confirmed trial scope.")
    db.add_all(
        TrialRevision(trial_id=trial.id, id=revision.id, payload=revision.model_dump(mode="json"))
        for revision in revisions
    )
    db.flush()
    db.add_all(
        TrialObservation(trial_id=trial.id, id=item.id, revision_id=item.revision_id, payload=item.model_dump(mode="json"))
        for item in evidence
    )


def read_ledger(db: Session, case: Investigation) -> TrialLedger | None:
    row = db.get(InvestigationTrial, case.id)
    if row is None:
        return None
    revisions = db.scalars(
        select(TrialRevision).where(TrialRevision.trial_id == row.id).order_by(TrialRevision.id)
    )
    evidence = db.scalars(
        select(TrialObservation).where(TrialObservation.trial_id == row.id).order_by(TrialObservation.id)
    )
    return TrialLedger(
        trial=TrialEnvelope(
            id=row.id, case_id=case.id, mode=case.request["mode"],
            criterion=CriterionVersion.model_validate(row.criterion),
            additional_criteria=tuple(CriterionVersion.model_validate(item) for item in row.additional_criteria or ()),
        ),
        revisions=tuple(Revision.model_validate(revision.payload) for revision in revisions),
        evidence=tuple(EvidenceRecord.model_validate(item.payload) for item in evidence),
    )


def eligible_precedents(db: Session, scope: TrialEnvelope) -> tuple[Precedent, ...]:
    """Read independently published bounded observations, never legacy case text."""
    owner = select(Investigation.owner_id).where(Investigation.id == scope.case_id).scalar_subquery()
    replaced = select(Investigation.supersedes_id).where(
        Investigation.owner_id == owner,
        Investigation.supersedes_id.is_not(None), Investigation.state == "completed",
    )
    rows = db.execute(
        select(TrialObservation, InvestigationTrial, TrialRevision)
        .join(InvestigationTrial, TrialObservation.trial_id == InvestigationTrial.id)
        .join(Investigation, InvestigationTrial.case_id == Investigation.id)
        .join(TrialRevision, (TrialObservation.trial_id == TrialRevision.trial_id)
              & (TrialObservation.revision_id == TrialRevision.id))
        .where(Investigation.owner_id == owner, Investigation.state == "completed", InvestigationTrial.case_id != scope.case_id)
        .where(InvestigationTrial.case_id.not_in(replaced))
        .where(~select(PrecedentExclusion.trial_id).where(
            PrecedentExclusion.trial_id == TrialObservation.trial_id,
            PrecedentExclusion.evidence_id == TrialObservation.id,
        ).exists())
        .where(InvestigationTrial.criterion["value"]["first_input"].as_integer() == scope.criterion.value.first_input)
        .where(InvestigationTrial.criterion["value"]["last_input"].as_integer() == scope.criterion.value.last_input)
        .where(InvestigationTrial.criterion["value"]["inclusive_upper"].as_integer()
               == scope.criterion.value.inclusive_upper)
        .where(TrialObservation.payload["gate_id"].as_string() == "boundary")
        .where(TrialObservation.payload["run_status"].as_string() == RunStatus.COMPLETED.value)
        .where(TrialObservation.payload["oracle"].as_string() == OracleTier.CONFIRMED_CRITERION.value)
        .where(TrialObservation.payload["observation"].as_string().in_((GateStatus.PASS.value, GateStatus.FAIL.value)))
        .order_by(InvestigationTrial.case_id.desc(), TrialObservation.id).limit(MAX_PRECEDENT_CANDIDATES)
    )
    records = []
    for item, trial, artifact in rows:
        try:
            record = EvidenceRecord.model_validate(item.payload)
            criterion = CriterionVersion.model_validate(trial.criterion)
            revision = Revision.model_validate(artifact.payload)
        except ValidationError:
            continue
        if (
            record.id != item.id
            or record.revision_id != item.revision_id
            or revision.id != artifact.id
            or record.run_status is not RunStatus.COMPLETED
            or record.oracle is not OracleTier.CONFIRMED_CRITERION
            or record.observation is GateStatus.UNKNOWN
            or record.trial_id != trial.id
            or record.criterion_digest != criterion.digest
            or record.revision_id != revision.id
            or record.content_hash != revision.content_hash
        ):
            continue
        records.append(Precedent(
            case_id=trial.case_id, revision_id=record.revision_id,
            evidence_id=record.id, evidence_label=record.observation, function=criterion.value.function,
            first_input=criterion.value.first_input, last_input=criterion.value.last_input,
            inclusive_upper=criterion.value.inclusive_upper,
        ))
    return tuple(records)

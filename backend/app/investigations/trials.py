from sqlalchemy import select
from sqlalchemy.orm import Session
from uuid_utils import uuid7

from app.investigations.contracts import InvestigationRequest
from app.investigations.ledger import (
    CriterionVersion,
    EvidenceRecord,
    Revision,
    TrialEnvelope,
    TrialLedger,
)
from app.investigations.models import (
    Investigation,
    InvestigationTrial,
    TrialObservation,
    TrialRevision,
)


def persisted_envelope(db: Session, case: Investigation) -> TrialEnvelope:
    row = db.get(InvestigationTrial, case.id)
    if row is None:
        payload = {key: value for key, value in case.request.items() if key != "appeal"}
        request = InvestigationRequest.model_validate(payload)
        version = CriterionVersion.confirmed(request.criterion, 2 if case.supersedes_id else 1, request.policy_version)
        row = InvestigationTrial(case_id=case.id, id=str(uuid7()), criterion=version.model_dump(mode="json"))
        db.add(row)
    return TrialEnvelope(
        id=row.id, case_id=case.id, mode=case.request["mode"], criterion=CriterionVersion.model_validate(row.criterion),
    )


def store_ledger(db: Session, trial: TrialEnvelope, data: dict) -> None:
    revisions = tuple(Revision.model_validate(revision) for revision in data["revisions"])
    evidence = tuple(EvidenceRecord.model_validate(item) for item in data["evidence"])
    by_revision = {revision.id: revision.content_hash for revision in revisions}
    if len(by_revision) != len(revisions) or any(
        item.trial_id != trial.id or item.criterion_digest != trial.criterion.digest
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
        ),
        revisions=tuple(Revision.model_validate(revision.payload) for revision in revisions),
        evidence=tuple(EvidenceRecord.model_validate(item.payload) for item in evidence),
    )

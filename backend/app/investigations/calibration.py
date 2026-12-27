"""Keep snapshots frozen before assessments and publish labels with the verified trial."""

import ast

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.accounts.models import LEGACY_OWNER
from app.court.deliberation import MODELS, Deliberation
from app.court.reliability import WINDOW, ReliabilitySnapshot, snapshot
from app.court.verdict import GateStatus
from app.investigations.ledger import (
    EvidenceRecord,
    OracleTier,
    Revision,
    RunStatus,
    TrialEnvelope,
    fingerprint,
)
from app.investigations.models import CalibrationObservation, Investigation
from app.services.gateway import Decision, ModelRef


def model_key(model: ModelRef) -> str:
    return fingerprint({"objective": "bounded-functional", **model.model_dump(mode="json")})


def previous_profiles(db: Session, owner_id: str = LEGACY_OWNER) -> tuple[ReliabilitySnapshot, ...]:
    return tuple(snapshot(model, tuple(db.scalars(
        select(CalibrationObservation.correct)
        .where(CalibrationObservation.owner_id == owner_id, CalibrationObservation.model_key == model_key(model))
        .order_by(CalibrationObservation.trial_id.desc(), CalibrationObservation.cluster_key)
        .limit(WINDOW)
    ))) for model in MODELS)


def cluster_key(trial: TrialEnvelope, revision: Revision) -> str:
    tree = ast.parse(revision.source)
    return fingerprint({
        "program_ast": ast.dump(tree, include_attributes=False),
        "criterion": trial.criterion.value.model_dump(mode="json"),
    })


def record_labels(db: Session, trial: TrialEnvelope, deliberation: dict, ledger: dict) -> None:
    locked = Deliberation.model_validate(deliberation)
    if not locked.synthetic or locked.disclosure != "LOCKED":
        return
    owner_id = db.scalar(select(Investigation.owner_id).where(Investigation.id == trial.case_id))
    if owner_id is None:
        return
    revisions = {item["id"]: Revision.model_validate(item) for item in ledger["revisions"]}
    verified = {}
    for item in ledger["evidence"]:
        evidence = EvidenceRecord.model_validate(item)
        revision = revisions.get(evidence.revision_id)
        if (
            revision is not None and evidence.trial_id == trial.id
            and evidence.criterion_digest == trial.criterion.digest and evidence.content_hash == revision.content_hash
            and evidence.gate_id == "boundary" and evidence.oracle is OracleTier.CONFIRMED_CRITERION
            and evidence.run_status is RunStatus.COMPLETED and evidence.observation is not GateStatus.UNKNOWN
        ):
            verified[evidence.revision_id] = evidence
    identities = {f"J{index}": profile.model for index, profile in enumerate(locked.profiles, 1)}

    for item in locked.judgements:
        if item.decision is Decision.ABSTAIN or item.revision_id not in verified:
            continue
        evidence = verified[item.revision_id]
        identity = identities.get(item.assessor)
        if identity is None or not identity.synthetic:
            continue
        record = CalibrationObservation(
            owner_id=owner_id, model_key=model_key(identity), cluster_key=cluster_key(trial, revisions[item.revision_id]),
            trial_id=trial.id, evidence_id=evidence.id,
            correct=(item.decision is Decision.SUPPORT) == (evidence.observation is GateStatus.PASS),
        )
        # Competing trials may resolve the same correlated cluster. Keep the first label.
        try:
            with db.begin_nested():
                db.add(record)
        except IntegrityError:
            if db.get(CalibrationObservation, (owner_id, record.model_key, record.cluster_key)) is None:
                raise

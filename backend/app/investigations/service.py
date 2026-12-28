import json
from dataclasses import dataclass
from hashlib import sha256
from time import time

from sqlalchemy import case as sql_case
from sqlalchemy import func, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from uuid_utils import uuid7

from app.accounts.models import LEGACY_OWNER
from app.community.models import CommunityEntry
from app.core.config import settings
from app.court.lex import Precedent
from app.court.reliability import ReliabilitySnapshot
from app.investigations.advisory import (
    LegacyAdvice,
    LegacyAdviceConflict,
    matching_advice,
)
from app.investigations.agent_graph import GraphInputs, run_graph
from app.investigations.calibration import record_labels
from app.investigations.contracts import (
    AppealRequest,
    InvestigationRequest,
    Mode,
    State,
    TrialAction,
    TrialProfile,
)
from app.investigations.ledger import (
    TrialEnvelope,
)
from app.investigations.models import (
    Investigation,
    InvestigationEvent,
    InvestigationTrial,
    TrialCheckpoint,
    TrialFiling,
    TrialObservation,
)
from app.investigations.trials import persisted_envelope, store_ledger

LEASE_SECONDS = 30
MAX_CLAIM_ATTEMPTS = 3


class IdempotencyConflict(Exception):
    pass


@dataclass(frozen=True)
class Claim:
    case_id: str
    epoch: int
    request: dict
    trial: TrialEnvelope


def add_event(db: Session, case: Investigation, kind: str, summary: str) -> None:
    db.add(InvestigationEvent(
        case_id=case.id, sequence=case.sequence, timestamp=int(time()), kind=kind, summary=summary,
    ))


class AppealConflict(Exception):
    pass


def submit(
    db: Session,
    request: InvestigationRequest,
    key: str,
    *,
    owner_id: str = LEGACY_OWNER,
    supersedes_id: str | None = None,
    appeal_reason: str | None = None,
    appeal_category: str = "corrected_criterion",
    appeal_target: str | None = None,
) -> Investigation:
    payload = request.model_dump(mode="json")
    if request.legacy_case_id is not None:
        if owner_id != LEGACY_OWNER:
            raise LegacyAdviceConflict("Legacy advice is unavailable for this account.")
        payload["legacy_advice"] = matching_advice(db, request.legacy_case_id, request.candidates[0]).model_dump(
            mode="json",
        )
    else:
        payload.pop("legacy_case_id")
    if not request.additional_criteria:
        payload.pop("additional_criteria")
    if request.trial_profile is TrialProfile.SUMMARY:
        payload.pop("trial_profile")
    if request.advisory_call_cap is None:
        payload.pop("advisory_call_cap")
    if not request.offline_deliberation:
        payload.pop("offline_deliberation")
    if request.verifier_profile == "comparison":
        payload.pop("verifier_profile")
    if supersedes_id is not None:
        payload["appeal"] = {"supersedes_id": supersedes_id, "reason": appeal_reason}
        if appeal_category != "corrected_criterion":
            payload["appeal"].update({"category": appeal_category, "target_id": appeal_target})
    digest = sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    case = Investigation(
        id=str(uuid7()), owner_id=owner_id, supersedes_id=supersedes_id, idempotency_key=key, request_hash=digest, request=payload,
        state=State.AWAITING_CONFIRMATION, sequence=1, claim_epoch=0,
    )
    try:
        db.add(case)
        db.flush()
        if supersedes_id is None:
            add_event(db, case, "case.opened", "Review and confirm the declared verification criterion.")
        else:
            add_event(db, case, "appeal.opened", "Review the corrected criterion. The prior verdict is retained.")
        db.commit()
    except IntegrityError:
        db.rollback()
        existing = db.scalar(select(Investigation).where(Investigation.owner_id == owner_id, Investigation.idempotency_key == key))
        if existing is None:
            if supersedes_id is not None and db.scalar(
                select(Investigation.id).where(Investigation.supersedes_id == supersedes_id)
            ) is not None:
                raise AppealConflict("This outcome already has a successor.") from None
            raise
        if existing.request_hash != digest:
            raise IdempotencyConflict from None
        return existing
    return case


def open_appeal(db: Session, case_id: str, data: AppealRequest, key: str, owner_id: str = LEGACY_OWNER) -> Investigation | None:
    previous = db.get(Investigation, case_id)
    if previous is None or previous.owner_id != owner_id:
        return None
    if previous.state != State.COMPLETED or previous.supersedes_id is not None:
        raise AppealConflict("Request a single appeal from the completed original case.")
    payload = previous.request.copy()
    payload.pop("legacy_advice", None)
    if data.category == "corrected_criterion":
        if previous.request["mode"] not in (Mode.AUDIT, Mode.COMPARE):
            raise AppealConflict("Corrected-criterion appeals are available for completed Audit and Compare cases.")
        criteria = [payload["criterion"], *payload.get("additional_criteria", [])]
        position = data.criterion_number - 1
        if position >= len(criteria):
            raise AppealConflict("The appealed criterion does not exist in the prior trial.")
        criterion = criteria[position].copy()
        if criterion["inclusive_upper"] == data.inclusive_upper:
            raise AppealConflict("The corrected upper limit must change the confirmed criterion.")
        criterion["inclusive_upper"] = data.inclusive_upper
        criteria[position] = criterion
        payload["criterion"] = criteria[0]
        if len(criteria) > 1:
            payload["additional_criteria"] = criteria[1:]
    elif data.category == "evidence_review":
        trial = db.get(InvestigationTrial, case_id)
        if trial is None or db.get(TrialObservation, (trial.id, data.target_id)) is None:
            raise AppealConflict("The evidence is not part of the prior trial.")
    else:
        filing = db.get(TrialFiling, data.target_id)
        if filing is None or filing.case_id != case_id or filing.payload["kind"] != "objection":
            community = db.get(CommunityEntry, data.target_id)
            if (community is None or community.case_id != case_id or community.kind != "objection"
                    or community.state != "ACCEPTED" or community.hidden):
                raise AppealConflict("An accepted objection from the prior trial is required.")
    return submit(
        db, InvestigationRequest.model_validate(payload), key, owner_id=owner_id, supersedes_id=previous.id, appeal_reason=data.reason,
        appeal_category=data.category, appeal_target=data.target_id,
    )


class AdmissionDenied(ValueError):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status


def lock_admission(db: Session) -> None:
    if settings.SERVERLESS_EXECUTION:
        # Serialize short admission and claim transactions across function instances.
        db.execute(select(func.pg_advisory_xact_lock(181713084)))


def check_admission(db: Session, case: Investigation, *, first_confirmation: bool) -> None:
    active = Investigation.state.in_((State.QUEUED, State.RUNNING, State.PAUSED))
    if db.scalar(select(Investigation.id).where(
        active, Investigation.owner_id == case.owner_id, Investigation.id != case.id,
    ).limit(1)):
        raise AdmissionDenied(409, "Finish or cancel your current investigation before starting another.")
    if not first_confirmation:
        return
    if (db.scalar(select(func.count()).select_from(Investigation).where(active)) or 0) >= settings.SERVERLESS_MAX_ACTIVE:
        raise AdmissionDenied(429, "The investigation queue is full. Try again after a case finishes.")
    today = (int(time()) // 86400) * 86400
    events = select(func.count()).select_from(InvestigationEvent).where(
        InvestigationEvent.kind == "criteria.confirmed", InvestigationEvent.timestamp >= today,
    )
    if (db.scalar(events) or 0) >= settings.SERVERLESS_DAILY_CASES:
        raise AdmissionDenied(429, "The shared investigation limit has been reached. Try again after midnight UTC.")
    own_events = events.join(Investigation, Investigation.id == InvestigationEvent.case_id).where(
        Investigation.owner_id == case.owner_id,
    )
    if (db.scalar(own_events) or 0) >= settings.SERVERLESS_DAILY_OWNER_CASES:
        raise AdmissionDenied(429, "Your daily investigation limit has been reached. Try again after midnight UTC.")


def confirm(db: Session, case_id: str) -> Investigation | None:
    if settings.SERVERLESS_EXECUTION:
        lock_admission(db)
        current = db.get(Investigation, case_id, populate_existing=True)
        if current is not None and current.state == State.AWAITING_CONFIRMATION:
            check_admission(db, current, first_confirmation=True)
    case = db.scalar(
        update(Investigation)
        .where(Investigation.id == case_id, Investigation.state == State.AWAITING_CONFIRMATION)
        .values(state=State.QUEUED, sequence=Investigation.sequence + 1)
        .returning(Investigation)
    )
    if case is not None:
        persisted_envelope(db, case)
        add_event(db, case, "criteria.confirmed", "Criterion confirmed. Verification queued.")
        db.commit()
        return case
    return db.get(Investigation, case_id)


class InvalidTrialTransition(ValueError):
    pass


CONTROL_TRANSITIONS = {
    TrialAction.PAUSE: ((State.QUEUED, State.RUNNING), State.PAUSED, "trial.paused"),
    TrialAction.RESUME: ((State.PAUSED,), State.QUEUED, "trial.resumed"),
    TrialAction.CANCEL: (
        (State.AWAITING_CONFIRMATION, State.QUEUED, State.PAUSED, State.RUNNING), State.CANCELLED, "trial.cancelled",
    ),
}


def control_trial(db: Session, case_id: str, action: TrialAction) -> Investigation | None:
    allowed, destination, event = CONTROL_TRANSITIONS[action]
    if settings.SERVERLESS_EXECUTION and action is TrialAction.RESUME:
        lock_admission(db)
        current = db.get(Investigation, case_id, populate_existing=True)
        if current is not None and current.state == State.PAUSED:
            check_admission(db, current, first_confirmation=False)
    case = db.scalar(
        update(Investigation).where(Investigation.id == case_id, Investigation.state.in_(allowed))
        .values(state=destination, lease_deadline=None, available_at=None, sequence=Investigation.sequence + 1)
        .returning(Investigation)
    )
    if case is None:
        current = db.get(Investigation, case_id)
        if current is not None and current.state != destination:
            raise InvalidTrialTransition("The investigation is no longer in a controllable state.")
        return current

    if destination is State.CANCELLED:
        trial = db.get(InvestigationTrial, case_id)
        if trial is not None:
            checkpoint = db.get(TrialCheckpoint, trial.id)
            if checkpoint is not None:
                db.delete(checkpoint)
    add_event(db, case, event, f"Owner action recorded. Investigation is {destination.value}.")
    db.commit()
    return case


def acquire(db: Session, now: int) -> Claim | None:
    lock_admission(db)
    if settings.SERVERLESS_EXECUTION:
        running = db.scalar(select(func.count()).select_from(Investigation).where(
            Investigation.state == State.RUNNING, Investigation.lease_deadline > now,
        ))
        if (running or 0) >= settings.SERVERLESS_MAX_RUNNING:
            db.rollback()
            return None
    expired = (Investigation.state == State.RUNNING) & (Investigation.lease_deadline <= now)
    due = (Investigation.state == State.QUEUED) & or_(
        Investigation.available_at.is_(None), Investigation.available_at <= now,
    )
    eligible = due | expired
    candidate = (
        select(Investigation.id).where(eligible).order_by(Investigation.id).limit(1)
        .with_for_update(skip_locked=True).scalar_subquery()
    )
    case = db.scalar(
        update(Investigation).where(Investigation.id == candidate, eligible)
        .values(
            state=State.RUNNING, lease_deadline=now + LEASE_SECONDS, available_at=None,
            interrupted_leases=sql_case(
                (expired, Investigation.interrupted_leases + 1), else_=Investigation.interrupted_leases,
            ),
            claim_epoch=Investigation.claim_epoch + 1, sequence=Investigation.sequence + 1,
        )
        .returning(Investigation)
    )
    if case is None:
        db.rollback()
        return None
    if case.interrupted_leases >= MAX_CLAIM_ATTEMPTS:
        case.state = State.FAILED
        case.lease_deadline = None
        add_event(db, case, "trial.failed", "Verification stopped after repeated expired worker leases.")
        db.commit()
        return None
    add_event(db, case, "trial.started", "A worker reserved this verification.")
    claim = Claim(case.id, case.claim_epoch, case.request, persisted_envelope(db, case))
    db.commit()
    return claim


def yield_claim(db: Session, claim: Claim, now: int, resume_at: int | None) -> bool:
    case = db.scalar(
        update(Investigation).where(
            Investigation.id == claim.case_id, Investigation.state == State.RUNNING,
            Investigation.claim_epoch == claim.epoch, Investigation.lease_deadline > now,
        ).values(
            state=State.QUEUED, lease_deadline=None, available_at=resume_at, interrupted_leases=0,
            sequence=Investigation.sequence + 1,
        ).returning(Investigation)
    )
    if case is None:
        db.rollback()
        return False
    message = ("Waiting for provider capacity before continuation." if resume_at is not None
               else "The saved investigation is queued for its next execution unit.")
    add_event(db, case, "trial.continuation.queued", message)
    db.commit()
    return True


def prepare_completion(db: Session, claim: Claim, now: int, result: dict) -> bool:
    """Seal completed stage work before publication. A replacement lease may reuse it."""
    case = db.scalar(
        select(Investigation).where(
            Investigation.id == claim.case_id, Investigation.state == State.RUNNING,
            Investigation.claim_epoch == claim.epoch, Investigation.lease_deadline > now,
        ).with_for_update()
    )
    if case is None:
        db.rollback()
        return False
    if db.get(TrialCheckpoint, claim.trial.id) is None:
        db.add(TrialCheckpoint(trial_id=claim.trial.id, result=result))
        case.sequence += 1
        add_event(db, case, "trial.prepared", "The worker sealed a result awaiting publication.")
    db.commit()
    return True


def prepared_result(db: Session, claim: Claim) -> dict | None:
    checkpoint = db.get(TrialCheckpoint, claim.trial.id)
    return checkpoint.result if checkpoint is not None else None


def complete(db: Session, claim: Claim, now: int, result: dict | None) -> bool:
    status = State.COMPLETED if result is not None else State.FAILED
    snapshot = {key: value for key, value in result.items() if key != "ledger"} if result is not None else None
    case = db.scalar(
        update(Investigation)
        .where(
            Investigation.id == claim.case_id, Investigation.state == State.RUNNING,
            Investigation.claim_epoch == claim.epoch, Investigation.lease_deadline > now,
        )
        .values(state=status, result=snapshot, lease_deadline=None, sequence=Investigation.sequence + 1)
        .returning(Investigation)
    )
    if case is None:
        db.rollback()
        return False
    if result is None:
        add_event(db, case, "trial.failed", "The verification worker could not produce a result.")
    else:
        if "ledger" in result:
            ledger = result["ledger"]
            store_ledger(db, claim.trial, ledger)
            if "deliberation" in result:
                record_labels(db, claim.trial, result["deliberation"], ledger)
        add_event(db, case, "trial.completed", "Verification and scoped adjudication were recorded.")
    checkpoint = db.get(TrialCheckpoint, claim.trial.id)
    if checkpoint is not None:
        db.delete(checkpoint)
    db.commit()
    return True


def verify_request(
    request: InvestigationRequest, trial: TrialEnvelope | None = None, precedents: tuple[Precedent, ...] = (),
    profiles: tuple[ReliabilitySnapshot, ...] = (),
    legacy_advice: LegacyAdvice | None = None,
    *,
    counterfactuals: bool = True,
    assessment_purpose: str = "development",
) -> dict:
    """Run the same graph used by the worker, without a persistence callback."""
    return run_graph(GraphInputs(
        request=request, trial=trial, precedents=precedents, profiles=profiles, legacy_advice=legacy_advice,
        counterfactuals=counterfactuals, assessment_purpose=assessment_purpose,
    ))

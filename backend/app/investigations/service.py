import json
from dataclasses import dataclass
from difflib import unified_diff
from hashlib import sha256
from time import time

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from uuid_utils import uuid7

from app.court.provenance import derive_provenance
from app.court.verdict import Outcome, adjudicate
from app.investigations.contracts import (
    AppealRequest,
    InvestigationRequest,
    Mode,
    State,
)
from app.investigations.ledger import (
    CriterionVersion,
    EvidenceRecord,
    Revision,
    TrialEnvelope,
    record_verification,
    resolve_gates,
)
from app.investigations.models import Investigation, InvestigationEvent
from app.investigations.trials import persisted_envelope, store_ledger
from app.verification.boundary import propose_boundary_repair, verify_boundary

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
    supersedes_id: str | None = None,
    appeal_reason: str | None = None,
) -> Investigation:
    payload = request.model_dump(mode="json")
    if supersedes_id is not None:
        payload["appeal"] = {"supersedes_id": supersedes_id, "reason": appeal_reason}
    digest = sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    case = Investigation(
        id=str(uuid7()), supersedes_id=supersedes_id, idempotency_key=key, request_hash=digest, request=payload,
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
        existing = db.scalar(select(Investigation).where(Investigation.idempotency_key == key))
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


def open_appeal(db: Session, case_id: str, data: AppealRequest, key: str) -> Investigation | None:
    previous = db.get(Investigation, case_id)
    if previous is None:
        return None
    if previous.state != State.COMPLETED or previous.supersedes_id is not None:
        raise AppealConflict("Request a single appeal from the completed original case.")
    if previous.request["mode"] not in (Mode.AUDIT, Mode.COMPARE):
        raise AppealConflict("Corrected-criterion appeals are available for completed Audit and Compare cases.")
    payload = previous.request.copy()
    criterion = payload["criterion"].copy()
    if criterion["inclusive_upper"] == data.inclusive_upper:
        raise AppealConflict("The corrected upper limit must change the confirmed criterion.")
    criterion["inclusive_upper"] = data.inclusive_upper
    payload["criterion"] = criterion
    return submit(
        db, InvestigationRequest.model_validate(payload), key, supersedes_id=previous.id, appeal_reason=data.reason,
    )


def confirm(db: Session, case_id: str) -> Investigation | None:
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


def acquire(db: Session, now: int) -> Claim | None:
    eligible = (Investigation.state == State.QUEUED) | (
        (Investigation.state == State.RUNNING) & (Investigation.lease_deadline <= now)
    )
    candidate = (
        select(Investigation.id).where(eligible).order_by(Investigation.id).limit(1)
        .with_for_update(skip_locked=True).scalar_subquery()
    )
    case = db.scalar(
        update(Investigation).where(Investigation.id == candidate, eligible)
        .values(
            state=State.RUNNING, lease_deadline=now + LEASE_SECONDS,
            claim_epoch=Investigation.claim_epoch + 1, sequence=Investigation.sequence + 1,
        )
        .returning(Investigation)
    )
    if case is None:
        db.rollback()
        return None
    if case.claim_epoch > MAX_CLAIM_ATTEMPTS:
        case.state = State.FAILED
        case.lease_deadline = None
        add_event(db, case, "trial.failed", "Verification stopped after repeated expired worker leases.")
        db.commit()
        return None
    add_event(db, case, "trial.started", "A worker reserved this verification.")
    claim = Claim(case.id, case.claim_epoch, case.request, persisted_envelope(db, case))
    db.commit()
    return claim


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
        add_event(db, case, "trial.completed", "Verification and scoped adjudication were recorded.")
    db.commit()
    return True


def verify_request(request: InvestigationRequest, trial: TrialEnvelope | None = None) -> dict:
    sources = list(request.candidates)
    criterion = request.criterion
    if request.mode is Mode.GENERATE:
        sources.append(f"def {criterion.function}(value):\n    return value <= {criterion.inclusive_upper}\n")
    reports = [
        verify_boundary(source, f"REV-{index:03d}", criterion, policy_review=request.mode is Mode.POLICY_REVIEW)
        for index, source in enumerate(sources, start=1)
    ]
    result: dict = {}
    if request.mode is Mode.REPAIR:
        repaired = propose_boundary_repair(sources[0], criterion, reports[0])
        if repaired is not None:
            diff = unified_diff(
                sources[0].splitlines(keepends=True), repaired.splitlines(keepends=True),
                fromfile="original.py", tofile="repaired.py",
            )
            result["patch"] = "".join(
                line if line.endswith("\n") else f"{line}\n\\ No newline at end of file\n"
                for line in diff
            )
            sources.append(repaired)
            reports.append(verify_boundary(repaired, "REV-002", criterion))
        else:
            result["repair_note"] = "The verified case did not support an automatic boundary repair."
    if request.mode is Mode.POLICY_REVIEW:
        result["policy_version"] = request.policy_version
    scope = trial or TrialEnvelope(
        id="offline", case_id="offline", mode=request.mode,
        criterion=CriterionVersion.confirmed(request.criterion, 1, request.policy_version),
    )
    if scope.criterion.value != request.criterion or scope.criterion.policy_version != request.policy_version:
        raise ValueError("Verification requires the exact confirmed criterion.")
    revisions: list[Revision] = []
    records: list[EvidenceRecord] = []
    candidates = []
    for index, (report, source) in enumerate(zip(reports, sources, strict=True)):
        revision = Revision(
            id=report.revision_id, content_hash=report.content_hash, source=source,
            source_path=request.source_path if index == 0 or request.mode is Mode.REPAIR else None,
            parent_id=revisions[0].id if index and request.mode is Mode.REPAIR else None,
        )
        evidence = record_verification(scope, revision, report)
        gates = resolve_gates(scope, revision, report.gates, evidence)
        report = report.model_copy(update={"gates": gates, "outcome": adjudicate(gates)})
        reports[index] = report
        revisions.append(revision)
        records.extend(evidence)
        candidates.append({
            **report.model_dump(mode="json"), "source": source, "source_path": revision.source_path,
            "provenance": derive_provenance(report),
        })
    result["candidates"] = candidates
    if trial is not None:
        result["ledger"] = {
            "revisions": [revision.model_dump(mode="json") for revision in revisions],
            "evidence": [item.model_dump(mode="json") for item in records],
        }
    if request.mode is Mode.COMPARE:
        passed = [report.revision_id for report in reports if report.outcome is Outcome.ACQUITTED]
        failed = sum(report.outcome is Outcome.REVISION_REQUIRED for report in reports)
        preference = None
        if len(passed) == 1 and failed == len(reports) - 1:
            preference = passed[0]
            summary = "One candidate passed the declared checks and all others failed a mandatory check."
        elif len(passed) == len(reports):
            summary = "All candidates passed the declared checks. The evidence supports no preference."
        elif failed == len(reports):
            summary = "Every candidate failed a mandatory check."
        else:
            summary = "The available evidence supports no preference."
        result["comparison"] = {"preferred_revision": preference, "summary": summary}
    return result

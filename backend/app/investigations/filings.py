"""Owner annotations preserve the published result. Formal review creates a successor."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from uuid_utils import uuid7

from app.investigations.contracts import State
from app.investigations.models import (
    Investigation,
    InvestigationTrial,
    PrecedentExclusion,
    TrialFiling,
)
from app.investigations.service import add_event
from app.investigations.trials import read_ledger


class FilingRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    kind: Literal["objection", "counterargument"]
    target_kind: Literal["revision", "evidence", "argument", "filing"]
    target_id: str = Field(min_length=1, max_length=180)
    statement: str = Field(min_length=1, max_length=1200)


class OwnerFiling(FilingRequest):
    id: str
    authority: Literal["OWNER_STATEMENT"] = "OWNER_STATEMENT"


class InvalidationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    evidence_id: str = Field(min_length=1, max_length=140)
    reason: str = Field(min_length=1, max_length=800)


class Invalidation(InvalidationRequest):
    trial_id: str


class FilingConflict(ValueError):
    pass


def sealed_case(db: Session, case_id: str) -> Investigation | None:
    return db.scalar(select(Investigation).where(
        Investigation.id == case_id, Investigation.state == State.COMPLETED,
    ).with_for_update())


def list_filings(db: Session, case_id: str) -> tuple[OwnerFiling, ...]:
    rows = db.scalars(select(TrialFiling).where(TrialFiling.case_id == case_id).order_by(TrialFiling.id))
    return tuple(OwnerFiling(id=row.id, **row.payload) for row in rows)


def file_statement(db: Session, case_id: str, request: FilingRequest, key: str) -> OwnerFiling | None:
    case = sealed_case(db, case_id)
    if case is None:
        return None
    existing = db.scalar(select(TrialFiling).where(TrialFiling.case_id == case_id, TrialFiling.idempotency_key == key))
    payload = request.model_dump(mode="json")
    if existing:
        if existing.payload != payload:
            raise FilingConflict("The idempotency key belongs to a different filing.")
        return OwnerFiling(id=existing.id, **payload)
    ledger = read_ledger(db, case)
    targets = {
        "revision": {item.id for item in ledger.revisions} if ledger else set(),
        "evidence": {item.id for item in ledger.evidence} if ledger else set(),
        "argument": {
            item["id"] for candidate in (case.result or {}).get("candidates", [])
            for item in candidate.get("argumentation", {}).get("arguments", [])
        },
        "filing": {item.id for item in list_filings(db, case_id) if item.kind == "objection"},
    }
    if (request.kind == "counterargument") != (request.target_kind == "filing"):
        raise FilingConflict("Counterarguments must target an objection; objections must target a trial artifact.")
    if request.target_id not in targets[request.target_kind]:
        raise FilingConflict("The referenced item does not belong to this case.")
    row = TrialFiling(id=str(uuid7()), case_id=case_id, idempotency_key=key, payload=payload)
    db.add(row)
    case.sequence += 1
    add_event(db, case, f"trial.{request.kind}.filed", "An owner statement was filed without changing the sealed verdict.")
    db.commit()
    return OwnerFiling(id=row.id, **payload)


def invalidate_precedent(db: Session, case_id: str, request: InvalidationRequest) -> Invalidation | None:
    case = sealed_case(db, case_id)
    if case is None:
        return None
    ledger = read_ledger(db, case)
    if ledger is None or not any(item.id == request.evidence_id for item in ledger.evidence):
        raise FilingConflict("The evidence does not belong to this trial.")
    trial = db.get(InvestigationTrial, case_id)
    assert trial is not None
    existing = db.get(PrecedentExclusion, (trial.id, request.evidence_id))
    if existing:
        if existing.reason != request.reason:
            raise FilingConflict("This evidence already has an immutable invalidation.")
        return Invalidation(trial_id=trial.id, **request.model_dump())
    db.add(PrecedentExclusion(trial_id=trial.id, evidence_id=request.evidence_id, reason=request.reason))
    case.sequence += 1
    add_event(db, case, "precedent.invalidated", "A retained observation was excluded from future precedent retrieval.")
    db.commit()
    return Invalidation(trial_id=trial.id, **request.model_dump())

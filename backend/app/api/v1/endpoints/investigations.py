import json
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth import require_owner
from app.db.session import get_db
from app.investigations.contracts import AppealRequest, InvestigationRequest
from app.investigations.ledger import TrialLedger
from app.investigations.models import Investigation, InvestigationEvent
from app.investigations.service import (
    AppealConflict,
    IdempotencyConflict,
    confirm,
    open_appeal,
    submit,
)
from app.investigations.trials import read_ledger

router = APIRouter(prefix="/cases", dependencies=[Depends(require_owner)])
Database = Annotated[Session, Depends(get_db)]
IdempotencyKey = Annotated[str, Header(min_length=1, max_length=128, pattern="^[!-~]+$")]


def serialize(case: Investigation) -> dict:
    return {
        "id": case.id, "state": case.state, "sequence": case.sequence,
        "request": case.request,
        "result": case.result,
        "supersedes_id": case.supersedes_id,
    }


@router.post("", status_code=202)
def create_case(
    request: InvestigationRequest,
    db: Database,
    idempotency_key: IdempotencyKey,
):
    try:
        return serialize(submit(db, request, idempotency_key))
    except IdempotencyConflict:
        raise HTTPException(409, "Idempotency key already belongs to another request.") from None


@router.post("/{case_id}/criteria/confirm", status_code=202)
def confirm_criteria(case_id: UUID, db: Database):
    case = confirm(db, str(case_id))
    if case is None:
        raise HTTPException(404, "Investigation not found.")
    return serialize(case)


@router.post("/{case_id}/appeals", status_code=202)
def create_appeal(case_id: UUID, request: AppealRequest, db: Database, idempotency_key: IdempotencyKey):
    try:
        appeal = open_appeal(db, str(case_id), request, idempotency_key)
    except IdempotencyConflict:
        raise HTTPException(409, "Idempotency key already belongs to another request.") from None
    except AppealConflict as error:
        raise HTTPException(409, str(error)) from None
    if appeal is None:
        raise HTTPException(404, "Investigation not found.")
    return serialize(appeal)


@router.get("/{case_id}")
def get_case(case_id: UUID, db: Database):
    case = db.get(Investigation, str(case_id))
    if case is None:
        raise HTTPException(404, "Investigation not found.")
    return serialize(case)


@router.get("/{case_id}/trial")
def get_trial(case_id: UUID, db: Database) -> TrialLedger:
    case = db.get(Investigation, str(case_id))
    if case is None or (ledger := read_ledger(db, case)) is None:
        raise HTTPException(404, "Confirmed trial not found.")
    return ledger


@router.get("/{case_id}/events")
def stream_events(
    case_id: UUID,
    db: Database,
    last_event_id: Annotated[int, Header(ge=0)] = 0,
):
    case = db.get(Investigation, str(case_id))
    if case is None:
        raise HTTPException(404, "Investigation not found.")
    if last_event_id > case.sequence:
        raise HTTPException(409, "Event cursor is ahead of this investigation.")
    events = db.scalars(
        select(InvestigationEvent)
        .where(InvestigationEvent.case_id == str(case_id), InvestigationEvent.sequence > last_event_id)
        .order_by(InvestigationEvent.sequence)
    )
    frames = []
    for event in events:
        payload = json.dumps({
            "event_id": f"{case_id}:{event.sequence}", "case_id": str(case_id),
            "sequence": event.sequence, "type": event.kind, "summary": event.summary,
            "timestamp": event.timestamp, "schema_version": 1, "synthetic": False,
        })
        frames.append(f"id: {event.sequence}\nevent: {event.kind}\ndata: {payload}\n\n")
    return StreamingResponse(iter(frames), media_type="text/event-stream", headers={"Cache-Control": "no-store"})

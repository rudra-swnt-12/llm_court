import asyncio
from time import monotonic
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.core.auth import require_owner
from app.db.session import SessionLocal, get_db
from app.investigations.advisory import LegacyAdviceConflict
from app.investigations.contracts import (
    AppealRequest,
    InvestigationRequest,
    TrialControl,
)
from app.investigations.events import TrialEvent
from app.investigations.export import RedactedReport, create_report
from app.investigations.filings import (
    FilingConflict,
    FilingRequest,
    Invalidation,
    InvalidationRequest,
    OwnerFiling,
    file_statement,
    invalidate_precedent,
    list_filings,
)
from app.investigations.graph_view import TrialGraphView, project_graph
from app.investigations.intelligence import InvestigationIntelligence
from app.investigations.ledger import TrialLedger
from app.investigations.models import Investigation, InvestigationEvent
from app.investigations.service import (
    AppealConflict,
    IdempotencyConflict,
    InvalidTrialTransition,
    confirm,
    control_trial,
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
        "request": {key: value for key, value in case.request.items() if key != "legacy_advice"},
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
    except LegacyAdviceConflict as error:
        raise HTTPException(422, str(error)) from None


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
    except LegacyAdviceConflict as error:
        raise HTTPException(422, str(error)) from None
    except AppealConflict as error:
        raise HTTPException(409, str(error)) from None
    if appeal is None:
        raise HTTPException(404, "Investigation not found.")
    return serialize(appeal)


@router.post("/{case_id}/control", status_code=202)
def apply_control(case_id: UUID, request: TrialControl, db: Database):
    try:
        case = control_trial(db, str(case_id), request.action)
    except InvalidTrialTransition as error:
        raise HTTPException(409, str(error)) from None
    if case is None:
        raise HTTPException(404, "Investigation not found.")
    return serialize(case)


@router.get("/{case_id}/filings")
def get_filings(case_id: UUID, db: Database) -> tuple[OwnerFiling, ...]:
    if db.get(Investigation, str(case_id)) is None:
        raise HTTPException(404, "Investigation not found.")
    return list_filings(db, str(case_id))


@router.post("/{case_id}/filings", status_code=201)
def submit_filing(case_id: UUID, request: FilingRequest, db: Database, idempotency_key: IdempotencyKey) -> OwnerFiling:
    try:
        filing = file_statement(db, str(case_id), request, idempotency_key)
    except FilingConflict as error:
        raise HTTPException(409, str(error)) from None
    if filing is None:
        raise HTTPException(404, "Sealed investigation not found.")
    return filing


@router.post("/{case_id}/precedent/invalidate", status_code=201)
def exclude_precedent(case_id: UUID, request: InvalidationRequest, db: Database) -> Invalidation:
    try:
        exclusion = invalidate_precedent(db, str(case_id), request)
    except FilingConflict as error:
        raise HTTPException(409, str(error)) from None
    if exclusion is None:
        raise HTTPException(404, "Sealed investigation not found.")
    return exclusion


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


@router.get("/{case_id}/export")
def export_report(case_id: UUID, db: Database, response: Response) -> RedactedReport:
    case = db.get(Investigation, str(case_id))
    if case is None or case.state != "completed":
        raise HTTPException(404, "No sealed report is available.")
    ledger = read_ledger(db, case)
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Disposition"] = f'attachment; filename="llm-court-{case_id}.json"'
    return create_report(
        case, ledger.trial.criterion if ledger else None, ledger.evidence if ledger else (),
        ledger.trial.additional_criteria if ledger else (),
    )


@router.get("/{case_id}/intelligence", response_model=InvestigationIntelligence)
def get_intelligence(case_id: UUID, db: Database):
    case = db.get(Investigation, str(case_id))
    if (
        case is None or case.state != "completed" or case.result is None or "route" not in case.result
        or (ledger := read_ledger(db, case)) is None
    ):
        raise HTTPException(404, "No sealed intelligence record is available.")
    return {**case.result, "ledger": ledger, "supersedes_id": case.supersedes_id}


@router.get("/{case_id}/graph")
def get_graph(case_id: UUID, db: Database) -> TrialGraphView:
    value = InvestigationIntelligence.model_validate(get_intelligence(case_id, db))
    return project_graph(value, list_filings(db, str(case_id)))


def retained_events(db: Session, case_id: str, after: int) -> tuple[TrialEvent, ...]:
    events = db.scalars(
        select(InvestigationEvent)
        .where(InvestigationEvent.case_id == case_id, InvestigationEvent.sequence > after)
        .order_by(InvestigationEvent.sequence).limit(128)
    )
    return tuple(TrialEvent(
        event_id=f"{case_id}:{event.sequence}", case_id=case_id, sequence=event.sequence,
        type=event.kind, summary=event.summary, timestamp=event.timestamp, synthetic=False,
    ) for event in events)


@router.get("/{case_id}/timeline")
def get_timeline(case_id: UUID, db: Database, after: int = 0) -> tuple[TrialEvent, ...]:
    case = db.get(Investigation, str(case_id))
    if case is None:
        raise HTTPException(404, "Investigation not found.")
    if not 0 <= after <= case.sequence:
        raise HTTPException(409, "Event cursor is outside this investigation.")
    return retained_events(db, str(case_id), after)


def retained_frames(db: Session, case_id: str, after: int) -> list[tuple[int, str]]:
    return [
        (item.sequence, f"id: {item.sequence}\nevent: {item.type}\ndata: {item.model_dump_json(exclude_none=True)}\n\n")
        for item in retained_events(db, case_id, after)
    ]


def tail_snapshot(case_id: str, cursor: int) -> tuple[list[tuple[int, str]], bool]:
    with SessionLocal() as db:
        case = db.get(Investigation, case_id)
        if case is None:
            return [], True
        events = retained_frames(db, case_id, cursor)
        exhausted = len(events) < 128
        return events, exhausted and case.state in {"completed", "failed", "cancelled", "paused"}


async def follow_case(request: Request, case_id: str, after: int):
    deadline = monotonic() + 20
    cursor = after
    while monotonic() < deadline and not await request.is_disconnected():
        frames, complete = await run_in_threadpool(tail_snapshot, case_id, cursor)
        for cursor, frame in frames:
            yield frame
        if complete:
            return
        if not frames:
            yield ": heartbeat\n\n"
            await asyncio.sleep(1)


@router.get("/{case_id}/events")
def stream_events(
    case_id: UUID,
    request: Request,
    db: Database,
    last_event_id: Annotated[int, Header(ge=0)] = 0,
    follow: bool = False,
):
    case = db.get(Investigation, str(case_id))
    if case is None:
        raise HTTPException(404, "Investigation not found.")
    if last_event_id > case.sequence:
        raise HTTPException(409, "Event cursor is ahead of this investigation.")
    frames = (
        follow_case(request, str(case_id), last_event_id) if follow
        else iter(frame for _, frame in retained_frames(db, str(case_id), last_event_id))
    )
    return StreamingResponse(
        frames, media_type="text/event-stream", headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
    )

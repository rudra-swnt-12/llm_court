from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, HttpUrl, StringConstraints
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.auth import require_owner
from app.core.config import settings
from app.court.graph import court_graph
from app.court.lifecycle import ExecutionStatus, finish_execution
from app.court.state import CaseFile
from app.db.models.case import Case
from app.db.session import get_db

router = APIRouter()
Requirement = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=16_000)]


class CaseRequest(BaseModel):
    query: Requirement
    image_url: HttpUrl | None = None


class LegacyResult(BaseModel):
    case_id: int
    verdict: str
    final_solution: str
    rounds: int = Field(ge=0)
    judge_proposal: str | None
    verification_status: str = "NOT_RUN"


@router.post("/submit", deprecated=True, dependencies=[Depends(require_owner)])
def submit_case(request: CaseRequest, db: Annotated[Session, Depends(get_db)]) -> LegacyResult:
    if not settings.ENABLE_LEGACY_REMOTE_INFERENCE or settings.GROQ_API_KEY is None:
        raise HTTPException(503, "Remote inference is not configured.")
    if request.image_url and not settings.ENABLE_IMAGE_ANALYSIS:
        raise HTTPException(409, "Image disclosure to the provider is disabled.")
    if request.image_url and request.image_url.scheme != "https":
        raise HTTPException(422, "Image URLs must use HTTPS.")

    case = Case(query=request.query, status=ExecutionStatus.RUNNING, is_guilty=None)
    try:
        db.add(case)
        db.flush()
        case_id = case.id
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(503, "Case storage unavailable.") from None

    initial: CaseFile = {
        "original_query": request.query,
        "image_url": str(request.image_url) if request.image_url else None,
        "revision_count": 0,
    }
    try:
        result = court_graph.invoke(initial)
        case.verdict = "INCONCLUSIVE"
        case.solution = result["proposed_solution"]
        case.rounds = result["revision_count"]
        advice = result.get("judge_proposal")
        case.advisory_summary = advice[:2_000] if advice else None
        case.status = finish_execution(case.status, ExecutionStatus.COMPLETED)
        db.commit()
    except Exception:  # noqa: BLE001 - normalize provider and graph failures at the API boundary
        db.rollback()
        try:
            failed = db.get(Case, case_id)
            if failed is not None:
                failed.status = finish_execution(failed.status, ExecutionStatus.FAILED)
                failed.verdict = "MISTRIAL"
                db.commit()
        except (SQLAlchemyError, ValueError):
            db.rollback()
        raise HTTPException(500, "Investigation failed.") from None

    return LegacyResult(
        case_id=case_id,
        verdict="INCONCLUSIVE",
        final_solution=result["proposed_solution"],
        rounds=result["revision_count"],
        judge_proposal=result.get("judge_proposal"),
    )

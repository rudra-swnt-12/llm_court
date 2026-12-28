"""One authenticated scheduler invocation. No caller-supplied job data."""

from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from app.core.auth import Credentials, authorized_bearer
from app.core.config import settings
from app.investigations.slicing import SliceBudget
from app.investigations.worker import run_once

router = APIRouter(include_in_schema=False)


@router.post("/internal/investigations/tick")
def tick(credentials: Credentials) -> dict[str, bool]:
    secret = settings.SERVERLESS_TICK_SECRET
    if not settings.SERVERLESS_EXECUTION or secret is None:
        raise HTTPException(404, "Scheduler unavailable.")
    value = secret.get_secret_value().encode("utf-8")
    if len(value) < 32 or not authorized_bearer(credentials, value):
        raise HTTPException(401, "Scheduler authentication required.")
    try:
        return {"worked": run_once(budget=SliceBudget())}
    except SQLAlchemyError:
        raise HTTPException(503, "Investigation storage temporarily unavailable.") from None

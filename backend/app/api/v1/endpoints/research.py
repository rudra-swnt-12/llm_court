from functools import lru_cache

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.core.auth import require_owner
from app.research.experiment import evaluate

router = APIRouter(prefix="/research", dependencies=[Depends(require_owner)])


class ArmSummary(BaseModel):
    matching: int
    denominator: int
    false_acceptance: int
    abstentions: int
    synthetic_calls: int


class OfflineSummary(BaseModel):
    protocol_id: str
    protocol_digest: str
    split: str
    synthetic: bool
    live_calls: int
    interpretation: str
    arms: dict[str, ArmSummary]


@lru_cache(maxsize=1)
def offline_summary() -> OfflineSummary:
    results = evaluate("held_out")
    return OfflineSummary(**results["manifest"], arms=results["arms"])


@router.get("/offline")
def get_offline_summary() -> OfflineSummary:
    return offline_summary()

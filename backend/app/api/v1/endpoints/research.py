from functools import lru_cache

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.accounts.auth import require_account
from app.research.experiment import evaluate

router = APIRouter(prefix="/research", dependencies=[Depends(require_account)])


class ArmSummary(BaseModel):
    matching: int
    denominator: int
    false_acceptance: int
    abstentions: int
    synthetic_calls: int
    advisory_correct: int
    advisory_scored: int
    counterfactual_pairs: int
    counterfactual_flips: int
    unchanged_flips: int
    retrieved_precedents: int
    elapsed_ms: float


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

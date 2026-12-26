from hashlib import sha256

from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.db.models.case import Case


class LegacyAdvice(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    case_id: int
    source_hash: str
    rounds: int
    summary: str | None
    authority: str = "ADVISORY_ONLY"


class LegacyAdviceConflict(ValueError):
    pass


def matching_advice(db: Session, case_id: int, source: str) -> LegacyAdvice:
    case = db.get(Case, case_id)
    if case is None or case.status != "completed" or case.solution != source:
        raise LegacyAdviceConflict("The legacy case must be completed and its draft must exactly match candidate A.")
    return LegacyAdvice(
        case_id=case.id, source_hash=sha256(source.encode()).hexdigest(), rounds=case.rounds or 0,
        summary=case.advisory_summary,
    )

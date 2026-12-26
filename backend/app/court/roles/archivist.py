from app.core.config import settings
from app.court.state import CaseFile
from app.db.session import SessionLocal
from app.services.memory import search_similar_cases


def recall_precedents(state: CaseFile):
    if not settings.ENABLE_PRECEDENT_RETRIEVAL:
        return {"relevant_context": ""}
    with SessionLocal() as db:
        cases = search_similar_cases(db, state["original_query"])
        context = "\n\n".join(
            f"Reference requirement: {case.query[:500]}\n"
            f"Reference solution: {(case.solution or '')[:500]}"
            for case in cases
        )
    return {"relevant_context": context}

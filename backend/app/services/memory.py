from functools import lru_cache

from langchain_community.embeddings.fastembed import FastEmbedEmbeddings
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.case import Case


@lru_cache(maxsize=1)
def embedding_model() -> FastEmbedEmbeddings:
    return FastEmbedEmbeddings(model_name="BAAI/bge-small-en-v1.5")


def search_similar_cases(db: Session, query_text: str, limit: int = 3):
    eligible = select(Case).where(Case.precedent_verified.is_(True), Case.embedding.is_not(None))
    if db.scalar(eligible.with_only_columns(Case.id).limit(1)) is None:
        return []
    query_vector = embedding_model().embed_query(query_text)
    return db.scalars(eligible.order_by(Case.embedding.l2_distance(query_vector)).limit(limit)).all()

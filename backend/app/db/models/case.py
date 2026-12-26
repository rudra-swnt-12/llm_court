from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, String, Text, false, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Case(Base):
    __tablename__ = "cases"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    query: Mapped[str] = mapped_column(Text)
    status: Mapped[str | None] = mapped_column(String, default="pending")
    verdict: Mapped[str | None] = mapped_column(Text)
    solution: Mapped[str | None] = mapped_column(Text)
    advisory_summary: Mapped[str | None] = mapped_column(Text)
    is_guilty: Mapped[bool | None] = mapped_column(default=None)
    embedding: Mapped[list[float] | None] = mapped_column(Vector(384))
    precedent_verified: Mapped[bool] = mapped_column(default=False, server_default=false())
    rounds: Mapped[int | None] = mapped_column(default=0)
    created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), server_default=func.now())

from sqlalchemy import JSON, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

structured = JSON().with_variant(JSONB(), "postgresql")


class Investigation(Base):
    __tablename__ = "investigations"
    __table_args__ = (UniqueConstraint("supersedes_id", name="uq_investigation_supersedes"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    supersedes_id: Mapped[str | None] = mapped_column(ForeignKey("investigations.id"))
    idempotency_key: Mapped[str] = mapped_column(String(128), unique=True)
    request_hash: Mapped[str] = mapped_column(String(64))
    request: Mapped[dict] = mapped_column(structured)
    state: Mapped[str] = mapped_column(String(32), index=True)
    sequence: Mapped[int] = mapped_column(default=0)
    claim_epoch: Mapped[int] = mapped_column(default=0)
    lease_deadline: Mapped[int | None]
    result: Mapped[dict | None] = mapped_column(structured)


class InvestigationEvent(Base):
    __tablename__ = "investigation_events"

    case_id: Mapped[str] = mapped_column(ForeignKey("investigations.id", ondelete="CASCADE"), primary_key=True)
    sequence: Mapped[int] = mapped_column(primary_key=True)
    timestamp: Mapped[int]
    kind: Mapped[str] = mapped_column(String(64))
    summary: Mapped[str] = mapped_column(Text)

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.investigations.models import structured


class Publication(Base):
    __tablename__ = "court_publications"

    case_id: Mapped[str] = mapped_column(ForeignKey("investigations.id", ondelete="CASCADE"), primary_key=True)
    published_at: Mapped[int] = mapped_column(index=True)
    snapshot: Mapped[dict] = mapped_column(structured)


class CommunityEntry(Base):
    __tablename__ = "court_community_entries"
    __table_args__ = (UniqueConstraint("case_id", "author_id", "assessment_key", name="uq_community_assessment"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("investigations.id", ondelete="CASCADE"), index=True)
    author_id: Mapped[str] = mapped_column(ForeignKey("court_accounts.id"))
    kind: Mapped[str] = mapped_column(String(24))
    state: Mapped[str] = mapped_column(String(24))
    assessment_key: Mapped[str | None] = mapped_column(String(64))
    created_at: Mapped[int]
    hidden: Mapped[bool] = mapped_column(default=False)
    payload: Mapped[dict] = mapped_column(structured)


class JuryRound(Base):
    __tablename__ = "court_jury_rounds"

    case_id: Mapped[str] = mapped_column(ForeignKey("investigations.id", ondelete="CASCADE"), primary_key=True)
    question_key: Mapped[str] = mapped_column(String(64), primary_key=True)
    number: Mapped[int]


class ModerationReport(Base):
    __tablename__ = "court_moderation_reports"

    entry_id: Mapped[str] = mapped_column(ForeignKey("court_community_entries.id", ondelete="CASCADE"), primary_key=True)
    reporter_id: Mapped[str] = mapped_column(ForeignKey("court_accounts.id"), primary_key=True)
    reason: Mapped[str] = mapped_column(String(1000))
    created_at: Mapped[int]
    resolved: Mapped[bool] = mapped_column(default=False)

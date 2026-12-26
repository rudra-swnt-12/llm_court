from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.investigations.models import structured


class LiveTrialGrant(Base):
    __tablename__ = "live_trial_grants"

    case_id: Mapped[str] = mapped_column(ForeignKey("investigations.id", ondelete="CASCADE"), primary_key=True)
    owner_id: Mapped[str] = mapped_column(ForeignKey("court_accounts.id"))
    key_version: Mapped[str] = mapped_column(String(36))
    consent_digest: Mapped[str] = mapped_column(String(64))
    selected_model: Mapped[str] = mapped_column(String(120))
    authorized_at: Mapped[int]
    schedule: Mapped[list[dict]] = mapped_column(structured)


class LiveTrialSlot(Base):
    __tablename__ = "live_trial_slots"

    case_id: Mapped[str] = mapped_column(ForeignKey("live_trial_grants.case_id", ondelete="CASCADE"), primary_key=True)
    slot: Mapped[str] = mapped_column(String(40), primary_key=True)
    state: Mapped[str] = mapped_column(String(32))
    result: Mapped[dict | None] = mapped_column(structured)
    started_at: Mapped[int]
    elapsed_ms: Mapped[int | None]

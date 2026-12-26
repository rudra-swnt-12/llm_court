"""Private SQL accounting for authorized research runs."""

from sqlalchemy import BigInteger, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.investigations.models import structured


class InferenceBudget(Base):
    __tablename__ = "inference_budgets"

    id: Mapped[str] = mapped_column(String(80), primary_key=True)
    owner_id: Mapped[str | None] = mapped_column(ForeignKey("court_accounts.id", name="fk_inference_budget_owner"), index=True)
    scope_digest: Mapped[str] = mapped_column(String(64))
    max_calls: Mapped[int] = mapped_column(Integer)
    max_tokens: Mapped[int] = mapped_column(Integer)
    calls: Mapped[int] = mapped_column(Integer, default=0)
    charged_tokens: Mapped[int] = mapped_column(Integer, default=0)
    quota_until: Mapped[int | None] = mapped_column(BigInteger)


class InferenceAttempt(Base):
    __tablename__ = "inference_attempts"

    budget_id: Mapped[str] = mapped_column(ForeignKey("inference_budgets.id", ondelete="CASCADE"), primary_key=True)
    ordinal: Mapped[int] = mapped_column(Integer, primary_key=True)
    model: Mapped[str] = mapped_column(String(120))
    request_digest: Mapped[str] = mapped_column(String(64))
    reserved_tokens: Mapped[int] = mapped_column(Integer)
    used_tokens: Mapped[int | None] = mapped_column(Integer)
    started_at: Mapped[int] = mapped_column(BigInteger)
    state: Mapped[str] = mapped_column(String(40))


class InferenceCache(Base):
    __tablename__ = "inference_cache"

    budget_id: Mapped[str] = mapped_column(ForeignKey("inference_budgets.id", ondelete="CASCADE"), primary_key=True)
    cache_key: Mapped[str] = mapped_column(String(64), primary_key=True)
    response: Mapped[dict] = mapped_column(structured)

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ProviderSetting(Base):
    __tablename__ = "court_provider_settings"

    account_id: Mapped[str] = mapped_column(ForeignKey("court_accounts.id", ondelete="CASCADE"), primary_key=True)
    encrypted_key: Mapped[str | None] = mapped_column(Text)
    key_version: Mapped[str] = mapped_column(String(36))
    model: Mapped[str] = mapped_column(String(120))
    request_budget: Mapped[int]
    token_budget: Mapped[int]
    last_validation: Mapped[str | None] = mapped_column(String(32))


class ProviderCheck(Base):
    __tablename__ = "court_provider_checks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    account_id: Mapped[str] = mapped_column(ForeignKey("court_accounts.id", ondelete="CASCADE"), index=True)
    started_at: Mapped[int]
    model: Mapped[str] = mapped_column(String(120))
    state: Mapped[str] = mapped_column(String(32))

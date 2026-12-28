from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

LEGACY_OWNER = "00000000-0000-0000-0000-000000000001"


class Account(Base):
    __tablename__ = "court_accounts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    username: Mapped[str | None] = mapped_column(String(32), unique=True)
    display_name: Mapped[str | None] = mapped_column(String(80))


class AccountSession(Base):
    __tablename__ = "court_account_sessions"

    digest: Mapped[str] = mapped_column(String(64), primary_key=True)
    account_id: Mapped[str] = mapped_column(ForeignKey("court_accounts.id", ondelete="CASCADE"), index=True)
    expires_at: Mapped[int] = mapped_column(index=True)


class AuthMinute(Base):
    __tablename__ = "court_auth_minutes"

    minute: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    attempts: Mapped[int]

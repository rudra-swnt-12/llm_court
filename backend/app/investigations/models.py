from sqlalchemy import (
    JSON,
    ForeignKey,
    ForeignKeyConstraint,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.accounts.models import LEGACY_OWNER
from app.db.base import Base

structured = JSON().with_variant(JSONB(), "postgresql")


class Investigation(Base):
    __tablename__ = "investigations"
    __table_args__ = (
        UniqueConstraint("supersedes_id", name="uq_investigation_supersedes"),
        UniqueConstraint("owner_id", "idempotency_key", name="uq_investigation_owner_key"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    supersedes_id: Mapped[str | None] = mapped_column(ForeignKey("investigations.id"))
    owner_id: Mapped[str] = mapped_column(
        ForeignKey("court_accounts.id", name="fk_investigation_owner"), index=True,
        default=LEGACY_OWNER, server_default=LEGACY_OWNER,
    )
    idempotency_key: Mapped[str] = mapped_column(String(128))
    request_hash: Mapped[str] = mapped_column(String(64))
    request: Mapped[dict] = mapped_column(structured)
    state: Mapped[str] = mapped_column(String(32), index=True)
    sequence: Mapped[int] = mapped_column(default=0)
    claim_epoch: Mapped[int] = mapped_column(default=0)
    lease_deadline: Mapped[int | None]
    available_at: Mapped[int | None]
    interrupted_leases: Mapped[int] = mapped_column(default=0, server_default=text("0"))
    result: Mapped[dict | None] = mapped_column(structured)


class InvestigationEvent(Base):
    __tablename__ = "investigation_events"

    case_id: Mapped[str] = mapped_column(ForeignKey("investigations.id", ondelete="CASCADE"), primary_key=True)
    sequence: Mapped[int] = mapped_column(primary_key=True)
    timestamp: Mapped[int]
    kind: Mapped[str] = mapped_column(String(64))
    summary: Mapped[str] = mapped_column(Text)


class InvestigationTrial(Base):
    __tablename__ = "investigation_trials"

    case_id: Mapped[str] = mapped_column(ForeignKey("investigations.id", ondelete="CASCADE"), primary_key=True)
    id: Mapped[str] = mapped_column(String(36), unique=True)
    criterion: Mapped[dict] = mapped_column(structured)
    additional_criteria: Mapped[list[dict] | None] = mapped_column(structured)


class TrialRevision(Base):
    __tablename__ = "trial_revisions"

    trial_id: Mapped[str] = mapped_column(ForeignKey("investigation_trials.id", ondelete="CASCADE"), primary_key=True)
    id: Mapped[str] = mapped_column(String(24), primary_key=True)
    payload: Mapped[dict] = mapped_column(structured)


class TrialObservation(Base):
    __tablename__ = "trial_observations"
    __table_args__ = (
        ForeignKeyConstraint(
            ("trial_id", "revision_id"), ("trial_revisions.trial_id", "trial_revisions.id"), ondelete="CASCADE",
        ),
    )

    trial_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    id: Mapped[str] = mapped_column(String(140), primary_key=True)
    revision_id: Mapped[str] = mapped_column(String(24))
    payload: Mapped[dict] = mapped_column(structured)


class CalibrationObservation(Base):
    __tablename__ = "calibration_observations"

    owner_id: Mapped[str] = mapped_column(ForeignKey("court_accounts.id", name="fk_calibration_owner"), primary_key=True)
    model_key: Mapped[str] = mapped_column(String(64), primary_key=True)
    cluster_key: Mapped[str] = mapped_column(String(64), primary_key=True)
    trial_id: Mapped[str] = mapped_column(ForeignKey("investigation_trials.id", ondelete="CASCADE"), index=True)
    evidence_id: Mapped[str] = mapped_column(String(140))
    correct: Mapped[bool]


class TrialCheckpoint(Base):
    __tablename__ = "trial_checkpoints"

    trial_id: Mapped[str] = mapped_column(ForeignKey("investigation_trials.id", ondelete="CASCADE"), primary_key=True)
    result: Mapped[dict] = mapped_column(structured)


class TrialNodeCheckpoint(Base):
    __tablename__ = "trial_node_checkpoints"

    trial_id: Mapped[str] = mapped_column(ForeignKey("investigation_trials.id", ondelete="CASCADE"), primary_key=True)
    node: Mapped[str] = mapped_column(String(48), primary_key=True)
    pipeline_version: Mapped[str] = mapped_column(String(40))
    result: Mapped[dict] = mapped_column(structured)


class TrialFiling(Base):
    __tablename__ = "trial_filings"
    __table_args__ = (UniqueConstraint("case_id", "idempotency_key", name="uq_trial_filing_idempotency"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("investigations.id", ondelete="CASCADE"), index=True)
    idempotency_key: Mapped[str] = mapped_column(String(128))
    payload: Mapped[dict] = mapped_column(structured)


class PrecedentExclusion(Base):
    __tablename__ = "precedent_exclusions"
    __table_args__ = (
        ForeignKeyConstraint(
            ("trial_id", "evidence_id"), ("trial_observations.trial_id", "trial_observations.id"), ondelete="CASCADE",
        ),
    )

    trial_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    evidence_id: Mapped[str] = mapped_column(String(140), primary_key=True)
    reason: Mapped[str] = mapped_column(Text)

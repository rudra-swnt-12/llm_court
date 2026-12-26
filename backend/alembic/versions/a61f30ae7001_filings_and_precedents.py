"""Add append-only structured trial filings and precedent exclusions."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "a61f30ae7001"
down_revision = "f28d12b51ac9"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "trial_filings",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("case_id", sa.String(36), sa.ForeignKey("investigations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("idempotency_key", sa.String(128), nullable=False),
        sa.Column("payload", JSONB, nullable=False),
        sa.UniqueConstraint("case_id", "idempotency_key", name="uq_trial_filing_idempotency"),
    )
    op.create_index("ix_trial_filings_case_id", "trial_filings", ["case_id"])
    op.create_table(
        "precedent_exclusions",
        sa.Column("trial_id", sa.String(36), primary_key=True),
        sa.Column("evidence_id", sa.String(140), primary_key=True),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ("trial_id", "evidence_id"), ("trial_observations.trial_id", "trial_observations.id"), ondelete="CASCADE",
        ),
    )


def downgrade() -> None:
    op.drop_table("precedent_exclusions")
    op.drop_table("trial_filings")

"""Retain a fenced and reusable prepared trial result across worker failures."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "c8115ea4dc68"
down_revision = "b1d93c46e8c3"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "trial_checkpoints",
        sa.Column("trial_id", sa.String(36), sa.ForeignKey("investigation_trials.id", ondelete="CASCADE"),
                  primary_key=True),
        sa.Column("result", JSONB, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("trial_checkpoints")

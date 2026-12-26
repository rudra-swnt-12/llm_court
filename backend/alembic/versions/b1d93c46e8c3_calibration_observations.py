"""Calibration observations for independently verified offline assessment fixtures."""

import sqlalchemy as sa
from alembic import op

revision = "b1d93c46e8c3"
down_revision = "a19c303a0e74"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "calibration_observations",
        sa.Column("model_key", sa.String(64), primary_key=True),
        sa.Column("cluster_key", sa.String(64), primary_key=True),
        sa.Column("trial_id", sa.String(36), sa.ForeignKey("investigation_trials.id", ondelete="CASCADE"),
                  nullable=False),
        sa.Column("evidence_id", sa.String(140), nullable=False),
        sa.Column("correct", sa.Boolean, nullable=False),
    )
    op.create_index("ix_calibration_observations_trial_id", "calibration_observations", ["trial_id"])


def downgrade() -> None:
    op.drop_table("calibration_observations")

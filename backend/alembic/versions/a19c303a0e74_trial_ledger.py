"""Add typed trial criteria, immutable revisions and independent observations."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "a19c303a0e74"
down_revision = "5aed661b77cd"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "investigation_trials",
        sa.Column("case_id", sa.String(36), sa.ForeignKey("investigations.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("id", sa.String(36), nullable=False, unique=True),
        sa.Column("criterion", JSONB, nullable=False),
    )
    op.create_table(
        "trial_revisions",
        sa.Column("trial_id", sa.String(36), sa.ForeignKey("investigation_trials.id", ondelete="CASCADE"),
                  primary_key=True),
        sa.Column("id", sa.String(24), primary_key=True),
        sa.Column("payload", JSONB, nullable=False),
    )
    op.create_table(
        "trial_observations",
        sa.Column("trial_id", sa.String(36), primary_key=True),
        sa.Column("id", sa.String(140), primary_key=True),
        sa.Column("revision_id", sa.String(24), nullable=False),
        sa.Column("payload", JSONB, nullable=False),
        sa.ForeignKeyConstraint(
            ("trial_id", "revision_id"), ("trial_revisions.trial_id", "trial_revisions.id"), ondelete="CASCADE",
        ),
    )


def downgrade() -> None:
    op.drop_table("trial_observations")
    op.drop_table("trial_revisions")
    op.drop_table("investigation_trials")

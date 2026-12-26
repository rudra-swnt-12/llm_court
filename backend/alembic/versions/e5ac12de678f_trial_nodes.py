"""Persist owner LangGraph node results independently of final publication."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "e5ac12de678f"
down_revision = "d472dc727c89"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "trial_node_checkpoints",
        sa.Column("trial_id", sa.String(36), sa.ForeignKey("investigation_trials.id", ondelete="CASCADE"),
                  primary_key=True),
        sa.Column("node", sa.String(48), primary_key=True),
        sa.Column("pipeline_version", sa.String(40), nullable=False),
        sa.Column("result", JSONB, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("trial_node_checkpoints")

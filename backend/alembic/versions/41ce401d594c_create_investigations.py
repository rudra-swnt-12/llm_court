"""Store bounded investigations, resumable worker leases and ordered events."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "41ce401d594c"
down_revision = "29bc84c9ec11"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "investigations",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("idempotency_key", sa.String(128), nullable=False, unique=True),
        sa.Column("request_hash", sa.String(64), nullable=False),
        sa.Column("request", JSONB, nullable=False),
        sa.Column("state", sa.String(32), nullable=False),
        sa.Column("sequence", sa.Integer, nullable=False),
        sa.Column("claim_epoch", sa.Integer, nullable=False),
        sa.Column("lease_deadline", sa.Integer),
        sa.Column("result", JSONB),
    )
    op.create_index("ix_investigations_state", "investigations", ["state"])
    op.create_table(
        "investigation_events",
        sa.Column("case_id", sa.String(36), sa.ForeignKey("investigations.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("sequence", sa.Integer, primary_key=True),
        sa.Column("timestamp", sa.Integer, nullable=False),
        sa.Column("kind", sa.String(64), nullable=False),
        sa.Column("summary", sa.Text, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("investigation_events")
    op.drop_table("investigations")

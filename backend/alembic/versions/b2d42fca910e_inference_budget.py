"""Persist research inference reservations, settlement and optional scoped cache."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "b2d42fca910e"
down_revision = "a61f30ae7001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "inference_budgets",
        sa.Column("id", sa.String(80), primary_key=True),
        sa.Column("scope_digest", sa.String(64), nullable=False),
        sa.Column("max_calls", sa.Integer, nullable=False),
        sa.Column("max_tokens", sa.Integer, nullable=False),
        sa.Column("calls", sa.Integer, nullable=False),
        sa.Column("charged_tokens", sa.Integer, nullable=False),
        sa.Column("quota_until", sa.BigInteger, nullable=True),
    )
    op.create_table(
        "inference_attempts",
        sa.Column("budget_id", sa.String(80), sa.ForeignKey("inference_budgets.id", ondelete="CASCADE"),
                  primary_key=True),
        sa.Column("ordinal", sa.Integer, primary_key=True),
        sa.Column("model", sa.String(120), nullable=False),
        sa.Column("request_digest", sa.String(64), nullable=False),
        sa.Column("reserved_tokens", sa.Integer, nullable=False),
        sa.Column("used_tokens", sa.Integer, nullable=True),
        sa.Column("started_at", sa.BigInteger, nullable=False),
        sa.Column("state", sa.String(40), nullable=False),
    )
    op.create_table(
        "inference_cache",
        sa.Column("budget_id", sa.String(80), sa.ForeignKey("inference_budgets.id", ondelete="CASCADE"),
                  primary_key=True),
        sa.Column("cache_key", sa.String(64), primary_key=True),
        sa.Column("response", JSONB, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("inference_cache")
    op.drop_table("inference_attempts")
    op.drop_table("inference_budgets")

"""Persist scoped jury rounds, community submissions and moderation reports."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "b7338b0405c1"
down_revision = "af39fd60c23e"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "court_community_entries",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("case_id", sa.String(36), sa.ForeignKey("investigations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("author_id", sa.String(36), sa.ForeignKey("court_accounts.id"), nullable=False),
        sa.Column("kind", sa.String(24), nullable=False), sa.Column("state", sa.String(24), nullable=False),
        sa.Column("assessment_key", sa.String(64)), sa.Column("created_at", sa.Integer(), nullable=False),
        sa.Column("hidden", sa.Boolean(), nullable=False), sa.Column("payload", JSONB(), nullable=False),
        sa.UniqueConstraint("case_id", "author_id", "assessment_key", name="uq_community_assessment"),
    )
    op.create_index("ix_court_community_entries_case_id", "court_community_entries", ["case_id"])
    op.create_table(
        "court_jury_rounds",
        sa.Column("case_id", sa.String(36), sa.ForeignKey("investigations.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("question_key", sa.String(64), primary_key=True),
        sa.Column("number", sa.Integer(), nullable=False),
    )
    op.create_table(
        "court_moderation_reports",
        sa.Column("entry_id", sa.String(36), sa.ForeignKey("court_community_entries.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("reporter_id", sa.String(36), sa.ForeignKey("court_accounts.id"), primary_key=True),
        sa.Column("reason", sa.String(1000), nullable=False),
        sa.Column("created_at", sa.Integer(), nullable=False), sa.Column("resolved", sa.Boolean(), nullable=False),
    )


def downgrade():
    op.drop_table("court_moderation_reports")
    op.drop_table("court_jury_rounds")
    op.drop_table("court_community_entries")

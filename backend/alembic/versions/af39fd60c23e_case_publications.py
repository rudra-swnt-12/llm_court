"""Add withdrawable, explicit case publications."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "af39fd60c23e"
down_revision = "df5ab3d2170f"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "court_publications",
        sa.Column("case_id", sa.String(36), sa.ForeignKey("investigations.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("published_at", sa.Integer(), nullable=False),
        sa.Column("snapshot", JSONB(), nullable=False),
    )
    op.create_index("ix_court_publications_published_at", "court_publications", ["published_at"])


def downgrade():
    op.drop_table("court_publications")

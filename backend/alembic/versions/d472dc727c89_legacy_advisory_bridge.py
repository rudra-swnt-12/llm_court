"""Retain legacy model advice separately from authoritative verdicts."""

import sqlalchemy as sa
from alembic import op

revision = "d472dc727c89"
down_revision = "c8115ea4dc68"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("cases", sa.Column("advisory_summary", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("cases", "advisory_summary")

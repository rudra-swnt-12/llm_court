"""Track deliberate continuation separately from interrupted investigation leases."""

import sqlalchemy as sa
from alembic import op

revision = "61b9fac874d2"
down_revision = "f053d87ce1a1"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("investigations", sa.Column("available_at", sa.Integer(), nullable=True))
    op.add_column(
        "investigations",
        sa.Column("interrupted_leases", sa.Integer(), nullable=False, server_default=sa.text("0")),
    )


def downgrade():
    op.drop_column("investigations", "interrupted_leases")
    op.drop_column("investigations", "available_at")

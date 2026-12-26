"""Record independent precedent eligibility. Legacy rows are unverified."""

from alembic import op
import sqlalchemy as sa

revision = "29bc84c9ec11"
down_revision = "2f34d1a2bcbd"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "cases",
        sa.Column("precedent_verified", sa.Boolean(), server_default=sa.false(), nullable=False),
    )


def downgrade() -> None:
    op.drop_column("cases", "precedent_verified")

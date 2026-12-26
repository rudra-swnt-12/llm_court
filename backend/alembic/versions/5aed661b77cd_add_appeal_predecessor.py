"""Link a corrected-criterion appeal to its retained predecessor."""

import sqlalchemy as sa
from alembic import op

revision = "5aed661b77cd"
down_revision = "41ce401d594c"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "investigations",
        sa.Column("supersedes_id", sa.String(36), sa.ForeignKey("investigations.id")),
    )
    op.create_unique_constraint("uq_investigation_supersedes", "investigations", ["supersedes_id"])


def downgrade() -> None:
    op.drop_constraint("uq_investigation_supersedes", "investigations", type_="unique")
    op.drop_column("investigations", "supersedes_id")

"""Keep the hosted authentication throttle shared across function instances."""

import sqlalchemy as sa
from alembic import op

revision = "8a1fab3dc512"
down_revision = "61b9fac874d2"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "court_auth_minutes",
        sa.Column("minute", sa.Integer(), primary_key=True, autoincrement=False),
        sa.Column("attempts", sa.Integer(), nullable=False),
    )
    op.execute("ALTER TABLE court_auth_minutes ENABLE ROW LEVEL SECURITY")


def downgrade():
    op.drop_table("court_auth_minutes")

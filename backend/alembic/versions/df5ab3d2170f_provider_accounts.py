"""Version encrypted credentials and retain isolated provider check usage."""

import sqlalchemy as sa
from alembic import op

revision = "df5ab3d2170f"
down_revision = "c3a42b9e620f"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "court_provider_settings",
        sa.Column("account_id", sa.String(36), sa.ForeignKey("court_accounts.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("encrypted_key", sa.Text()),
        sa.Column("key_version", sa.String(36), nullable=False), sa.Column("model", sa.String(120), nullable=False),
        sa.Column("request_budget", sa.Integer(), nullable=False), sa.Column("token_budget", sa.Integer(), nullable=False),
        sa.Column("last_validation", sa.String(32)),
    )
    op.create_table(
        "court_provider_checks", sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("account_id", sa.String(36), sa.ForeignKey("court_accounts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("started_at", sa.Integer(), nullable=False), sa.Column("model", sa.String(120), nullable=False),
        sa.Column("state", sa.String(32), nullable=False),
    )
    op.create_index("ix_court_provider_checks_account_id", "court_provider_checks", ["account_id"])


def downgrade():
    op.drop_table("court_provider_checks")
    op.drop_table("court_provider_settings")

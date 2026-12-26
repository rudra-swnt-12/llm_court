"""Add application accounts and assign historical investigations to the legacy owner."""

import sqlalchemy as sa
from alembic import op

revision = "c3a42b9e620f"
down_revision = "b2d42fca910e"
branch_labels = None
depends_on = None

LEGACY_OWNER = "00000000-0000-0000-0000-000000000001"


def upgrade():
    accounts = op.create_table(
        "court_accounts", sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("username", sa.String(32), unique=True), sa.Column("display_name", sa.String(80)),
    )
    op.bulk_insert(accounts, [{"id": LEGACY_OWNER}])
    op.create_table(
        "court_account_sessions", sa.Column("digest", sa.String(64), primary_key=True),
        sa.Column("account_id", sa.String(36), sa.ForeignKey("court_accounts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("expires_at", sa.Integer(), nullable=False),
    )
    op.create_index("ix_court_account_sessions_account_id", "court_account_sessions", ["account_id"])
    op.create_index("ix_court_account_sessions_expires_at", "court_account_sessions", ["expires_at"])
    op.add_column("investigations", sa.Column("owner_id", sa.String(36), server_default=LEGACY_OWNER, nullable=False))
    op.create_foreign_key("fk_investigation_owner", "investigations", "court_accounts", ["owner_id"], ["id"])
    op.create_index("ix_investigations_owner_id", "investigations", ["owner_id"])
    op.drop_constraint("investigations_idempotency_key_key", "investigations", type_="unique")
    op.create_unique_constraint("uq_investigation_owner_key", "investigations", ["owner_id", "idempotency_key"])


def downgrade():
    op.execute("""
        DO $$ BEGIN
          IF EXISTS (SELECT 1 FROM investigations WHERE owner_id <> '00000000-0000-0000-0000-000000000001')
             OR EXISTS (SELECT 1 FROM court_accounts WHERE id <> '00000000-0000-0000-0000-000000000001') THEN
            RAISE EXCEPTION 'Restore a baseline backup to downgrade a database containing user accounts';
          END IF;
        END $$
    """)
    op.drop_constraint("uq_investigation_owner_key", "investigations", type_="unique")
    op.create_unique_constraint("investigations_idempotency_key_key", "investigations", ["idempotency_key"])
    op.drop_index("ix_investigations_owner_id", "investigations")
    op.drop_constraint("fk_investigation_owner", "investigations", type_="foreignkey")
    op.drop_column("investigations", "owner_id")
    op.drop_table("court_account_sessions")
    op.drop_table("court_accounts")

"""Retain owner approvals, live schedule slots and tenant accounting boundaries."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "f053d87ce1a1"
down_revision = "e61f92a3647b"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("inference_budgets", sa.Column("owner_id", sa.String(36)))
    op.create_foreign_key("fk_inference_budget_owner", "inference_budgets", "court_accounts", ["owner_id"], ["id"])
    op.create_index("ix_inference_budgets_owner_id", "inference_budgets", ["owner_id"])
    op.create_table(
        "live_trial_grants",
        sa.Column("case_id", sa.String(36), sa.ForeignKey("investigations.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("owner_id", sa.String(36), sa.ForeignKey("court_accounts.id"), nullable=False),
        sa.Column("key_version", sa.String(36), nullable=False), sa.Column("consent_digest", sa.String(64), nullable=False),
        sa.Column("selected_model", sa.String(120), nullable=False), sa.Column("authorized_at", sa.Integer(), nullable=False),
        sa.Column("schedule", JSONB(), nullable=False),
    )
    op.create_table(
        "live_trial_slots",
        sa.Column("case_id", sa.String(36), sa.ForeignKey("live_trial_grants.case_id", ondelete="CASCADE"), primary_key=True),
        sa.Column("slot", sa.String(40), primary_key=True), sa.Column("state", sa.String(32), nullable=False),
        sa.Column("result", JSONB()), sa.Column("started_at", sa.Integer(), nullable=False),
        sa.Column("elapsed_ms", sa.Integer()),
    )
    for table in ("live_trial_grants", "live_trial_slots"):
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")


def downgrade():
    op.drop_table("live_trial_slots")
    op.drop_table("live_trial_grants")
    op.drop_index("ix_inference_budgets_owner_id", "inference_budgets")
    op.drop_constraint("fk_inference_budget_owner", "inference_budgets", type_="foreignkey")
    op.drop_column("inference_budgets", "owner_id")

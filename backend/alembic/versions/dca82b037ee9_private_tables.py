"""Deny direct non-owner PostgreSQL access to court-owned application data."""

from alembic import op

revision = "dca82b037ee9"
down_revision = "b7338b0405c1"
branch_labels = None
depends_on = None

TABLES = (
    "cases", "investigations", "investigation_events", "investigation_trials",
    "trial_revisions", "trial_observations", "calibration_observations",
    "trial_checkpoints", "trial_node_checkpoints", "trial_filings", "precedent_exclusions",
    "inference_budgets", "inference_attempts", "inference_cache",
    "court_accounts", "court_account_sessions", "court_provider_settings", "court_provider_checks",
    "court_publications", "court_community_entries", "court_jury_rounds", "court_moderation_reports",
)


def upgrade():
    for table in TABLES:
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")


def downgrade():
    for table in TABLES:
        op.execute(f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY")

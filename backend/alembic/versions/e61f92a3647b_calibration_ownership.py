"""Bind archived calibration observations and duplicate detection to accounts."""

import sqlalchemy as sa
from alembic import op

revision = "e61f92a3647b"
down_revision = "dca82b037ee9"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("calibration_observations", sa.Column("owner_id", sa.String(36)))
    op.execute("""
        UPDATE calibration_observations c SET owner_id = i.owner_id
        FROM investigation_trials t JOIN investigations i ON t.case_id = i.id
        WHERE t.id = c.trial_id
    """)
    op.alter_column("calibration_observations", "owner_id", nullable=False)
    op.create_foreign_key("fk_calibration_owner", "calibration_observations", "court_accounts", ["owner_id"], ["id"])
    op.drop_constraint("calibration_observations_pkey", "calibration_observations", type_="primary")
    op.create_primary_key("calibration_observations_pkey", "calibration_observations", ["owner_id", "model_key", "cluster_key"])


def downgrade():
    op.drop_constraint("calibration_observations_pkey", "calibration_observations", type_="primary")
    op.create_primary_key("calibration_observations_pkey", "calibration_observations", ["model_key", "cluster_key"])
    op.drop_constraint("fk_calibration_owner", "calibration_observations", type_="foreignkey")
    op.drop_column("calibration_observations", "owner_id")

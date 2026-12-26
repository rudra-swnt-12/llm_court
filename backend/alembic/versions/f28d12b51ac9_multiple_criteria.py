"""Retain additional independently bound acceptance criteria."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "f28d12b51ac9"
down_revision = "e5ac12de678f"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("investigation_trials", sa.Column("additional_criteria", JSONB, nullable=True))


def downgrade() -> None:
    op.drop_column("investigation_trials", "additional_criteria")

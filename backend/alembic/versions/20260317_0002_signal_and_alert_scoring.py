"""Add analytics scoring fields to signals and alerts."""

from alembic import op
import sqlalchemy as sa


revision = "20260317_0002"
down_revision = "20260317_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("signals", sa.Column("score", sa.Numeric(12, 4), nullable=True))
    op.add_column("signals", sa.Column("metric_value", sa.Numeric(20, 8), nullable=True))
    op.add_column("signals", sa.Column("details", sa.JSON(), nullable=True))

    op.add_column("alerts", sa.Column("trigger_score", sa.Numeric(12, 4), nullable=True))
    op.add_column("alerts", sa.Column("details", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("alerts", "details")
    op.drop_column("alerts", "trigger_score")

    op.drop_column("signals", "details")
    op.drop_column("signals", "metric_value")
    op.drop_column("signals", "score")

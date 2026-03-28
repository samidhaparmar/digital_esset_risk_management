"""Add user password hash."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import table, column

from app.core.security import get_password_hash


revision = "20260317_0003"
down_revision = "20260317_0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    demo_password_hash = get_password_hash("DemoPassword123!")

    op.add_column(
        "users",
        sa.Column(
            "password_hash",
            sa.String(length=255),
            nullable=False,
            server_default=demo_password_hash,
        ),
    )

    users = table(
        "users",
        column("email", sa.String()),
        column("password_hash", sa.String()),
    )
    op.execute(
        users.update()
        .where(users.c.email == "analyst@example.com")
        .values(password_hash=demo_password_hash)
    )

    op.alter_column("users", "password_hash", server_default=None)


def downgrade() -> None:
    op.drop_column("users", "password_hash")

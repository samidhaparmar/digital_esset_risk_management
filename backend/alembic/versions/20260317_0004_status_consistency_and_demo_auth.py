"""Stabilize statuses and demo auth."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import table, column

from app.core.security import get_password_hash


revision = "20260317_0004"
down_revision = "20260317_0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    alerts = table("alerts", column("status", sa.String()), column("id", sa.Integer()))
    investigations = table("investigations", column("status", sa.String()), column("id", sa.Integer()))
    signals = table("signals", column("status", sa.String()), column("id", sa.Integer()))
    roles = table(
        "roles",
        column("id", sa.Integer()),
        column("name", sa.String()),
        column("description", sa.Text()),
    )
    users = table(
        "users",
        column("email", sa.String()),
        column("password_hash", sa.String()),
        column("full_name", sa.String()),
        column("status", sa.String()),
        column("role_id", sa.Integer()),
    )

    op.execute(alerts.update().where(alerts.c.status == "open").values(status="new"))
    op.execute(investigations.update().where(investigations.c.status == "open").values(status="new"))
    op.execute(signals.update().where(signals.c.status == "open").values(status="new"))

    op.alter_column("alerts", "status", server_default="new")
    op.alter_column("investigations", "status", server_default="new")
    op.alter_column("signals", "status", server_default="new")

    analyst_role_id = bind.execute(
        sa.select(roles.c.id).where(roles.c.name == "analyst")
    ).scalar_one_or_none()
    if analyst_role_id is None:
        analyst_role_id = bind.execute(
            roles.insert()
            .values(name="analyst", description="Default surveillance analyst role.")
            .returning(roles.c.id)
        ).scalar_one()

    demo_user_exists = bind.execute(
        sa.select(users.c.email).where(users.c.email == "analyst@example.com")
    ).scalar_one_or_none()
    if demo_user_exists is None:
        bind.execute(
            users.insert().values(
                email="analyst@example.com",
                full_name="Demo Analyst",
                password_hash=get_password_hash("DemoPassword123!"),
                status="active",
                role_id=analyst_role_id,
            )
        )
    else:
        bind.execute(
            users.update()
            .where(users.c.email == "analyst@example.com")
            .values(
                password_hash=get_password_hash("DemoPassword123!"),
                role_id=analyst_role_id,
                status="active",
            )
        )


def downgrade() -> None:
    alerts = table("alerts", column("status", sa.String()), column("id", sa.Integer()))
    investigations = table("investigations", column("status", sa.String()), column("id", sa.Integer()))
    signals = table("signals", column("status", sa.String()), column("id", sa.Integer()))

    op.execute(alerts.update().where(alerts.c.status == "new").values(status="open"))
    op.execute(investigations.update().where(investigations.c.status == "new").values(status="open"))
    op.execute(signals.update().where(signals.c.status == "new").values(status="open"))

    op.alter_column("alerts", "status", server_default="open")
    op.alter_column("investigations", "status", server_default="open")
    op.alter_column("signals", "status", server_default="open")

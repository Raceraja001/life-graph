"""069 — dev_automation_breakers: source auto-pause columns.

A night-shift or intake source whose tasks over the last 7 days were mostly
failed, dismissed or rejected pauses itself (services/dev/automation/breaker.py,
``Breaker.auto_pause``). ``auto_paused_at`` is set while it is auto-paused (a
later success does not lift it); ``resumed_at`` is the owner's last reset, so
the 7-day window restarts there. Two nullable columns on an existing tenant
table: no new table, nothing for scripts/move_tenant_data.py.

Revision ID: 069
Revises: 068
Create Date: 2026-11-29
"""

import sqlalchemy as sa

from alembic import op

revision = "069"
down_revision = "068"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "dev_automation_breakers",
        sa.Column("auto_paused_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "dev_automation_breakers",
        sa.Column("resumed_at", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("dev_automation_breakers", "resumed_at")
    op.drop_column("dev_automation_breakers", "auto_paused_at")

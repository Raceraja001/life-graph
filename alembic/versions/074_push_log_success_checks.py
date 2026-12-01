"""074 — push_log, dev_schedules.success_check, dev_schedule_runs.check_result.

Feature-scan wave 2 (2026-12-01):

* ``push_log`` — one row per Web Push life-graph sends, kept until the push
  expires; its id is the payload's ``seq``, so race-app's service worker can
  catch up on missed pushes (services/notifications/push_policy.py). Classified
  in scripts/move_tenant_data.py as operational (LEAVE_OPERATIONAL).
* ``dev_schedules.success_check`` — a scheduled job's optional definition of
  done (services/dev/automation/success_check.py).
* ``dev_schedule_runs.check_result`` — that check's result on one run.

Revision ID: 074
Revises: 073
Create Date: 2026-12-01
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "074"
down_revision = "073"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "push_log",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("tenant_id", sa.String(64), nullable=False),
        sa.Column("kind", sa.String(16), nullable=False),
        sa.Column("urgency", sa.String(10), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("body", sa.Text(), nullable=False, server_default=""),
        sa.Column("url", sa.Text(), nullable=False, server_default="/"),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_push_log_tenant_id", "push_log", ["tenant_id", "id"])
    op.add_column(
        "dev_schedules",
        sa.Column("success_check", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )
    op.add_column(
        "dev_schedule_runs",
        sa.Column("check_result", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("dev_schedule_runs", "check_result")
    op.drop_column("dev_schedules", "success_check")
    op.drop_index("ix_push_log_tenant_id", table_name="push_log")
    op.drop_table("push_log")

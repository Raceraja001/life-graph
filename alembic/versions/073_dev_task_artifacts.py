"""073 — dev_task_artifacts: before/after screenshots of a dev task's UI check.

The ui_geometry verifier (services/dev/ui_geometry.py) renders a UI change at
phone width before and after; the PNGs are kept here so the owner sees them on
the approval (services/dev/ui_artifacts.py). A task keeps only its latest set.
Classified in scripts/move_tenant_data.py as operational (LEAVE_OPERATIONAL),
like verification_runs.

Revision ID: 073
Revises: 072
Create Date: 2026-12-01
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "073"
down_revision = "072"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "dev_task_artifacts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.String(64), nullable=False),
        sa.Column("task_id", sa.Text(), nullable=False),
        sa.Column("kind", sa.String(32), nullable=False, server_default="screenshot"),
        sa.Column("phase", sa.String(16), nullable=False),
        sa.Column("route", sa.String(100), nullable=False),
        sa.Column("width", sa.Integer(), nullable=False),
        sa.Column("scheme", sa.String(16), nullable=False),
        sa.Column("content_type", sa.String(64), nullable=False, server_default="image/png"),
        sa.Column("data", sa.LargeBinary(), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("sha256", sa.String(64), nullable=False),
        sa.Column("share_token_hash", sa.String(64), nullable=True),
        sa.Column("share_expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_index(
        "ix_dev_task_artifacts_tenant_task", "dev_task_artifacts", ["tenant_id", "task_id"]
    )
    op.create_index("ix_dev_task_artifacts_share", "dev_task_artifacts", ["share_token_hash"])


def downgrade() -> None:
    op.drop_index("ix_dev_task_artifacts_share", table_name="dev_task_artifacts")
    op.drop_index("ix_dev_task_artifacts_tenant_task", table_name="dev_task_artifacts")
    op.drop_table("dev_task_artifacts")

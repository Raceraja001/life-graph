"""076 — quality_snapshots and quality_audits: code-quality trends and the weekly audit.

race-app docs/specs/PRODUCT_AUTOMATION_PLAN.md, quality layers 3 and 4
(life_graph/services/dev/quality/). A snapshot is one nightly whole-repo
measurement of a project; an audit one weekly claude_code review of a sample
of the week's merged code, with its ranked findings and the tasks filed from
them. Both are run history: LEAVE_OPERATIONAL in scripts/move_tenant_data.py.

Revision ID: 076
Revises: 075
Create Date: 2026-12-04
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "076"
down_revision = "075"
branch_labels = None
depends_on = None

_EMPTY_LIST = sa.text("'[]'::jsonb")
_EMPTY_DICT = sa.text("'{}'::jsonb")


def _jsonb(name: str, default) -> sa.Column:
    return sa.Column(name, postgresql.JSONB(), nullable=False, server_default=default)


def upgrade() -> None:
    op.create_table(
        "quality_snapshots",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.String(64), nullable=False),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "taken_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column("commit", sa.String(64), nullable=False, server_default=""),
        _jsonb("metrics", _EMPTY_DICT),
        _jsonb("debt", _EMPTY_DICT),
        _jsonb("errors", _EMPTY_DICT),
    )
    op.create_index(
        "ix_quality_snapshots_project_taken",
        "quality_snapshots",
        ["tenant_id", "project_id", "taken_at"],
    )
    op.create_table(
        "quality_audits",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.String(64), nullable=False),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("week", sa.String(10), nullable=False),
        sa.Column("status", sa.String(16), nullable=False, server_default="queued"),
        sa.Column("task_id", sa.String(64), nullable=True),
        _jsonb("sample", _EMPTY_DICT),
        _jsonb("findings", _EMPTY_LIST),
        sa.Column("report", sa.Text(), nullable=False, server_default=""),
        _jsonb("filed", _EMPTY_LIST),
        sa.Column("error", sa.Text(), nullable=False, server_default=""),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index(
        "uq_quality_audits_project_week",
        "quality_audits",
        ["tenant_id", "project_id", "week"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("uq_quality_audits_project_week", table_name="quality_audits")
    op.drop_table("quality_audits")
    op.drop_index("ix_quality_snapshots_project_taken", table_name="quality_snapshots")
    op.drop_table("quality_snapshots")

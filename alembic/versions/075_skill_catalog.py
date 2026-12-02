"""075 — skill_catalog and skill_bench_runs: the agent-skills catalog and its benchmark.

race-app docs/research/2026-12-02-skills-management/04-decision.md. The catalog
holds each skill's source@sha, licence, scope, activation mode, files (text,
<= 20 KB), per-file sha256 manifest, digest, scan and lifecycle status; the
runs table one paired-benchmark dispatch each (services/skills/). Classified
in scripts/move_tenant_data.py: skill_catalog is configuration (LEAVE_CONFIG),
skill_bench_runs operational (LEAVE_OPERATIONAL).

Revision ID: 075
Revises: 074
Create Date: 2026-12-02
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "075"
down_revision = "074"
branch_labels = None
depends_on = None

_EMPTY_LIST = sa.text("'[]'::jsonb")
_EMPTY_DICT = sa.text("'{}'::jsonb")


def _jsonb(name: str, default) -> sa.Column:
    return sa.Column(name, postgresql.JSONB(), nullable=False, server_default=default)


def upgrade() -> None:
    op.create_table(
        "skill_catalog",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.String(64), nullable=False),
        sa.Column("name", sa.String(64), nullable=False),
        sa.Column("description", sa.Text(), nullable=False, server_default=""),
        sa.Column("source_repo", sa.String(200), nullable=False),
        sa.Column("source_sha", sa.String(64), nullable=False),
        sa.Column("source_path", sa.String(300), nullable=False, server_default=""),
        sa.Column("licence", sa.String(64), nullable=False, server_default=""),
        _jsonb("scope", _EMPTY_LIST),
        _jsonb("claims", _EMPTY_LIST),
        sa.Column("activation", sa.String(16), nullable=False, server_default="by_task_type"),
        _jsonb("files", _EMPTY_DICT),
        _jsonb("manifest", _EMPTY_DICT),
        _jsonb("upstream_manifest", _EMPTY_DICT),
        sa.Column("digest", sa.String(64), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False, server_default="0"),
        _jsonb("scan", _EMPTY_DICT),
        sa.Column("status", sa.String(16), nullable=False, server_default="quarantine"),
        sa.Column("status_reason", sa.Text(), nullable=False, server_default=""),
        _jsonb("history", _EMPTY_LIST),
        sa.Column("acknowledged_digest", sa.String(64), nullable=True),
        sa.Column("acknowledged_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("mount_enabled", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        _jsonb("override", _EMPTY_DICT),
        _jsonb("bench", _EMPTY_DICT),
        _jsonb("properties", _EMPTY_DICT),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_index(
        "uq_skill_catalog_tenant_name", "skill_catalog", ["tenant_id", "name"], unique=True
    )
    op.create_index("ix_skill_catalog_tenant_status", "skill_catalog", ["tenant_id", "status"])

    op.create_table(
        "skill_bench_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.String(64), nullable=False),
        sa.Column("week", sa.String(10), nullable=False),
        sa.Column("arm", sa.String(64), nullable=False),
        sa.Column("arm_digest", sa.String(64), nullable=False, server_default=""),
        sa.Column("task_key", sa.String(64), nullable=False),
        sa.Column("base_commit", sa.String(64), nullable=False),
        sa.Column("task_id", sa.String(64), nullable=True),
        sa.Column("status", sa.String(16), nullable=False, server_default="queued"),
        _jsonb("grades", _EMPTY_DICT),
        sa.Column("passed", sa.Boolean(), nullable=True),
        sa.Column("cost_usd", sa.Float(), nullable=False, server_default="0"),
        sa.Column("rounds", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("diff_lines", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("skill_used", sa.Boolean(), nullable=True),
        sa.Column("error", sa.String(300), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_skill_bench_runs_tenant_week", "skill_bench_runs", ["tenant_id", "week"])
    op.create_index("ix_skill_bench_runs_tenant_arm", "skill_bench_runs", ["tenant_id", "arm"])
    op.create_index("ix_skill_bench_runs_task", "skill_bench_runs", ["tenant_id", "task_id"])


def downgrade() -> None:
    op.drop_index("ix_skill_bench_runs_task", table_name="skill_bench_runs")
    op.drop_index("ix_skill_bench_runs_tenant_arm", table_name="skill_bench_runs")
    op.drop_index("ix_skill_bench_runs_tenant_week", table_name="skill_bench_runs")
    op.drop_table("skill_bench_runs")
    op.drop_index("ix_skill_catalog_tenant_status", table_name="skill_catalog")
    op.drop_index("uq_skill_catalog_tenant_name", table_name="skill_catalog")
    op.drop_table("skill_catalog")

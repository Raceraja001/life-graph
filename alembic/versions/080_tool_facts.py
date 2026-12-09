"""080 — tool_facts: the last GitHub facts of each v2-library tool.

The tool watch (life_graph/watchers/tool_watch_watcher.py, docs/specs/
research-and-tech-watch.md AC-10.18 to AC-10.21) checks each library tool's
repository weekly and compares with the facts kept here: release, licence,
archived and stars. Public facts about public repositories, kept per tenant
as watcher output: LEAVE_OPERATIONAL in scripts/move_tenant_data.py.

Revision ID: 080
Revises: 079
Create Date: 2026-12-09
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "080"
down_revision = "079"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "tool_facts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.String(64), nullable=False),
        sa.Column("repo", sa.String(200), nullable=False),
        sa.Column("tool_id", sa.String(80), nullable=True),
        sa.Column(
            "facts", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")
        ),
        sa.Column("checked_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("uq_tool_facts_tenant_repo", "tool_facts", ["tenant_id", "repo"], unique=True)


def downgrade() -> None:
    op.drop_index("uq_tool_facts_tenant_repo", table_name="tool_facts")
    op.drop_table("tool_facts")

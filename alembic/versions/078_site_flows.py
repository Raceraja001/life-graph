"""078 — site_flows: websites made by the site flow (life_graph/services/dev/site/).

Tied to agent tasks and this machine's repositories: LEAVE_OPERATIONAL in
scripts/move_tenant_data.py.

Revision ID: 078
Revises: 077
Create Date: 2026-12-08
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "078"
down_revision = "077"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "site_flows",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.String(64), nullable=False),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("sentence", sa.Text(), nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("cap_usd", sa.Float(), nullable=False),
        sa.Column(
            "state", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")
        ),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_index("ix_site_flows_tenant", "site_flows", ["tenant_id", "status", "created_at"])


def downgrade() -> None:
    op.drop_index("ix_site_flows_tenant", table_name="site_flows")
    op.drop_table("site_flows")

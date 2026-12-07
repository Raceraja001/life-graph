"""077 — product_releases: previews and production releases of products.

race-app docs/specs/PRODUCT_AUTOMATION_PLAN.md, Phase 2
(life_graph/services/dev/deploy/). Run history tied to this machine's
containers: LEAVE_OPERATIONAL in scripts/move_tenant_data.py.

Revision ID: 077
Revises: 076
Create Date: 2026-12-07
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "077"
down_revision = "076"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "product_releases",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.String(64), nullable=False),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("kind", sa.String(16), nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("commit", sa.String(64), nullable=False),
        sa.Column("ref", sa.String(255), nullable=False, server_default=""),
        sa.Column("title", sa.Text(), nullable=False, server_default=""),
        sa.Column("pr_number", sa.Integer(), nullable=True),
        sa.Column("port", sa.Integer(), nullable=True),
        sa.Column("image", sa.String(255), nullable=True),
        sa.Column("approval_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("reason", sa.Text(), nullable=False, server_default=""),
        sa.Column(
            "details", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")
        ),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column("live_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index(
        "ix_product_releases_project", "product_releases", ["tenant_id", "project_id", "created_at"]
    )
    op.create_index(
        "uq_product_releases_live",
        "product_releases",
        ["tenant_id", "project_id"],
        unique=True,
        postgresql_where=sa.text("status = 'live'"),
    )


def downgrade() -> None:
    op.drop_index("uq_product_releases_live", table_name="product_releases")
    op.drop_index("ix_product_releases_project", table_name="product_releases")
    op.drop_table("product_releases")

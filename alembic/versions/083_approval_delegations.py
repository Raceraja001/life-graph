"""083 — owner-granted approval delegations.

``approval_delegations``: one row per rule letting a named non-owner service
key decide one approval kind on the owner's behalf when server-checked
conditions hold (services/approval_delegation.py). Owner config: LEAVE_CONFIG
in scripts/move_tenant_data.py.

Revision ID: 083
Revises: 082
Create Date: 2026-12-21
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "083"
down_revision = "082"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "approval_delegations",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.String(64), nullable=False),
        sa.Column("kind", sa.String(40), nullable=False),
        sa.Column("delegate", sa.String(64), nullable=False),
        sa.Column("name", sa.String(40), nullable=False),
        sa.Column(
            "conditions",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default="{}",
        ),
        sa.Column("created_by", sa.String(128), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_by", sa.String(128), nullable=True),
    )
    op.create_index("ix_approval_delegations_tenant", "approval_delegations", ["tenant_id"])


def downgrade() -> None:
    op.drop_index("ix_approval_delegations_tenant", table_name="approval_delegations")
    op.drop_table("approval_delegations")

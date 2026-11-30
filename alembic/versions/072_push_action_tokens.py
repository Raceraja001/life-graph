"""072 — push_action_tokens: one-tap Approve / Reject on approval pushes.

One row per button on an approval push notification
(services/notifications/action_tokens.py): the SHA-256 of a single-use,
short-lived token bound to the approval, its dev task, the decision hash the
owner was shown and the one decision the button makes. The token itself is
never stored. Classified in scripts/move_tenant_data.py as operational
(LEAVE_OPERATIONAL): it belongs to the server's own notification history.

Revision ID: 072
Revises: 071
Create Date: 2026-11-30
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "072"
down_revision = "071"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "push_action_tokens",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.String(64), nullable=False, server_default="legacy"),
        sa.Column("token_hash", sa.String(64), nullable=False),
        sa.Column("approval_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("task_id", sa.Text(), nullable=True),
        sa.Column("diff_hash", sa.String(64), nullable=False),
        sa.Column("decision", sa.String(16), nullable=False),
        sa.Column("subscription_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_index("uq_push_action_token_hash", "push_action_tokens", ["token_hash"], unique=True)
    op.create_index(
        "ix_push_action_token_approval", "push_action_tokens", ["tenant_id", "approval_id"]
    )


def downgrade() -> None:
    op.drop_index("ix_push_action_token_approval", table_name="push_action_tokens")
    op.drop_index("uq_push_action_token_hash", table_name="push_action_tokens")
    op.drop_table("push_action_tokens")

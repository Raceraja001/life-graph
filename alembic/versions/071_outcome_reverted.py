"""071 — dev_outcome_log: was the merged change reverted?

``reverted`` / ``reverted_at``: set when a dispatch's merged change is later
reverted -- a ``git revert`` of its merge commit seen by
``services/dev/outcomes.record_reverts``, or the post-merge CI revert PR
merging (``check_rollforward``). ``properties.revert`` says how. Measurement
only (race-app docs/research/2026-11-29-router-v2/04-decision.md, item 5):
nothing routes on it. Columns on an existing tenant table: nothing for
scripts/move_tenant_data.py. Nothing is backfilled.

Revision ID: 071
Revises: 070
Create Date: 2026-11-29
"""

import sqlalchemy as sa

from alembic import op

revision = "071"
down_revision = "070"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "dev_outcome_log",
        sa.Column("reverted", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )
    op.add_column(
        "dev_outcome_log", sa.Column("reverted_at", sa.DateTime(timezone=True), nullable=True)
    )


def downgrade() -> None:
    op.drop_column("dev_outcome_log", "reverted_at")
    op.drop_column("dev_outcome_log", "reverted")

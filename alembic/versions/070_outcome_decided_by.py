"""070 — dev_outcome_log: who decided, and the owner's weekly keep verdict.

``decided_by`` is ``owner`` (a person, through the dashboard, race-app, a
paired phone or Telegram) or ``delegate`` (an agent acting under the owner's
delegation, or an automatic policy) for the row's latest approve / reject /
dismiss; null while nobody decided (and for a PR merged or closed on GitHub
directly, where who pressed the button is unknown). Calibration and agreement
metrics read only ``owner`` rows. ``keep`` / ``keep_decided_at`` hold the
owner's answer to the weekly keep-sample (GET /kernel/drivers/keep-sample);
``keep_sampled_at`` marks the rows a draw picked. Columns on an existing
tenant table: nothing for scripts/move_tenant_data.py. Nothing is backfilled.

Revision ID: 070
Revises: 069
Create Date: 2026-11-29
"""

import sqlalchemy as sa

from alembic import op

revision = "070"
down_revision = "069"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("dev_outcome_log", sa.Column("decided_by", sa.String(16), nullable=True))
    op.add_column("dev_outcome_log", sa.Column("keep", sa.Boolean(), nullable=True))
    op.add_column(
        "dev_outcome_log",
        sa.Column("keep_decided_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "dev_outcome_log",
        sa.Column("keep_sampled_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index(
        "ix_dev_outcome_log_keep_sample", "dev_outcome_log", ["tenant_id", "keep_sampled_at"]
    )


def downgrade() -> None:
    op.drop_index("ix_dev_outcome_log_keep_sample", table_name="dev_outcome_log")
    op.drop_column("dev_outcome_log", "keep_sampled_at")
    op.drop_column("dev_outcome_log", "keep_decided_at")
    op.drop_column("dev_outcome_log", "keep")
    op.drop_column("dev_outcome_log", "decided_by")

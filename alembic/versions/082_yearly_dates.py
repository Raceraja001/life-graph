"""082 — dates that come back every year (birthdays, anniversaries) for the Memory map.

``yearly_dates``: one row per person or thing (entity) and kind — ``birthday``,
``anniversary`` or ``other`` — with month and day (and the year when known, for
an age). Read out of memories by the local model (``set_via`` "model", with the
memory it came from) or set by the owner on the map ("owner", never overwritten).
Owner knowledge: MOVE in scripts/move_tenant_data.py. docs/specs/memory-map.md
AC-11; plan docs/plans/2026-12-10-memory-map-next.md part 2.

Revision ID: 082
Revises: 081
Create Date: 2026-12-10
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "082"
down_revision = "081"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "yearly_dates",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.String(64), nullable=False),
        sa.Column(
            "entity_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("entities.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("kind", sa.String(20), nullable=False),
        sa.Column("label", sa.String(80), nullable=True),
        sa.Column("month", sa.SmallInteger(), nullable=False),
        sa.Column("day", sa.SmallInteger(), nullable=False),
        sa.Column("year", sa.SmallInteger(), nullable=True),
        sa.Column(
            "memory_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("memories.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("set_via", sa.String(8), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_yearly_dates_tenant", "yearly_dates", ["tenant_id"])
    op.create_index("ix_yearly_dates_entity", "yearly_dates", ["entity_id"])


def downgrade() -> None:
    op.drop_index("ix_yearly_dates_entity", table_name="yearly_dates")
    op.drop_index("ix_yearly_dates_tenant", table_name="yearly_dates")
    op.drop_table("yearly_dates")

"""081 — entity areas and named links between entities (the Memory map).

``entities.area`` is the life area a person or thing belongs to on the Memory
map (family, health, money, places, work, projects, tools, hobby, about_you,
hidden). ``area_via`` says who set it: "model" (the local model's guess) or
"owner" (chosen by the owner, never overwritten by the model).

``entity_relations`` holds named links read out of one memory by the local
model: subject —relation→ object ("mother" —takes→ "Telmisartan 40mg"), each
pointing at the memory it came from. Owner knowledge: MOVE in
scripts/move_tenant_data.py. docs/specs/memory-map.md.

Revision ID: 081
Revises: 080
Create Date: 2026-12-10
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "081"
down_revision = "080"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("entities", sa.Column("area", sa.String(20), nullable=True))
    op.add_column("entities", sa.Column("area_via", sa.String(8), nullable=True))
    op.create_table(
        "entity_relations",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.String(64), nullable=False),
        sa.Column(
            "subject_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("entities.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("relation", sa.String(60), nullable=False),
        sa.Column(
            "object_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("entities.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "memory_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("memories.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_entity_relations_tenant", "entity_relations", ["tenant_id"])
    op.create_index(
        "uq_entity_relations_triple",
        "entity_relations",
        ["subject_id", "relation", "object_id", "memory_id"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("uq_entity_relations_triple", table_name="entity_relations")
    op.drop_index("ix_entity_relations_tenant", table_name="entity_relations")
    op.drop_table("entity_relations")
    op.drop_column("entities", "area_via")
    op.drop_column("entities", "area")

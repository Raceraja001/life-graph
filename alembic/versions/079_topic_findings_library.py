"""079 — topic findings: which v2-library tool and feature a finding is about.

The tech watch compares findings with the v2 library (life_graph/services/
tool_library, docs/specs/research-and-tech-watch.md AC-10.15 to AC-10.17):
``library_tool`` is the library tool the finding names (null: a tool not
looked at yet), ``library_feature`` the library feature the assessor matched.
No new table; topic_findings is already classified in move_tenant_data.py.

Revision ID: 079
Revises: 078
Create Date: 2026-12-09
"""

import sqlalchemy as sa

from alembic import op

revision = "079"
down_revision = "078"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("topic_findings", sa.Column("library_tool", sa.String(80), nullable=True))
    op.add_column("topic_findings", sa.Column("library_feature", sa.String(80), nullable=True))


def downgrade() -> None:
    for col in ("library_feature", "library_tool"):
        op.drop_column("topic_findings", col)

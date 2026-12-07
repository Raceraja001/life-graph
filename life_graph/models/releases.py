"""Product previews and production releases (migration 077, services/dev/deploy).

One row per version that was built to run: a preview of a branch, or a commit
proposed for production. Tenant-scoped. Run history tied to this machine's
containers: LEAVE_OPERATIONAL in scripts/move_tenant_data.py.
"""

from __future__ import annotations

import uuid
from datetime import datetime  # noqa: TC003

from sqlalchemy import DateTime, Index, Integer, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from life_graph.models.base import Base, _utcnow


class ProductRelease(Base):
    """One preview or production release (states: services/dev/deploy/states.py)."""

    __tablename__ = "product_releases"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[str] = mapped_column(String(64), nullable=False)
    project_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    kind: Mapped[str] = mapped_column(String(16), nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False)
    commit: Mapped[str] = mapped_column(String(64), nullable=False)
    # The branch a preview follows; the base branch for production.
    ref: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    title: Mapped[str] = mapped_column(Text, nullable=False, default="")
    pr_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    port: Mapped[int | None] = mapped_column(Integer, nullable=True)
    image: Mapped[str | None] = mapped_column(String(255), nullable=True)
    approval_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    # Why it failed, or was removed, in plain words.
    reason: Mapped[str] = mapped_column(Text, nullable=False, default="", server_default="")
    # contract, migrated, backup, phase, old, rollback_of, checks, health
    details: Mapped[dict] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow
    )
    live_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        Index("ix_product_releases_project", "tenant_id", "project_id", "created_at"),
        # One live version per product, whatever goes wrong above it.
        Index(
            "uq_product_releases_live",
            "tenant_id",
            "project_id",
            unique=True,
            postgresql_where=text("status = 'live'"),
        ),
    )

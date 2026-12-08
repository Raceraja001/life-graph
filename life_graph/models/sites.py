"""Websites made by the site flow (migration 078, services/dev/site). Tenant-scoped."""

from __future__ import annotations

import uuid
from datetime import datetime  # noqa: TC003

from sqlalchemy import DateTime, Float, Index, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from life_graph.models.base import Base, _utcnow


class SiteFlow(Base):
    """One website on its way from a sentence to approved pages (services/dev/site/flow.py).

    Pictures and live previews are ``dev_task_artifacts`` rows with this id as ``task_id``;
    the files themselves are in the site's own git repository.
    """

    __tablename__ = "site_flows"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[str] = mapped_column(String(64), nullable=False)
    project_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    sentence: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False)
    cap_usd: Mapped[float] = mapped_column(Float, nullable=False)
    # todo, task_id, approval_id, brief, admired, directions, reviews, steps, approved...
    state: Mapped[dict] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow
    )

    __table_args__ = (Index("ix_site_flows_tenant", "tenant_id", "status", "created_at"),)

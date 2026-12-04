"""Quality trends and the weekly audit (migration 076, services/dev/quality).

``quality_snapshots`` is one nightly whole-repo measurement of one project:
complexity (max, total, functions over the limit), duplication %, coverage
(when the project leaves a report), dependency age, file-size offenders and
each gate's existing debt. ``quality_audits`` is one weekly deep audit of one
project: the sampled files, the claude_code task that read them, its ranked
findings and the tasks filed from the top ones.

Tenant-scoped (CHARTER invariant 4). Both are run history: LEAVE_OPERATIONAL in
scripts/move_tenant_data.py.
"""

from __future__ import annotations

import uuid
from datetime import datetime  # noqa: TC003

from sqlalchemy import DateTime, Index, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from life_graph.models.base import Base, _utcnow


class QualitySnapshot(Base):
    """One nightly measurement of one project's code at its base branch."""

    __tablename__ = "quality_snapshots"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[str] = mapped_column(String(64), nullable=False)
    project_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    taken_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    # The commit measured (the base branch's head at the time).
    commit: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    # {"complexity_max", "complexity_total", "functions_over_ccn", "duplication_pct",
    #  "coverage_pct", "dependency_libyears", "dependencies_outdated",
    #  "files_over_size", "functions_over_length", ...}
    metrics: Mapped[dict] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    # Existing debt per gate: {"security_patterns": n, "architecture": n, ...}
    debt: Mapped[dict] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    # What could not be measured, and why ({"jscpd": "timed out"}).
    errors: Mapped[dict] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )

    __table_args__ = (
        Index("ix_quality_snapshots_project_taken", "tenant_id", "project_id", "taken_at"),
    )


class QualityAudit(Base):
    """One weekly deep audit of one project (services/dev/quality/audit.py)."""

    __tablename__ = "quality_audits"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[str] = mapped_column(String(64), nullable=False)
    project_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    # ISO week, e.g. "2026-W49": at most one audit per project per week.
    week: Mapped[str] = mapped_column(String(10), nullable=False)
    # queued -> done | failed
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="queued")
    task_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    # {"since", "commits", "files": [...]}
    sample: Mapped[dict] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    # Ranked: [{"rank", "severity", "category", "file", "line", "title", "detail", "fix"}]
    findings: Mapped[list] = mapped_column(
        JSONB, nullable=False, default=list, server_default=text("'[]'::jsonb")
    )
    report: Mapped[str] = mapped_column(Text, nullable=False, default="")
    # [{"finding": rank, "task_id", "skipped", "reason"}]
    filed: Mapped[list] = mapped_column(
        JSONB, nullable=False, default=list, server_default=text("'[]'::jsonb")
    )
    error: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        Index("uq_quality_audits_project_week", "tenant_id", "project_id", "week", unique=True),
    )

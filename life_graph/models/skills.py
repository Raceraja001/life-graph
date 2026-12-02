"""The agent-skills catalog and its benchmark runs (migration 075).

race-app docs/research/2026-12-02-skills-management/04-decision.md. A skill
is a folder of text (``SKILL.md`` plus references) that may be mounted
read-only into a coding agent's sandbox (services/skills/mount.py). Each row
records where it came from (repo at a pinned sha, licence), what it is for
(scope, activation mode), exactly what it contains (the files, a per-file
sha256 manifest and a package digest, capped at 20 KB) and where it is in its
lifecycle: ``quarantine -> trial -> active | retired``, with the reason and an
append-only history.

``skill_bench_runs`` is one benchmark dispatch: one arm (a skill, or
``baseline``) on one task of the fixed suite (services/skills/bench_suite.py),
and what the deterministic graders measured once it finished.

Tenant-scoped (CHARTER invariant 4). Classified in scripts/move_tenant_data.py:
the catalog is configuration (LEAVE_CONFIG), the runs operational history
(LEAVE_OPERATIONAL).
"""

from __future__ import annotations

import uuid
from datetime import datetime  # noqa: TC003

from sqlalchemy import Boolean, DateTime, Float, Index, Integer, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from life_graph.models.base import Base, _utcnow


class SkillCatalogEntry(Base):
    """One agent skill: its source, contents, scope and lifecycle status."""

    __tablename__ = "skill_catalog"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    # "github:<owner>/<repo>" or "local:<project name>" (a registered project's repo).
    source_repo: Mapped[str] = mapped_column(String(200), nullable=False)
    # The full commit sha the files were read at, and the folder inside the repo.
    source_sha: Mapped[str] = mapped_column(String(64), nullable=False)
    source_path: Mapped[str] = mapped_column(String(300), nullable=False, default="")
    licence: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    # Task types the skill is for (e.g. ["ui"]); only matching tasks get it mounted.
    scope: Mapped[list] = mapped_column(
        JSONB, nullable=False, default=list, server_default=text("'[]'::jsonb")
    )
    # Benchmark areas it claims to fix (bench_suite areas), for the admission test.
    claims: Mapped[list] = mapped_column(
        JSONB, nullable=False, default=list, server_default=text("'[]'::jsonb")
    )
    # always | on_request | by_task_type
    activation: Mapped[str] = mapped_column(String(16), nullable=False, default="by_task_type")
    # {relative path: text} -- what is mounted (text only, never executed).
    files: Mapped[dict] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    # {relative path: sha256} of ``files``, and of the files as fetched upstream.
    manifest: Mapped[dict] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    upstream_manifest: Mapped[dict] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    # sha256 over the sorted manifest: what the owner acknowledges.
    digest: Mapped[str] = mapped_column(String(64), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    # The intake safety scan: {"findings": [...], "scripts": [...]}.
    scan: Mapped[dict] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    # quarantine | trial | active | retired
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="quarantine")
    status_reason: Mapped[str] = mapped_column(Text, nullable=False, default="")
    # [{at, from, to, reason, by}] -- append-only.
    history: Mapped[list] = mapped_column(
        JSONB, nullable=False, default=list, server_default=text("'[]'::jsonb")
    )
    # The digest the owner acknowledged (None until then) and when.
    acknowledged_digest: Mapped[str | None] = mapped_column(String(64), nullable=True)
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    # The per-skill off-switch for mounting (the global one is a setting).
    mount_enabled: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=text("true")
    )
    # The owner's override of the automatic decision: {status, at, note} or {}.
    override: Mapped[dict] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    # The latest benchmark summary (services/skills/bench.py summarize()).
    bench: Mapped[dict] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    properties: Mapped[dict] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow
    )

    __table_args__ = (
        Index("uq_skill_catalog_tenant_name", "tenant_id", "name", unique=True),
        Index("ix_skill_catalog_tenant_status", "tenant_id", "status"),
    )


class SkillBenchRun(Base):
    """One benchmark dispatch: one arm on one suite task, and its grades."""

    __tablename__ = "skill_bench_runs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[str] = mapped_column(String(64), nullable=False)
    # ISO week the run counts against ("2026-W49").
    week: Mapped[str] = mapped_column(String(10), nullable=False)
    # A catalog skill name, or "baseline".
    arm: Mapped[str] = mapped_column(String(64), nullable=False)
    # The skill's digest the run used ("" for the baseline).
    arm_digest: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    task_key: Mapped[str] = mapped_column(String(64), nullable=False)
    base_commit: Mapped[str] = mapped_column(String(64), nullable=False)
    # The dev task that ran it (agent_tasks.id), set once queued.
    task_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    # queued | done | failed (the run itself broke: no grades) | cancelled
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="queued")
    # {grader: value} -- see services/skills/bench.py GRADERS.
    grades: Mapped[dict] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    # Every grader at its target (the task's "fail" for the admission test is not passed).
    passed: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    cost_usd: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    rounds: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    diff_lines: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    # Claude Code's run log showed the skill being used (None for the baseline).
    skill_used: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    error: Mapped[str | None] = mapped_column(String(300), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow
    )
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        Index("ix_skill_bench_runs_tenant_week", "tenant_id", "week"),
        Index("ix_skill_bench_runs_tenant_arm", "tenant_id", "arm"),
        Index("ix_skill_bench_runs_task", "tenant_id", "task_id"),
    )

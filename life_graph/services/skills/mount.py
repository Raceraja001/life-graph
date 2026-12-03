"""Which skills a claude_code run gets, staged read-only for its sandbox.

race-app docs/research/2026-12-02-ui-skills.md, "How we'd wire it": the skills
go read-only at ``$CLAUDE_CONFIG_DIR/skills`` (Claude Code's user skills), and
only for a run that also gets ``ui-check`` -- a UI task of a project with a
``ui_recipe``, run by claude_code in the task runtime (``ui_inrun.recipe_for``).
``RuntimeRequest.read_only_binds`` cannot carry them (its targets must sit
under /work), so the runtime has its own ``skills`` field (task_runtime.py).

What is mounted:

- a benchmark run (``properties.skill_bench``): exactly its arm's skill, or
  nothing for the baseline -- whatever the skill's status, as long as the owner
  acknowledged its current digest and it is not switched off;
- any other UI run: the ``active`` skills whose scope includes ``ui``, plus the
  owner's house rules (services/design/house_rules.py) when the project follows
  them -- life-graph's own text, staged as ``house-rules/SKILL.md``. A benchmark
  run never gets them: its arms must differ by one skill only.

Off-switches: ``skills_mount_enabled`` (all skills) and each skill's
``mount_enabled``. Only text files are staged; a file the intake scan flagged as
a script is never written. Nothing in the staged folder is executed by us.
"""

from __future__ import annotations

import contextlib
import logging
import shutil
import uuid
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.config import settings
from life_graph.models.db import AgentTask
from life_graph.services.dev import sandbox
from life_graph.services.skills import catalog, scan
from life_graph.storage.database import async_session

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

UI_SCOPE = "ui"
BASELINE = "baseline"


@dataclass
class Staged:
    """A staged skills folder (mount it at ``<CLAUDE_CONFIG_DIR>/skills``)."""

    path: Path | None
    names: list[str] = field(default_factory=list)
    arm: str | None = None  # a benchmark run's arm, else None


def target_for(config_dir: str) -> str:
    return f"{config_dir.rstrip('/')}/skills"


async def _bench_arm(session: AsyncSession, tenant_id: str, task_id: str) -> dict | None:
    try:
        pk = uuid.UUID(str(task_id))
    except ValueError:
        return None
    row = (
        await session.execute(
            select(AgentTask.properties).where(AgentTask.id == pk, AgentTask.tenant_id == tenant_id)
        )
    ).scalar_one_or_none()
    bench = (row or {}).get("skill_bench") if isinstance(row, dict) else None
    return bench if isinstance(bench, dict) else None


async def choose(
    session: AsyncSession, tenant_id: str, task_id: str
) -> tuple[list[Any], str | None]:
    """(catalog entries to mount, the benchmark arm or None). The caller already
    decided this is a UI run (ui_inrun.recipe_for)."""
    if not settings.skills_mount_enabled:
        return [], None
    bench = await _bench_arm(session, tenant_id, task_id)
    if bench is not None:
        arm = str(bench.get("arm") or "")
        if arm == BASELINE or not arm:
            return [], BASELINE
        entry = await catalog.get(session, tenant_id, arm)
        ok = (
            entry is not None
            and entry.mount_enabled
            and entry.acknowledged_digest == entry.digest
            and entry.status != catalog.RETIRED
            and (not bench.get("digest") or bench["digest"] == entry.digest)
        )
        return ([entry] if ok else []), arm
    entries = [
        e
        for e in await catalog.list_entries(session, tenant_id)
        if e.status == catalog.ACTIVE and UI_SCOPE in (e.scope or []) and catalog.mountable_now(e)
    ]
    return entries, None


def stage(entries: list[Any], extra: dict[str, dict[str, str]] | None = None) -> Path | None:
    """A fresh read-only folder ``<root>/skills-<id>/<name>/...`` under the driver
    staging root (a runtime bind root); None when there is nothing to mount.

    *extra* is life-graph's own skills, ``{name: {relative path: text}}`` (the house
    rules); a catalog skill of the same name wins."""
    extra = {n: f for n, f in (extra or {}).items() if n not in {e.name for e in entries}}
    if not entries and not extra:
        return None
    root = sandbox.driver_creds_root().resolve()
    root.mkdir(parents=True, exist_ok=True)
    dest = root / f"skills-{uuid.uuid4().hex[:16]}"
    dest.mkdir(mode=0o755)
    for entry in entries:
        files = scan.mountable(entry.files or {}, (entry.scan or {}).get("scripts") or [])
        base = dest / entry.name
        for rel, text in files.items():
            if not scan.safe_path(rel):
                continue
            target = base.joinpath(*PurePosixPath(rel).parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
            target.chmod(0o444)
    for name, files in sorted(extra.items()):
        for rel, text in files.items():
            if not scan.safe_path(rel):
                continue
            target = (dest / name).joinpath(*PurePosixPath(rel).parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
            target.chmod(0o444)
    for folder in sorted((p for p in dest.rglob("*") if p.is_dir()), reverse=True):
        folder.chmod(0o555)
    dest.chmod(0o555)
    return dest


def unstage(dest: Path | None) -> None:
    if dest is None:
        return
    for p in [dest, *dest.rglob("*")]:
        if p.is_dir():
            with contextlib.suppress(OSError):
                p.chmod(0o755)
    shutil.rmtree(dest, ignore_errors=True)


async def plan(
    tenant_id: str, task_id: str, extra: dict[str, dict[str, str]] | None = None
) -> Staged:
    """Choose and stage the skills for one UI run (best-effort: never raises).

    *extra*: life-graph's own skills for this run (see :func:`stage`), left out of a
    benchmark run."""
    try:
        async with async_session() as session:
            entries, arm = await choose(session, tenant_id, task_id)
        own = {} if arm is not None else dict(extra or {})
        names = [e.name for e in entries] + sorted(
            n for n in own if n not in {e.name for e in entries}
        )
        return Staged(stage(entries, own), names, arm)
    except Exception:  # noqa: BLE001 -- a skill must never fail the run
        logger.warning("Skills: could not stage skills for %s", task_id, exc_info=True)
        return Staged(None)

"""The skills catalog: intake, acknowledgement, edits, updates, status changes.

Lifecycle (race-app docs/research/2026-12-02-skills-management/04-decision.md):
``quarantine -> trial -> active | retired``.

- **Intake** reads the folder at a pinned sha (fetch.py), scans it (scan.py) and
  stores it in ``quarantine``. A refused scan stores nothing.
- **Acknowledge** is the owner's, per digest: the API refuses a delegate. An
  acknowledged skill waits in quarantine for the admission test (bench.py), which
  moves it to ``trial`` or ``retired``.
- **Edit** (a local overlay, e.g. a trimmed SKILL.md) changes the digest, so the
  skill goes back to quarantine and needs a new acknowledgement.
- **Update** to a new upstream sha applies only to an unedited copy; an edited
  one is left as it is and the drift is reported.
- **Override**: the owner may set any status; the decision rule then leaves it.

Every change appends to ``history``. The API (api/skill_catalog.py) decides who
may call what; this module only records who did.
"""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.config import settings
from life_graph.models.db import Project
from life_graph.models.skills import SkillCatalogEntry
from life_graph.services.skills import fetch, scan

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

QUARANTINE, TRIAL, ACTIVE, RETIRED = "quarantine", "trial", "active", "retired"
STATUSES = (QUARANTINE, TRIAL, ACTIVE, RETIRED)
ACTIVATIONS = ("always", "on_request", "by_task_type")
MAX_HISTORY = 200


class CatalogError(Exception):
    """A catalog request refused; ``status`` is the HTTP code."""

    def __init__(self, status: int, message: str, detail: Any = None) -> None:
        super().__init__(message)
        self.status = status
        self.detail = detail


def _now() -> datetime:
    return datetime.now(UTC)


def record(entry: SkillCatalogEntry, to: str, reason: str, by: str) -> None:
    """Set *entry*'s status and append the change to its history."""
    history = list(entry.history or [])
    history.append(
        {"at": _now().isoformat(), "from": entry.status, "to": to, "reason": reason, "by": by}
    )
    entry.history = history[-MAX_HISTORY:]
    entry.status = to
    entry.status_reason = reason


async def get(session: AsyncSession, tenant_id: str, name: str) -> SkillCatalogEntry | None:
    return (
        await session.execute(
            select(SkillCatalogEntry).where(
                SkillCatalogEntry.tenant_id == tenant_id, SkillCatalogEntry.name == name
            )
        )
    ).scalar_one_or_none()


async def list_entries(session: AsyncSession, tenant_id: str) -> list[SkillCatalogEntry]:
    return list(
        (
            await session.execute(
                select(SkillCatalogEntry)
                .where(SkillCatalogEntry.tenant_id == tenant_id)
                .order_by(SkillCatalogEntry.name)
            )
        )
        .scalars()
        .all()
    )


def _apply_overlay(files: dict[str, str], overlay: dict[str, str | None] | None) -> dict[str, str]:
    out = dict(files)
    for path, text in (overlay or {}).items():
        if text is None:
            out.pop(path, None)
        else:
            out[path] = text
    return out


def _check_scan(files: dict[str, str], executables: tuple[str, ...]) -> dict:
    result = scan.scan(files, executables=executables, max_bytes=settings.skills_max_bytes)
    if not result["ok"]:
        raise CatalogError(422, "refused at intake: " + "; ".join(result["refused"]), result)
    return result


async def _local_path(session: AsyncSession, tenant_id: str, source_repo: str) -> Path | None:
    """A ``local:<project>`` source's repository, from the project registry only."""
    if not source_repo.startswith("local:"):
        return None
    name = source_repo.removeprefix("local:")
    project = (
        await session.execute(
            select(Project).where(Project.tenant_id == tenant_id, Project.name == name)
        )
    ).scalar_one_or_none()
    return Path(project.path) if project is not None and project.path else None


async def intake(
    session: AsyncSession,
    tenant_id: str,
    *,
    source_repo: str,
    sha: str,
    path: str = "",
    include: list[str] | None = None,
    overlay: dict[str, str | None] | None = None,
    licence: str,
    scope: list[str],
    claims: list[str],
    activation: str = "by_task_type",
    by: str,
    note: str = "",
) -> SkillCatalogEntry:
    """Fetch, scan and store a new skill in quarantine. 409 when the name exists."""
    if activation not in ACTIVATIONS:
        raise CatalogError(400, f"activation must be one of {', '.join(ACTIVATIONS)}")
    try:
        got = await fetch.fetch(
            source_repo, sha, path, include=include,
            local_path=await _local_path(session, tenant_id, source_repo),
        )  # fmt: skip
    except fetch.FetchError as exc:
        raise CatalogError(422, f"could not read the skill: {exc}") from exc
    files = _apply_overlay(got.files, overlay)
    result = _check_scan(files, got.executables)
    name = result["name"]
    if await get(session, tenant_id, name) is not None:
        raise CatalogError(409, f"skill {name!r} is already in the catalog (use update)")
    manifest = scan.manifest_of(files)
    entry = SkillCatalogEntry(
        tenant_id=tenant_id,
        name=name,
        description=result["description"][:2000],
        source_repo=source_repo,
        source_sha=got.sha,
        source_path=path,
        licence=licence,
        scope=list(scope),
        claims=list(claims),
        activation=activation,
        files=files,
        manifest=manifest,
        upstream_manifest=scan.manifest_of(got.files),
        digest=scan.digest_of(manifest),
        size_bytes=result["size_bytes"],
        scan={
            "findings": result["findings"],
            "scripts": result["scripts"],
            "skipped": got.skipped,
            "at": _now().isoformat(),
        },
        status=QUARANTINE,
        status_reason="",
        history=[],
    )
    why = "intake: waiting for the owner's acknowledgement of this digest"
    record(entry, QUARANTINE, f"{why}{f' ({note})' if note else ''}", by)
    session.add(entry)
    await session.flush()
    return entry


async def acknowledge(
    session: AsyncSession, tenant_id: str, name: str, digest: str, *, by: str
) -> SkillCatalogEntry:
    """The owner's acknowledgement of exactly this digest (the caller checked it is the owner)."""
    entry = await _must(session, tenant_id, name)
    if entry.status != QUARANTINE:
        raise CatalogError(409, f"{name} is {entry.status}, not in quarantine")
    if digest != entry.digest:
        raise CatalogError(409, "that digest is not the skill's current contents (it changed)")
    entry.acknowledged_digest = digest
    entry.acknowledged_at = _now()
    record(entry, QUARANTINE, "acknowledged by the owner; waiting for the admission test", by)
    return entry


async def edit(
    session: AsyncSession,
    tenant_id: str,
    name: str,
    overlay: dict[str, str | None],
    *,
    by: str,
    note: str = "",
) -> SkillCatalogEntry:
    """Change files locally. The copy becomes 'edited' and goes back to quarantine."""
    entry = await _must(session, tenant_id, name)
    files = _apply_overlay(entry.files or {}, overlay)
    result = _check_scan(files, ())
    if result["name"] != entry.name:
        raise CatalogError(422, "an edit may not rename the skill")
    _store_files(entry, files, result)
    record(
        entry,
        QUARANTINE,
        f"edited locally{f' ({note})' if note else ''}; needs a new acknowledgement",
        by,
    )
    return entry


def _store_files(entry: SkillCatalogEntry, files: dict[str, str], result: dict) -> None:
    entry.files = files
    entry.manifest = scan.manifest_of(files)
    entry.digest = scan.digest_of(entry.manifest)
    entry.size_bytes = result["size_bytes"]
    entry.description = result["description"][:2000]
    entry.scan = {
        "findings": result["findings"],
        "scripts": result["scripts"],
        "at": _now().isoformat(),
    }
    entry.acknowledged_digest = None
    entry.acknowledged_at = None


async def update(
    session: AsyncSession, tenant_id: str, name: str, sha: str, *, by: str
) -> dict[str, Any]:
    """Move an unedited copy to *sha*. An edited copy is left alone and its drift reported."""
    entry = await _must(session, tenant_id, name)
    drift = scan.drift(entry.files or {}, entry.upstream_manifest or {})
    if drift["edited"]:
        return {"applied": False, "reason": "the stored copy was edited locally", "drift": drift}
    include = sorted((entry.upstream_manifest or {}).keys()) or None
    try:
        got = await fetch.fetch(
            entry.source_repo, sha, entry.source_path, include=None,
            local_path=await _local_path(session, tenant_id, entry.source_repo),
        )  # fmt: skip
    except fetch.FetchError as exc:
        raise CatalogError(422, f"could not read the skill: {exc}") from exc
    files = {p: t for p, t in got.files.items() if include is None or p in include}
    result = _check_scan(files, got.executables)
    if result["name"] != entry.name:
        raise CatalogError(422, "the update renames the skill; take it in as a new one")
    if scan.manifest_of(files) == entry.manifest:
        entry.source_sha = got.sha
        return {"applied": False, "reason": "no change in the skill's files", "drift": drift}
    old = entry.source_sha
    entry.source_sha = got.sha
    entry.upstream_manifest = scan.manifest_of(files)
    _store_files(entry, files, result)
    record(
        entry, QUARANTINE, f"updated {old[:7]} -> {got.sha[:7]}; needs a new acknowledgement", by
    )
    return {"applied": True, "drift": drift}


async def set_mount(
    session: AsyncSession, tenant_id: str, name: str, enabled: bool, *, by: str
) -> SkillCatalogEntry:
    entry = await _must(session, tenant_id, name)
    entry.mount_enabled = enabled
    history = list(entry.history or [])
    history.append(
        {"at": _now().isoformat(), "from": entry.status, "to": entry.status,
         "reason": f"mounting switched {'on' if enabled else 'off'}", "by": by}
    )  # fmt: skip
    entry.history = history[-MAX_HISTORY:]
    return entry


async def override(
    session: AsyncSession,
    tenant_id: str,
    name: str,
    status: str | None,
    *,
    by: str,
    note: str = "",
) -> SkillCatalogEntry:
    """The owner's override: pin *status* (the decision rule then leaves it), or
    clear the override with None (the rule decides again on the next run)."""
    entry = await _must(session, tenant_id, name)
    if status is None:
        entry.override = {}
        record(entry, entry.status, "owner override cleared", by)
        return entry
    if status not in (TRIAL, ACTIVE, RETIRED):
        raise CatalogError(400, "override status must be trial, active or retired")
    if status != RETIRED and entry.acknowledged_digest != entry.digest:
        raise CatalogError(409, "acknowledge the skill's current digest first")
    entry.override = {"status": status, "at": _now().isoformat(), "note": note[:500]}
    record(entry, status, f"owner override{f': {note}' if note else ''}", by)
    return entry


async def _must(session: AsyncSession, tenant_id: str, name: str) -> SkillCatalogEntry:
    entry = await get(session, tenant_id, name)
    if entry is None:
        raise CatalogError(404, f"no skill named {name!r}")
    return entry


def mountable_now(entry: SkillCatalogEntry) -> bool:
    """Acknowledged at its current digest and not switched off."""
    return bool(
        entry.mount_enabled
        and entry.acknowledged_digest
        and entry.acknowledged_digest == entry.digest
        and entry.status in (TRIAL, ACTIVE)
    )


def serialize(entry: SkillCatalogEntry, *, with_files: bool = False) -> dict[str, Any]:
    """One skill as the API and the race-app Skills card read it."""
    out: dict[str, Any] = {
        "name": entry.name,
        "description": entry.description,
        "source": {
            "repo": entry.source_repo,
            "sha": entry.source_sha,
            "path": entry.source_path,
        },
        "licence": entry.licence,
        "scope": list(entry.scope or []),
        "claims": list(entry.claims or []),
        "activation": entry.activation,
        "manifest": dict(entry.manifest or {}),
        "digest": entry.digest,
        "size_bytes": entry.size_bytes,
        "scan": dict(entry.scan or {}),
        "status": entry.status,
        "status_reason": entry.status_reason,
        "history": list(entry.history or [])[-20:],
        "acknowledged": bool(
            entry.acknowledged_digest and entry.acknowledged_digest == entry.digest
        ),
        "acknowledged_at": entry.acknowledged_at.isoformat() if entry.acknowledged_at else None,
        "needs_ack": entry.status == QUARANTINE and entry.acknowledged_digest != entry.digest,
        "mount_enabled": entry.mount_enabled,
        "mounted": mountable_now(entry),
        "override": dict(entry.override or {}),
        "drift": scan.drift(entry.files or {}, entry.upstream_manifest or {}),
        "bench": dict(entry.bench or {}),
        "updated_at": entry.updated_at.isoformat() if entry.updated_at else None,
    }
    if with_files:
        out["files"] = dict(entry.files or {})
    return out

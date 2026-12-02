"""The agent-skills catalog: list, intake, acknowledge, override, benchmark status.

Prefix ``/skill-catalog`` (``/skills`` is the distiller's procedural skills,
api/skills.py -- a different thing). services/skills/ holds the logic; race-app's
Skills card reads ``GET /skill-catalog``.

Who may do what (api/approval_identity.py):

- **acknowledge** a quarantined skill (per digest) and **override** its status:
  the owner only. A delegate -- an agent under the owner's key saying
  ``X-Decided-By: delegate`` -- is refused (403), like the keep sample.
- **switch mounting on**: the owner only; switching it **off** is open to any
  caller (an off-switch must never wait for a person).
- **intake**, **edit**, **update**: any authenticated caller; each puts the skill
  in quarantine, where only the owner can let it out.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import select

from life_graph.api.approval_identity import decided_by, owner_only, resolver
from life_graph.api.responses import success_response
from life_graph.config import settings
from life_graph.core.tenant import get_current_tenant_id
from life_graph.models.skills import SkillBenchRun
from life_graph.services.skills import bench, bench_suite, catalog
from life_graph.storage.database import async_session

router = APIRouter(prefix="/skill-catalog", tags=["skills"])

DELEGATE_REFUSED = "{what} is the owner's own decision: an agent acting under the owner's delegation may not make it."


def _owner(request: Request, what: str) -> str:
    """403 unless a person (the owner) is deciding; returns the decider label."""
    owner_only(request, what)
    if decided_by(request) != "owner":
        raise HTTPException(status_code=403, detail=DELEGATE_REFUSED.format(what=what))
    return "owner"


def _who(request: Request) -> str:
    return "owner" if decided_by(request) == "owner" else f"delegate ({resolver(request)})"


def _error(exc: catalog.CatalogError) -> HTTPException:
    return HTTPException(status_code=exc.status, detail=str(exc))


class IntakeBody(BaseModel):
    model_config = {"extra": "forbid"}

    source_repo: str = Field(..., max_length=200, examples=["github:addyosmani/web-quality-skills"])
    sha: str = Field(..., min_length=7, max_length=64)
    path: str = Field("", max_length=300, examples=["skills/accessibility"])
    include: list[str] | None = Field(None, max_length=50)
    overlay: dict[str, str | None] | None = None
    licence: str = Field(..., max_length=64, examples=["MIT"])
    scope: list[str] = Field(default_factory=lambda: ["ui"], max_length=10)
    claims: list[str] = Field(default_factory=list, max_length=len(bench_suite.AREAS))
    activation: Literal["always", "on_request", "by_task_type"] = "by_task_type"
    note: str = Field("", max_length=300)


class AckBody(BaseModel):
    model_config = {"extra": "forbid"}

    digest: str = Field(..., min_length=64, max_length=64)


class EditBody(BaseModel):
    model_config = {"extra": "forbid"}

    overlay: dict[str, str | None]
    note: str = Field("", max_length=300)


class UpdateBody(BaseModel):
    model_config = {"extra": "forbid"}

    sha: str = Field(..., min_length=7, max_length=64)


class MountBody(BaseModel):
    model_config = {"extra": "forbid"}

    enabled: bool


class OverrideBody(BaseModel):
    model_config = {"extra": "forbid"}

    status: Literal["trial", "active", "retired"] | None
    note: str = Field("", max_length=500)


@router.get("", summary="The skills catalog, this week's benchmark and the suite")
async def list_catalog() -> dict[str, Any]:
    """Every skill with its status, reason, digest, scan, drift and its latest
    benchmark summary (per grader: skill vs baseline, n, verdict; cost; used)."""
    tenant_id = get_current_tenant_id()
    async with async_session() as session:
        entries = await catalog.list_entries(session, tenant_id)
        week = await bench.week_status(session, tenant_id, datetime.now(UTC))
    return success_response(
        data={
            "skills": [catalog.serialize(e) for e in entries],
            "mount_enabled": settings.skills_mount_enabled,
            "bench": week,
            "suite": [
                {"key": t.key, "area": t.area, "base_commit": t.base_commit, "expect": t.expect}
                for t in bench_suite.SUITE
            ],
            "graders": list(bench.GRADERS),
        }
    )


@router.get("/{name}", summary="One skill, with its files")
async def get_skill(name: str) -> dict[str, Any]:
    async with async_session() as session:
        entry = await catalog.get(session, get_current_tenant_id(), name)
    if entry is None:
        raise HTTPException(status_code=404, detail=f"no skill named {name!r}")
    return success_response(data=catalog.serialize(entry, with_files=True))


@router.get("/{name}/runs", summary="A skill's (or the baseline's) benchmark runs")
async def list_runs(name: str) -> dict[str, Any]:
    tenant_id = get_current_tenant_id()
    async with async_session() as session:
        rows = (
            await session.execute(
                select(SkillBenchRun)
                .where(SkillBenchRun.tenant_id == tenant_id, SkillBenchRun.arm == name)
                .order_by(SkillBenchRun.created_at.desc())
                .limit(200)
            )
        ).scalars()
        runs = [
            {
                "id": str(r.id),
                "week": r.week,
                "task_key": r.task_key,
                "task_id": r.task_id,
                "status": r.status,
                "grades": r.grades,
                "passed": r.passed,
                "cost_usd": r.cost_usd,
                "skill_used": r.skill_used,
                "error": r.error,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }  # fmt: skip
            for r in rows
        ]
    return success_response(data={"arm": name, "runs": runs})


@router.post("/intake", status_code=201, summary="Take a skill in at a pinned sha (to quarantine)")
async def intake(body: IntakeBody, request: Request) -> dict[str, Any]:
    """Fetch the folder at the sha (git plumbing only, nothing run), scan it and
    store it in quarantine. 422 when the scan refuses it (no SKILL.md with name
    and description, over 20 KB, binary or unsafe paths); 409 when it exists."""
    bad = [c for c in body.claims if c not in bench_suite.AREAS]
    if bad:
        raise HTTPException(status_code=400, detail=f"unknown areas: {', '.join(bad)}")
    try:
        async with async_session() as session:
            entry = await catalog.intake(
                session, get_current_tenant_id(),
                source_repo=body.source_repo, sha=body.sha, path=body.path,
                include=body.include, overlay=body.overlay, licence=body.licence,
                scope=body.scope, claims=body.claims, activation=body.activation,
                by=_who(request), note=body.note,
            )  # fmt: skip
            await session.commit()
            data = catalog.serialize(entry)
    except catalog.CatalogError as exc:
        raise _error(exc) from exc
    return success_response(data=data)


@router.post("/{name}/acknowledge", summary="Acknowledge a quarantined skill's digest (owner)")
async def acknowledge(name: str, body: AckBody, request: Request) -> dict[str, Any]:
    """The owner has read the skill (its files and scan findings) at this digest.
    403 for a non-owner or a delegate; 409 when the digest is not current."""
    who = _owner(request, "Acknowledging a skill")
    try:
        async with async_session() as session:
            entry = await catalog.acknowledge(
                session, get_current_tenant_id(), name, body.digest, by=who
            )
            await session.commit()
            data = catalog.serialize(entry)
    except catalog.CatalogError as exc:
        raise _error(exc) from exc
    return success_response(data=data)


@router.post("/{name}/edit", summary="Edit a skill's files locally (back to quarantine)")
async def edit(name: str, body: EditBody, request: Request) -> dict[str, Any]:
    try:
        async with async_session() as session:
            entry = await catalog.edit(
                session, get_current_tenant_id(), name, body.overlay, by=_who(request),
                note=body.note,
            )  # fmt: skip
            await session.commit()
            data = catalog.serialize(entry)
    except catalog.CatalogError as exc:
        raise _error(exc) from exc
    return success_response(data=data)


@router.post("/{name}/update", summary="Move an unedited skill to a new upstream sha")
async def update(name: str, body: UpdateBody, request: Request) -> dict[str, Any]:
    """Applies only when the stored copy is unedited; otherwise reports the drift."""
    try:
        async with async_session() as session:
            result = await catalog.update(
                session, get_current_tenant_id(), name, body.sha, by=_who(request)
            )
            await session.commit()
    except catalog.CatalogError as exc:
        raise _error(exc) from exc
    return success_response(data=result)


@router.post("/{name}/mount", summary="Switch mounting a skill on (owner) or off (anyone)")
async def set_mount(name: str, body: MountBody, request: Request) -> dict[str, Any]:
    who = _owner(request, "Switching a skill's mounting on") if body.enabled else _who(request)
    try:
        async with async_session() as session:
            entry = await catalog.set_mount(
                session, get_current_tenant_id(), name, body.enabled, by=who
            )
            await session.commit()
            data = catalog.serialize(entry)
    except catalog.CatalogError as exc:
        raise _error(exc) from exc
    return success_response(data=data)


@router.post("/{name}/override", summary="Override a skill's status, or clear it (owner)")
async def override(name: str, body: OverrideBody, request: Request) -> dict[str, Any]:
    """The decision rule then leaves the skill alone until the override is cleared
    (``status: null``). 403 for a non-owner or a delegate."""
    who = _owner(request, "Overriding a skill's status")
    try:
        async with async_session() as session:
            entry = await catalog.override(
                session, get_current_tenant_id(), name, body.status, by=who, note=body.note
            )
            await session.commit()
            data = catalog.serialize(entry)
    except catalog.CatalogError as exc:
        raise _error(exc) from exc
    return success_response(data=data)

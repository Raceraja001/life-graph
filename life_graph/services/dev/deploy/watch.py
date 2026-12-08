"""The dev-task runner's deploy loop: keep previews and proposals in step with the repos.

Every ``product_deploy_poll_seconds``, for each project with ``product_deploy`` on:

- each open pull request, and each finished task branch still waiting for its PR or merge
  approval, has a preview of its newest commit;
- a preview whose branch is closed or merged, or that has had no new commit for
  ``product_deploy_preview_days``, is removed;
- the base branch's newest commit is proposed for production, once. With ``product_deploy``
  set to ``previews`` nothing is ever proposed: the base branch gets a preview instead.

Waiting rows are worked through one at a time, the owner's approved releases first.
"""

from __future__ import annotations

import asyncio
import json
import logging
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from sqlalchemy import case, select

from life_graph.config import settings
from life_graph.models.db import Approval, ProductRelease, Project
from life_graph.services.dev import github_pr
from life_graph.services.dev.deploy import flow, host, rollout, router

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import async_sessionmaker

logger = logging.getLogger(__name__)

WORK_POLL_SECONDS = 5


@dataclass(frozen=True)
class Branch:
    ref: str
    commit: str
    title: str
    pr_number: int | None = None


async def enabled_projects(sf: async_sessionmaker) -> dict[uuid.UUID, dict[str, Any]]:
    async with sf() as session:
        found = await session.execute(select(Project).where(Project.is_active.is_(True)))
        return {
            p.id: {"id": str(p.id), "tenant_id": p.tenant_id, "name": p.name, "path": p.path,
                   "scan_metadata": p.scan_metadata or {}}
            for p in found.scalars()
            if (p.scan_metadata or {}).get("product_deploy") in (True, "previews")
        }  # fmt: skip


async def _git(project: dict[str, Any], *args: str) -> str:
    code, out, err = await github_pr._git(project["path"], *args)
    if code != 0:
        raise host.DeployError(f"git {args[0]} failed: {(err or out)[-200:]}")
    return out


async def _base(project: dict[str, Any], github: bool) -> Branch:
    base = project["scan_metadata"].get("base_branch") or "main"
    ref = f"refs/remotes/origin/{base}" if github else f"refs/heads/{base}"
    commit, _, title = (await _git(project, "log", "-1", "--format=%H %s", ref)).partition(" ")
    return Branch(base, commit, title)


async def _branches(sf: async_sessionmaker, project: dict[str, Any], github: bool) -> list[Branch]:
    """Open PRs and finished task branches. Raises when GitHub cannot say."""
    out: dict[str, Branch] = {}
    async with sf() as session:
        waiting = await session.execute(
            select(Approval).where(
                Approval.tenant_id == project["tenant_id"],
                Approval.kind.in_(("driver_pr", "driver_merge")),
                Approval.status == "pending",
                Approval.payload["project_id"].astext == project["id"],
            )
        )
        for appr in waiting.scalars():
            p = appr.payload or {}
            if p.get("branch") and github_pr._SHA_RE.match(str(p.get("head_commit") or "")):
                title = str(p.get("instruction") or appr.title).strip().splitlines()[0][:120]
                out[p["branch"]] = Branch(p["branch"], p["head_commit"], title)
    if github:
        code, text, err = await github_pr._run(
            [settings.driver_gh_bin, "pr", "list", "--state", "open", "--limit", "30", "--json",
             "number,title,headRefName,headRefOid,isCrossRepository"],
            cwd=project["path"],
        )  # fmt: skip
        if code != 0:
            raise host.DeployError(f"gh pr list failed: {err[-200:]}")
        for pr in json.loads(text or "[]"):
            if not pr["isCrossRepository"]:  # never a stranger's fork
                ref = pr["headRefName"]
                out[ref] = Branch(ref, pr["headRefOid"], pr["title"][:200], pr["number"])
    return list(out.values())


def _new(project: dict[str, Any], kind: str, b: Branch) -> ProductRelease:
    return ProductRelease(
        tenant_id=project["tenant_id"], project_id=uuid.UUID(project["id"]), kind=kind,
        status="queued", commit=b.commit, ref=b.ref, title=b.title, pr_number=b.pr_number,
        details={},
    )  # fmt: skip


async def sync_previews(
    sf: async_sessionmaker, project: dict[str, Any], branches: list[Branch], now: datetime
) -> None:
    pid, tenant = uuid.UUID(project["id"]), project["tenant_id"]
    wanted = {b.ref: b for b in branches}
    stale = now - timedelta(days=settings.product_deploy_preview_days)
    async with sf() as session:
        await flow.lock(session, pid)
        known = await flow.rows(session, tenant, pid, kind=flow.PREVIEW)
        for b in branches:
            mine = [r for r in known if r.ref == b.ref]
            for r in mine:
                r.pr_number = b.pr_number or r.pr_number
                if r.status == "queued" and r.commit != b.commit:
                    r.status, r.reason, r.ended_at = "removed", "Replaced by a newer commit.", now
            if not any(r.commit == b.commit for r in mine):
                session.add(_new(project, flow.PREVIEW, b))
        await session.commit()
    for r in known:
        if r.status not in ("ready", "queued", "failed"):
            continue
        if r.ref not in wanted:
            await rollout.end_preview(sf, r, "Its branch was merged or closed.", closed=True)
        elif r.status == "ready" and r.live_at and r.live_at < stale:
            await rollout.end_preview(sf, r, "No new changes for a few days.")


async def propose(sf: async_sessionmaker, project: dict[str, Any], base: Branch) -> None:
    """Queue the base branch's newest commit for production unless it was already seen."""
    pid = uuid.UUID(project["id"])
    async with sf() as session:
        await flow.lock(session, pid)
        known = await flow.rows(session, project["tenant_id"], pid, kind=flow.PRODUCTION)
        if any(r.commit == base.commit for r in known):
            return
        for r in known:
            if r.status == "queued":
                await flow.supersede(session, r, "A newer version was merged.")
        session.add(_new(project, flow.PRODUCTION, base))
        await session.commit()


async def scan(
    sf: async_sessionmaker, projects: dict[uuid.UUID, dict[str, Any]], now: datetime | None = None
) -> None:
    """Bring every project's rows in step. One project's trouble never stops another's."""
    for project in projects.values():
        github = project["scan_metadata"].get("pr_mode") != "local"
        try:
            if github:
                await _git(project, "fetch", "--quiet", "--prune", "origin")
            base = await _base(project, github)
            previews_only = project["scan_metadata"].get("product_deploy") == "previews"
            if not previews_only:
                await propose(sf, project, base)
            branches = await _branches(sf, project, github)
            if previews_only:
                branches = [base, *(b for b in branches if b.ref != base.ref)]
            await sync_previews(sf, project, branches, now or datetime.now(UTC))
        except (host.DeployError, github_pr.PullRequestError, ValueError) as exc:
            logger.warning("Deploy scan of %s: %s", project["name"], exc)


async def work_one(sf: async_sessionmaker, projects: dict[uuid.UUID, dict[str, Any]]) -> bool:
    """Do the most important waiting row. False when there is none."""
    first = case((ProductRelease.status == "approved", 0), else_=1)
    async with sf() as session:
        found = await session.execute(
            select(ProductRelease)
            .where(
                ProductRelease.status.in_(("approved", "queued")),
                ProductRelease.project_id.in_(list(projects)),
            )
            .order_by(first, ProductRelease.created_at)
            .limit(1)
        )
        row = found.scalar_one_or_none()
    if row is None:
        return False
    project = projects[row.project_id]
    if row.status == "approved":
        step = rollout.go_live
    else:
        step = rollout.preview if row.kind == flow.PREVIEW else rollout.candidate
    logger.info("Deploy: %s %s of %s", step.__name__, row.commit[:7], project["name"])
    try:
        await step(sf, row, project)
    except Exception as exc:
        logger.exception("Deploy step failed")
        # An unexpected error must not loop. Mid-release, undo it like any other failure.
        if step is rollout.go_live:
            await rollout.recover_one(sf, row, project, f"Unexpected error: {type(exc).__name__}")
        else:
            await rollout.stop_alone(row)
            await rollout.save(sf, row, status="failed", port=None, ended_at=datetime.now(UTC),
                               reason=f"Unexpected error: {type(exc).__name__}")  # fmt: skip
    return True


async def clean_removed(sf: async_sessionmaker) -> None:
    """Containers of previews removed from the page (flow.act only marks the row)."""
    async with sf() as session:
        found = await session.execute(
            select(ProductRelease).where(
                ProductRelease.kind == flow.PREVIEW,
                ProductRelease.status == "removed",
                ProductRelease.port.is_not(None),
            )
        )
        gone = list(found.scalars())
    for row in gone:
        await rollout.end_preview(sf, row, row.reason)


class DeployLoop:
    """Runs inside the dev-task runner, which holds the one-runner lock."""

    def __init__(self, sf: async_sessionmaker) -> None:
        self._sf = sf
        self._idle = asyncio.Event()
        self._idle.set()
        self._stopping = False

    async def run(self) -> None:
        scanned = None
        ready = False
        while not self._stopping:
            self._idle.clear()
            try:
                projects = await enabled_projects(self._sf)
                if projects:
                    clock = asyncio.get_running_loop().time()
                    due = scanned is None or clock - scanned >= settings.product_deploy_poll_seconds
                    if (due or not ready) and await router.ensure():
                        ready = False
                    if not ready:
                        await rollout.recover(self._sf, projects)
                        await rollout.reconnect(self._sf)
                        ready = True
                    await clean_removed(self._sf)
                    if due:
                        await scan(self._sf, projects)
                        scanned = clock
                    while not self._stopping and await work_one(self._sf, projects):
                        pass
            except Exception:
                logger.warning("Deploy loop pass failed", exc_info=True)
                ready = False  # settle whatever it left before doing anything else
            finally:
                self._idle.set()
            await asyncio.sleep(WORK_POLL_SECONDS)

    async def stop(self, timeout: float) -> None:
        """Let the step in hand finish: a release must not be cut off half-way."""
        self._stopping = True
        try:
            await asyncio.wait_for(self._idle.wait(), timeout)
        except TimeoutError:
            logger.warning("Deploy step still running at shutdown; the next start recovers it")

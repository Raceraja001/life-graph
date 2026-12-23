"""Learn from what happens to agent work after verification.

Verification says a change is *acceptable*; the user's decision says whether it
was *wanted*. Until now that second signal was dropped: nothing listened to
``driver_pr`` / ``driver_merge`` approvals, and a PR merged or closed directly
on GitHub was invisible. This module records the outcome once per task and
feeds it back:

* **Trust** — :class:`TrustScoreService` success on merge, failure on a
  rejected or closed PR, keyed ``(agent_id=driver, action_type="dev_task",
  project_id)``.
* **Corrections** — a rejected or closed PR becomes a ``reject`` correction
  carrying the user's note, the raw material for preference learning.
* **Review comments** — the user's own comments on the PR (general, review
  and inline code comments) enter the capture spine as pending memories.
  Only the authenticated GitHub user's comments are taken: the repository
  may be public, and anyone else's text would be an injection path into
  memory.

The outcome is stored on the ``driver_pr`` approval's payload (every PR task
has one, with or without a dev-task row), which makes recording idempotent
across the approval subscriber and the GitHub sync job. Rejecting a *merge*
is deliberately not an outcome — the user may simply prefer to merge by hand —
so the sync job settles it from the PR's real state.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.config import settings
from life_graph.core.events import Event, EventBus, EventType, event_bus
from life_graph.models.db import AgentTask, Approval
from life_graph.services.dev import conflict_fix, conflict_rows, flaky_ci, outcome_log, review_panel

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

ACTION_TYPE = "dev_task"
REVIEW_SURFACE = "github_pr_review"
FINAL = ("merged", "pr_rejected", "closed")
_OUTCOME_KEYS = ("outcome", "outcome_at", "outcome_source")
_PR_URL_RE = re.compile(r"^https://github\.com/([\w.-]+)/([\w.-]+)/pull/(\d+)$")


def _project_label(payload: dict[str, Any]) -> str:
    return os.path.basename(str(payload.get("repo_path") or "").rstrip("/")) or "unknown"


async def _other_rounds(session: AsyncSession, pr_approval: Approval) -> list[Approval]:
    """The other approvals that pushed to the same PR ("Update PR #n"), oldest first."""
    url = (pr_approval.payload or {}).get("pr_url")
    if not url or not pr_approval.source_ref:
        return []
    rows = await session.scalars(
        select(Approval)
        .where(
            Approval.tenant_id == pr_approval.tenant_id,
            Approval.kind == "driver_pr",
            Approval.source_ref == pr_approval.source_ref,
            Approval.payload["pr_url"].astext == url,
            Approval.id != pr_approval.id,
        )
        .order_by(Approval.created_at)
    )
    return list(rows.all())


async def record_outcome(
    session: AsyncSession,
    pr_approval: Approval,
    outcome: str,
    *,
    source: str,
    note: str | None = None,
    decided_by: str | None = None,
) -> bool:
    """Record a task's final outcome once. Returns False if already recorded.

    *decided_by* (``owner`` | ``delegate``; None = unknown, e.g. settled on
    GitHub) goes on the outcome log row; only an owner's decision is compared
    with the review panel (``owner_agreement``).
    """
    from life_graph.autonomy.trust.service import TrustScoreService
    from life_graph.services.capture import CaptureService

    if outcome not in FINAL:
        raise ValueError(f"not a final outcome: {outcome}")
    payload = dict(pr_approval.payload or {})
    if payload.get("outcome") in FINAL:
        return False
    # An updated PR has an approval per round: the PR still counts once.
    rounds = await _other_rounds(session, pr_approval)
    settled = next((r.payload for r in rounds if r.payload.get("outcome") in FINAL), None)
    if settled is not None:
        pr_approval.payload = {**payload, **{k: settled.get(k) for k in _OUTCOME_KEYS}}
        return False

    from life_graph.services.dev.change_policy import trust_key

    tenant_id = pr_approval.tenant_id
    driver = payload.get("driver") or "unknown"
    project_id = payload.get("project_id")
    trust = TrustScoreService(session)
    # The driver's overall record (driver selection reads it) and, when the
    # change was described at landing, the record for that kind of change,
    # which is what unattended open/merge reads (services/dev/change_policy.py).
    kind = (payload.get("change") or {}).get("kind")
    agents = [driver, *([trust_key(driver, kind)] if kind else [])]
    for agent in agents:
        if outcome == "merged":
            await trust.record_success(tenant_id, agent, ACTION_TYPE, project_id)
        else:
            await trust.record_failure(tenant_id, agent, ACTION_TYPE, project_id)
    if outcome != "merged":
        await CaptureService(session).record_correction(
            tenant_id,
            kind="reject",
            original=payload.get("summary") or payload.get("instruction"),
            diff_summary=note
            or (
                "PR closed on GitHub without merging"
                if outcome == "closed"
                else "User declined to open a PR for this change"
            ),
            context={
                "task_id": payload.get("task_id"),
                "instruction": payload.get("instruction"),
                "branch": payload.get("branch"),
                "pr_url": payload.get("pr_url"),
                "driver": driver,
                "outcome": outcome,
            },
            domain_tags=["code", ACTION_TYPE, f"project:{_project_label(payload)}"],
        )

    now = datetime.now(UTC).isoformat()
    for row in (pr_approval, *rounds):
        row.payload = {
            **(row.payload or {}),
            "outcome": outcome,
            "outcome_at": now,
            "outcome_source": source,
        }

    task_id = payload.get("task_id")
    try:
        task = await session.get(AgentTask, uuid.UUID(str(task_id))) if task_id else None
    except ValueError:
        task = None
    if task is not None:
        task.properties = {**(task.properties or {}), "outcome": outcome}

    # The outcome log (calibration, services/dev/outcome_log.py) beside the
    # trust record above: the owner's decision on the task's latest dispatch,
    # with the review panel's verdict as it stood then (its shadow runs finish
    # after the dispatch, so this is where the panel's record is read).
    panel = review_panel.panel_for_outcome(task.properties if task is not None else None)
    if panel is not None:
        # Shadow mode's whole point: how often the panel agreed with the owner.
        # A delegate's (an agent's) decision is not the owner's: no agreement.
        panel["decided_by"] = decided_by
        panel["owner_agreement"] = (
            review_panel.agreement(panel.get("verdict"), outcome)
            if decided_by == outcome_log.OWNER
            else None
        )
        logger.info(
            "Review panel (%s) on task %s: %s vs owner %s -> %s",
            panel.get("mode"),
            task_id,
            panel.get("verdict"),
            outcome,
            panel["owner_agreement"],
        )
    await outcome_log.record_decision(
        session, tenant_id, task_id, outcome, decided_by=decided_by, panel=panel, note=note
    )

    logger.info("Dev task %s outcome: %s (%s, driver=%s)", task_id, outcome, source, driver)
    return True


async def _pr_approval_for(
    session: AsyncSession, tenant_id: str, task_ref: str | None
) -> Approval | None:
    if not task_ref:
        return None
    # The one that opened the PR; the newest of them when it was updated since.
    return (
        await session.execute(
            select(Approval)
            .where(
                Approval.tenant_id == tenant_id,
                Approval.kind == "driver_pr",
                Approval.source_ref == task_ref,
            )
            .order_by(
                Approval.payload["pr_url"].astext.is_(None),
                Approval.created_at.desc(),
            )
            .limit(1)
        )
    ).scalar_one_or_none()


class DevOutcomeRecorder:
    """Records outcomes when the user resolves PR / merge approvals."""

    def __init__(self, bus: EventBus | None = None) -> None:
        self._bus = bus or event_bus
        self._subscribed = False

    def subscribe(self) -> None:
        if self._subscribed:
            return
        self._bus.subscribe(EventType.APPROVAL_RESOLVED, self._on_resolved)
        self._subscribed = True

    def unsubscribe(self) -> None:
        if not self._subscribed:
            return
        self._bus.unsubscribe(EventType.APPROVAL_RESOLVED, self._on_resolved)
        self._subscribed = False

    async def _on_resolved(self, event: Event) -> None:
        data = event.payload or {}
        if data.get("kind") not in ("driver_pr", "driver_merge"):
            return
        from life_graph.storage.database import async_session

        try:
            async with async_session() as session:
                await self.handle(session, str(data["id"]))
                await session.commit()
        except Exception:
            logger.warning(
                "Could not record dev task outcome for %s", data.get("id"), exc_info=True
            )

    @staticmethod
    async def handle(session: AsyncSession, approval_id: str) -> str | None:
        appr = await session.get(Approval, uuid.UUID(approval_id))
        if appr is None:
            return None
        decided_by = approval_decided_by(appr)
        task_id = (appr.payload or {}).get("task_id")
        updates = ((appr.payload or {}).get("continuation") or {}).get("pr_url")
        if appr.kind == "driver_pr" and appr.status == "rejected" and updates:
            # An update was declined, not the change: its PR is still open.
            await conflict_fix.declined(session, appr)
            await outcome_log.record_decision(
                session, appr.tenant_id, task_id, "update_declined", decided_by=decided_by
            )
            return "update_declined"
        if appr.kind == "driver_pr" and appr.status == "rejected":
            await record_outcome(
                session, appr, "pr_rejected", source="approval",
                note=appr.resolution_note, decided_by=decided_by,
            )  # fmt: skip
            return "pr_rejected"
        if appr.kind == "driver_pr" and appr.status == "approved" and merged_locally(appr):
            # A local-mode project (no remote): approving the PR *is* the merge
            # (services/approvals._apply_driver_pr -> local_merge.merge_locally).
            # 2026-12-04: this was logged as "pr_opened" only, so the task stayed
            # at pr_open and a recurring job's next runs were skipped as its duplicate.
            await record_outcome(
                session, appr, "merged", source="local_merge",
                note=appr.resolution_note, decided_by=decided_by,
            )  # fmt: skip
            return "merged"
        if appr.kind == "driver_pr" and appr.status == "approved":
            # Not the change's fate (the merge is), but a decision: who opened it.
            await outcome_log.record_decision(
                session, appr.tenant_id, task_id, "pr_opened", decided_by=decided_by
            )
            return "pr_opened"
        if appr.kind == "driver_merge" and appr.status == "approved":
            pr = await _pr_approval_for(session, appr.tenant_id, appr.source_ref)
            if pr is not None:
                await record_outcome(
                    session, pr, "merged", source="approval",
                    note=appr.resolution_note, decided_by=decided_by,
                )  # fmt: skip
                return "merged"
        if appr.kind == "driver_merge" and appr.status == "rejected":
            # Not an outcome (the owner may merge by hand), but who declined it.
            await outcome_log.record_decision(
                session, appr.tenant_id, task_id, "merge_declined", decided_by=decided_by
            )
            return "merge_declined"
        return None


def merged_locally(appr: Approval) -> bool:
    """Whether this approved ``driver_pr`` merged the branch into the local base branch."""
    payload = appr.payload or {}
    return bool(payload.get("merged_locally") and payload.get("merge_commit"))


async def settle_local_merges(session_factory) -> list[dict[str, Any]]:
    """Record ``merged`` for local merges whose outcome was never recorded.

    Approvals resolved before the recorder knew about local mode (2026-12-04)
    kept their task at ``pr_open`` for good. Idempotent (record_outcome skips a
    settled approval); run every 15 minutes beside :func:`sync_all`
    (workers/tasks.sync_dev_task_prs), with or without a GitHub login.
    """
    async with session_factory() as session:
        rows = (
            (
                await session.execute(
                    select(Approval.id).where(
                        Approval.kind == "driver_pr",
                        Approval.status == "approved",
                        Approval.payload["merged_locally"].astext == "true",
                        Approval.payload["outcome"].astext.is_(None),
                    )
                )
            )
            .scalars()
            .all()
        )
    reports: list[dict[str, Any]] = []
    for approval_id in rows:
        async with session_factory() as session:
            appr = await session.get(Approval, approval_id)
            if appr is None or not merged_locally(appr):
                continue
            try:
                done = await record_outcome(
                    session, appr, "merged", source="local_merge",
                    note=appr.resolution_note, decided_by=approval_decided_by(appr),
                )  # fmt: skip
                await session.commit()
            except Exception as exc:
                await session.rollback()
                logger.warning("local merge outcome failed for %s", approval_id, exc_info=True)
                reports.append({"approval": str(approval_id), "error": str(exc)[:200]})
                continue
            if done:
                reports.append({"approval": str(approval_id), "outcome": "merged", "local": True})
    return reports


def approval_decided_by(appr: Approval) -> str:
    """``owner`` | ``delegate`` for a resolved approval.

    The resolving route stores ``payload.decided_by`` (api/approval_identity
    ``decided_by``); without it the resolver label decides
    (outcome_log.decided_by_for).
    """
    stored = (appr.payload or {}).get("decided_by")
    if stored in outcome_log.DECIDERS:
        return str(stored)
    return outcome_log.decided_by_for(appr.resolved_by)


dev_outcome_recorder = DevOutcomeRecorder()


# ── GitHub sync (worker cron) ────────────────────────────────


async def _gh(*args: str) -> tuple[int, str]:
    try:
        proc = await asyncio.create_subprocess_exec(
            settings.driver_gh_bin,
            *args,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env={**os.environ, "GH_PROMPT_DISABLED": "1"},
        )
    except FileNotFoundError:
        # No gh on this host: the cron job reports "not logged in" and skips.
        return 127, ""
    try:
        out, err = await asyncio.wait_for(proc.communicate(), timeout=60)
    except TimeoutError:
        proc.kill()
        await proc.communicate()
        return -1, "timeout"
    return proc.returncode or 0, (out or err).decode(errors="replace")


def _user_comments(pr: dict, inline: list, viewer: str) -> list[dict]:
    """The authenticated user's non-empty comments, reviews and inline notes."""
    found: list[dict] = []
    for c in pr.get("comments") or []:
        found.append(
            {
                "id": f"c:{c.get('id')}",
                "author": (c.get("author") or {}).get("login"),
                "body": c.get("body"),
                "where": None,
            }
        )
    for r in pr.get("reviews") or []:
        found.append(
            {
                "id": f"r:{r.get('id')}",
                "author": (r.get("author") or {}).get("login"),
                "body": r.get("body"),
                "where": None,
            }
        )
    for c in inline or []:
        where = f"{c.get('path')}:{c.get('line') or c.get('original_line') or '?'}"
        found.append(
            {
                "id": f"i:{c.get('id')}",
                "author": (c.get("user") or {}).get("login"),
                "body": c.get("body"),
                "where": where,
            }
        )
    return [
        f
        for f in found
        if f["author"] and f["author"].lower() == viewer.lower() and (f["body"] or "").strip()
    ]


async def _withdraw_update(
    session: AsyncSession, pr_approval: Approval, url: str, state: str
) -> None:
    """An "Update PR" still waiting for a PR that was merged or closed on GitHub is moot."""
    rows = await session.scalars(
        select(Approval).where(
            Approval.tenant_id == pr_approval.tenant_id,
            Approval.kind == "driver_pr",
            Approval.source_ref == pr_approval.source_ref,
            Approval.status == "pending",
            Approval.payload["continuation"]["pr_url"].astext == url,
        )
    )
    for row in rows.all():
        row.status = "rejected"
        row.resolved_at = datetime.now(UTC)
        row.resolved_by = "github"
        row.resolution_note = f"The pull request was {state.lower()} on GitHub"


async def sync_pr(session: AsyncSession, pr_approval: Approval, viewer: str) -> dict[str, Any]:
    """Reconcile one PR task with GitHub: final state + new review comments."""
    from life_graph.services.capture import CaptureService

    payload = pr_approval.payload or {}
    url = payload.get("pr_url") or ""
    m = _PR_URL_RE.match(url)
    if not m:
        return {"skipped": "no pr url"}
    owner, repo, number = m.groups()

    code, out = await _gh(
        "pr", "view", url, "--json", "state,mergeable,mergeCommit,comments,reviews,title"
    )
    if code != 0:
        return {"error": out[-300:]}
    pr = json.loads(out)
    code, out = await _gh("api", f"repos/{owner}/{repo}/pulls/{number}/comments", "--paginate")
    inline = json.loads(out) if code == 0 and out.strip().startswith("[") else []

    report: dict[str, Any] = {"pr": url, "state": pr.get("state")}

    rounds = await _other_rounds(session, pr_approval)
    if any(r.created_at > pr_approval.created_at for r in rounds):
        return {"skipped": "updated since"}  # the newest approval follows the PR
    seen = {i for a in (pr_approval, *rounds) for i in (a.payload.get("seen_review_ids") or [])}
    new = [c for c in _user_comments(pr, inline, viewer) if c["id"] not in seen]
    capture = CaptureService(session)
    for c in new:
        where = f" on {c['where']}" if c["where"] else ""
        await capture.ingest(
            pr_approval.tenant_id,
            surface=REVIEW_SURFACE,
            content=(
                f"My code review feedback{where} on an agent-written change in "
                f"{_project_label(payload)} (PR {url}, task: "
                f"{(payload.get('instruction') or '').strip().splitlines()[0][:120] if payload.get('instruction') else '?'}):\n"
                f"{c['body'].strip()}"
            ),
            properties={"pr_url": url, "task_id": payload.get("task_id"), "comment_id": c["id"]},
        )
    if new:
        pr_approval.payload = {**payload, "seen_review_ids": sorted(seen | {c["id"] for c in new})}
        payload = pr_approval.payload
    report["new_comments"] = len(new)

    state = pr.get("state")
    if state in ("MERGED", "CLOSED"):
        await _withdraw_update(session, pr_approval, url, state)
    elif pr.get("mergeable") == "MERGEABLE":
        # The clash is gone, whoever solved it: the Merge button comes back.
        await conflict_rows.clear_note(session, pr_approval.tenant_id, pr_approval.source_ref)
    if state in ("MERGED", "CLOSED") and payload.get("outcome") not in FINAL:
        outcome = "merged" if state == "MERGED" else "closed"
        await record_outcome(session, pr_approval, outcome, source="github")
        merge = (
            await session.execute(
                select(Approval).where(
                    Approval.tenant_id == pr_approval.tenant_id,
                    Approval.kind == "driver_merge",
                    Approval.source_ref == pr_approval.source_ref,
                    Approval.status == "pending",
                )
            )
        ).scalar_one_or_none()
        if merge is not None:
            # The decision was made on GitHub; a pending "Merge PR?" is moot.
            merge.status = "approved" if outcome == "merged" else "rejected"
            merge.resolved_at = datetime.now(UTC)
            merge.resolved_by = "github"
            merge.resolution_note = (
                "Merged directly on GitHub"
                if outcome == "merged"
                else "PR closed on GitHub without merging"
            )
            if outcome == "merged":
                merge.payload = {
                    **(merge.payload or {}),
                    "merge_commit": (pr.get("mergeCommit") or {}).get("oid"),
                }
        report["outcome"] = outcome
    return report


async def sync_all(session_factory) -> dict[str, Any]:
    """Sync every opened, not-yet-settled task PR across tenants."""
    code, viewer = await _gh("api", "user", "-q", ".login")
    viewer = viewer.strip()
    if code != 0 or not viewer:
        logger.info("dev PR sync skipped: gh is not logged in")
        return {"skipped": "gh not logged in"}

    async with session_factory() as session:
        rows = (
            (
                await session.execute(
                    select(Approval.id).where(
                        Approval.kind == "driver_pr",
                        Approval.status == "approved",
                        Approval.payload["pr_url"].astext.isnot(None),
                    )
                )
            )
            .scalars()
            .all()
        )

    reports: list[dict[str, Any]] = []
    for approval_id in rows:
        async with session_factory() as session:
            appr = await session.get(Approval, approval_id)
            # Keep syncing merged/closed PRs for late review comments, but
            # stop once a settled PR is a week old.
            settled_at = (appr.payload or {}).get("outcome_at")
            if settled_at and (datetime.now(UTC) - datetime.fromisoformat(settled_at)).days >= 7:
                continue
            try:
                reports.append(await sync_pr(session, appr, viewer))
                await session.commit()
            except Exception as exc:
                await session.rollback()
                logger.warning("dev PR sync failed for approval %s", approval_id, exc_info=True)
                reports.append({"approval": str(approval_id), "error": str(exc)[:200]})

    async with session_factory() as session:
        merge_rows = (
            (
                await session.execute(
                    select(Approval.id).where(
                        Approval.kind == "driver_merge",
                        Approval.status == "approved",
                        Approval.payload["merge_commit"].astext.isnot(None),
                        Approval.payload["post_merge_ci"].astext.is_(None),
                    )
                )
            )
            .scalars()
            .all()
        )
    for approval_id in merge_rows:
        async with session_factory() as session:
            appr = await session.get(Approval, approval_id)
            # Checks normally resolve within minutes; if a merge is still
            # unresolved a day later, something is wrong with the checks
            # themselves (deleted workflow, no CI configured) rather than
            # with the commit -- stop polling it rather than doing so
            # forever every 15 minutes.
            if appr.resolved_at and (datetime.now(UTC) - appr.resolved_at).days >= 1:
                appr.payload = {**(appr.payload or {}), "post_merge_ci": "timeout"}
                await session.commit()
                continue
            try:
                reports.append(await check_post_merge_ci(session, appr))
                await session.commit()
            except Exception as exc:
                await session.rollback()
                logger.warning(
                    "post-merge CI check failed for approval %s", approval_id, exc_info=True
                )
                reports.append({"approval": str(approval_id), "error": str(exc)[:200]})

    async with session_factory() as session:
        revert_rows = (
            (
                await session.execute(
                    select(Approval.id).where(
                        Approval.kind == "driver_merge",
                        Approval.payload["post_merge_ci"].astext == "failure",
                        Approval.payload["revert_pr_url"].astext.isnot(None),
                        Approval.payload["rollforward_dispatched"].astext.is_(None),
                    )
                )
            )
            .scalars()
            .all()
        )
    for approval_id in revert_rows:
        async with session_factory() as session:
            appr = await session.get(Approval, approval_id)
            try:
                reports.append(await check_rollforward(session, appr))
                await session.commit()
            except Exception as exc:
                await session.rollback()
                logger.warning(
                    "rollforward check failed for approval %s", approval_id, exc_info=True
                )
                reports.append({"approval": str(approval_id), "error": str(exc)[:200]})

    try:
        reports.extend(await record_reverts(session_factory))
    except Exception as exc:
        logger.warning("revert tracking failed", exc_info=True)
        reports.append({"reverts": "error", "error": str(exc)[:200]})

    return {"synced": len(reports), "reports": reports}


REVERT_WINDOW_DAYS = 30
_REVERTS_RE = re.compile(r"This reverts commit ([0-9a-f]{7,40})")


async def record_reverts(session_factory) -> list[dict[str, Any]]:
    """An agent's merged change that was later reverted counts against it.

    A merge counts as a success when it lands; if anyone reverts it on any
    branch within :data:`REVERT_WINDOW_DAYS` (``git revert`` writes "This
    reverts commit <sha>"), that is recorded as a failure for the driver and
    for the kind of change (services/dev/change_policy.py) — once per merge. The
    post-merge CI revert is caught the same way once it merges. Reads the
    project's local clone, which every dev task fetches.
    """
    from datetime import timedelta

    from life_graph.autonomy.trust.service import TrustScoreService
    from life_graph.services.dev.change_policy import trust_key
    from life_graph.services.dev.github_pr import _git

    since = datetime.now(UTC) - timedelta(days=REVERT_WINDOW_DAYS)
    reports: list[dict[str, Any]] = []
    async with session_factory() as session:
        rows = (
            (
                await session.execute(
                    select(Approval).where(
                        Approval.kind == "driver_merge",
                        Approval.status == "approved",
                        Approval.payload["merge_commit"].astext.isnot(None),
                        Approval.payload["reverted"].astext.is_(None),
                        Approval.resolved_at >= since,
                    )
                )
            )
            .scalars()
            .all()
        )
        by_repo: dict[str, list[Approval]] = {}
        for appr in rows:
            repo = str((appr.payload or {}).get("repo_path") or "")
            if repo:
                by_repo.setdefault(repo, []).append(appr)
        for repo, merges in by_repo.items():
            code, out, _ = await _git(
                repo,
                "log",
                "--all",
                f"--since={REVERT_WINDOW_DAYS} days ago",
                "--grep=This reverts commit",
                "--format=%B",
            )
            if code != 0:
                continue
            reverted = set(_REVERTS_RE.findall(out))
            for appr in merges:
                payload = appr.payload or {}
                sha = str(payload.get("merge_commit"))
                if not any(sha.startswith(r) or r.startswith(sha) for r in reverted):
                    continue
                driver = payload.get("driver") or "unknown"
                kind = (payload.get("change") or {}).get("kind")
                trust = TrustScoreService(session)
                for agent in [driver, *([trust_key(driver, kind)] if kind else [])]:
                    await trust.record_failure(
                        appr.tenant_id, agent, ACTION_TYPE, payload.get("project_id")
                    )
                appr.payload = {**payload, "reverted": True}
                await outcome_log.mark_reverted(
                    session, appr.tenant_id, payload.get("task_id"), how="git_revert", sha=sha
                )
                reports.append({"reverted": sha[:8], "driver": driver, "kind": kind})
                logger.warning(
                    "Merged agent change %s was reverted; counted against %s", sha[:8], driver
                )
        await session.commit()
    return reports


async def check_post_merge_ci(session: AsyncSession, merge_approval: Approval) -> dict[str, Any]:
    """Once per merged task: does its commit break CI on the base branch?

    ``merge_pull_request`` already refuses to merge a PR with failing or
    pending checks on the PR itself, so this catches the rarer case where
    the *base branch's* result differs afterward — a flaky test, or a
    squash landing differently than what the branch was checked against.

    On failure, opens a revert PR and files a critical notification — never
    merges it. Opening is reversible and needs no opt-in, the same as every
    other PR this pipeline opens; merging is a separate, human decision.
    Idempotent via a ``post_merge_ci`` key stashed on the payload once
    resolved, so a merge is checked (and, if broken, reverted) exactly once.
    """
    from life_graph.kernel.notification_engine import NotificationEngine
    from life_graph.services.dev import github_pr
    from life_graph.storage.database import async_session

    payload = merge_approval.payload or {}
    if payload.get("post_merge_ci") or not payload.get("merge_commit"):
        return {"skipped": "already checked or no merge commit"}

    try:
        status = await github_pr.commit_ci_status(payload)
    except github_pr.PullRequestError as exc:
        return {"skipped": f"could not read CI status: {exc}"}

    if status == "pending":
        return {"status": "pending"}

    if status == "failure":
        # Every failed job known-flaky (npm registry, Postgres restart, ...):
        # re-run those jobs and look again next sync, instead of reverting.
        reruns = await flaky_ci.post_merge_pass(session, merge_approval)
        if reruns:
            return {"status": "rerun", "reruns": [r["check"] for r in reruns]}
        payload = merge_approval.payload or {}

    merge_approval.payload = {**payload, "post_merge_ci": status}
    if status == "success":
        return {"status": "success"}

    try:
        revert = await github_pr.revert_merge_commit(payload)
    except github_pr.PullRequestError as exc:
        logger.error("Post-merge CI broke on a commit and the revert also failed: %s", exc)
        merge_approval.payload = {**merge_approval.payload, "revert_error": str(exc)[:300]}
        return {"status": "failure", "revert_error": str(exc)}

    merge_approval.payload = {**merge_approval.payload, "revert_pr_url": revert["pr_url"]}

    notif = NotificationEngine(session_factory=async_session)
    sha = str(payload["merge_commit"])[:8]
    await notif.create(
        merge_approval.tenant_id,
        title=f"CI broke on {payload.get('base_branch')} after a merge — opened a revert PR",
        body=f"{revert['pr_url']} reverts {sha}. Review and merge it to unbreak the branch.",
        priority="critical",
        channel="webhook",
        source_type="post_merge_ci_failure",
        source_id=str(merge_approval.id),
    )
    return {"status": "failure", "revert_pr": revert["pr_url"]}


async def check_rollforward(session: AsyncSession, merge_approval: Approval) -> dict[str, Any]:
    """Once a revert PR is actually merged, re-dispatch the original
    instruction as a fresh task.

    Deliberately waits for the revert to be *merged*, not just opened —
    opening it is not itself a verdict that the break was real, a human
    merging it is. The retry goes through the exact same trust-gated
    dispatch pipeline as anything else (its own verification, its own
    driver_pr/driver_merge approvals), never skipping review because the
    first attempt already got one; it only carries forward a note that the
    previous attempt broke CI, so the agent knows to look harder rather
    than reproduce the same fix. Idempotent via ``rollforward_dispatched``
    on the payload, so a merge is only ever retried once automatically.
    """
    from life_graph.kernel.project_registry import ProjectRegistry
    from life_graph.models.db import AgentTask
    from life_graph.services.dev import github_pr
    from life_graph.services.dev.tasks import create_dev_task
    from life_graph.storage.database import async_session

    payload = merge_approval.payload or {}
    if (
        payload.get("post_merge_ci") != "failure"
        or not payload.get("revert_pr_url")
        or payload.get("rollforward_dispatched")
    ):
        return {"skipped": "not applicable"}

    try:
        state = await github_pr.pr_state({**payload, "pr_url": payload["revert_pr_url"]})
    except github_pr.PullRequestError as exc:
        return {"skipped": f"could not read revert PR state: {exc}"}
    if state != "MERGED":
        return {"revert_state": state}
    await outcome_log.mark_reverted(
        session,
        merge_approval.tenant_id,
        payload.get("task_id"),
        how="revert_pr",
        sha=str(payload.get("merge_commit") or ""),
    )

    instruction = payload.get("instruction")
    project_id = payload.get("project_id")
    task_id = payload.get("task_id")
    if not (instruction and project_id and task_id):
        merge_approval.payload = {**payload, "rollforward_dispatched": "skipped_missing_context"}
        return {"skipped": "no instruction/project/task recorded to retry from"}

    original_task = await session.get(AgentTask, uuid.UUID(str(task_id)))
    persona_name = original_task.assigned_agent if original_task else None
    if not persona_name:
        merge_approval.payload = {**payload, "rollforward_dispatched": "skipped_no_persona"}
        return {"skipped": "original task's persona is unknown, refusing to guess one"}

    registry = ProjectRegistry(session_factory=async_session)
    project = await registry.get_by_id(merge_approval.tenant_id, project_id)
    if not project or not project.get("is_active"):
        merge_approval.payload = {**payload, "rollforward_dispatched": "skipped_project_inactive"}
        return {"skipped": "project no longer registered/active"}

    retry_instruction = (
        f"{instruction}\n\n"
        "Note: an earlier attempt at this broke CI on the base branch after "
        "merging, and was reverted after review. Investigate why before "
        "retrying the same approach — check the revert PR for what changed."
    )
    result = await create_dev_task(
        async_session,
        merge_approval.tenant_id,
        instruction=retry_instruction,
        project=project,
        persona_name=persona_name,
        properties={"rollforward_of": str(merge_approval.id)},
    )
    merge_approval.payload = {**payload, "rollforward_dispatched": result.get("id")}
    logger.warning(
        "Rolling forward %s after its revert merged: new task %s", task_id, result.get("id")
    )
    return {"rollforward_task_id": result.get("id")}


# ── Track record (read side) ─────────────────────────────────

#: A driver's record on a project counts once it has this many outcomes.
MIN_OUTCOMES = 3


async def track_record(
    session: AsyncSession, tenant_id: str, driver: str, project_id: str | None
) -> dict[str, Any]:
    """Merged vs rejected/closed outcomes for a driver's work on one project.

    Read from the same TrustScore row :func:`record_outcome` writes. Counts,
    not the Bayesian score: the score moves deliberately slowly (one merge is
    0.17), which suits decay and dashboards but not "has this driver earned
    it on this project yet".
    """
    from life_graph.autonomy.models import TrustScore

    row = (
        await session.execute(
            select(TrustScore).where(
                TrustScore.tenant_id == tenant_id,
                TrustScore.agent_id == driver,
                TrustScore.action_type == ACTION_TYPE,
                TrustScore.project_id == (str(project_id) if project_id else None),
            )
        )
    ).scalar_one_or_none()
    merged = row.total_successes if row else 0
    failed = row.total_failures if row else 0
    total = merged + failed
    return {
        "merged": merged,
        "failed": failed,
        "total": total,
        "merge_rate": merged / total if total else None,
        "established": total >= MIN_OUTCOMES,
    }

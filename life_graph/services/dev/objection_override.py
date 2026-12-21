"""Let the owner overrule a reviewer's objection to a dev task's change.

A task whose checks passed but whose second opinion objected (``objected``),
or asked for a person without naming a defect (``needs_person``, PR-Agent's
"needs review"), stops at ``needs_review``: no branch is landed, the worktree
is removed and only the final diff is kept (services/dev/kept_diff.py). There
was no way to say "the reviewer is wrong, land it": race-app task 272a3af1
(2026-12-02) had to be applied by hand, then dismissed.

The dispatcher now files a ``driver_objection`` approval for such a task
(:func:`file_approval`), carrying the objection. Deciding it
(services/approvals.py):

* **approve** -- owner only (:data:`OWNER_ONLY`; a delegate gets 403, so a
  model's objection can only be overruled by the person). The kept diff is
  re-applied on the commit it was made against, committed to the task branch
  ``lg/task-<id8>`` (:func:`prepare_landing`), and handed to the normal
  ``driver_pr`` path: a PR, or a local merge in ``pr_mode: local``. The
  overruled objection and the owner's reason are kept on the approval, the
  task, its timeline, the outcome log and the PR description.
* **reject** -- the task is dismissed (services/dev/tasks.dismiss_in_session).

Tenant-scoped like every dev-task approval.
"""

from __future__ import annotations

import logging
import shutil
import tempfile
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.drivers.workdir import preserve_verified_work
from life_graph.models.db import AgentTask, Approval
from life_graph.services.approval_delegation import changed_lines
from life_graph.services.dev import kept_diff, outcome_log, task_events
from life_graph.services.dev.github_pr import _SHA_RE, _git, describe_landing, landed_diff
from life_graph.services.dev.local_merge import pr_mode
from life_graph.tools._guards import ToolDeniedError, resolve_in_roots

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

KIND = "driver_objection"
#: Second-opinion verdicts (drivers/ladder_steps.REVIEW_VERDICTS) that file one.
OBJECTION_VERDICTS = ("objected", "needs_person")
OWNER_ONLY = (
    "Overruling a reviewer's objection needs the owner's own decision; "
    "a delegate cannot approve it."
)
DEFAULT_REASON = "the owner approved the change over the reviewer's objection"
#: Read the whole kept diff (it is capped when stored).
_MAX_CHARS = kept_diff.MAX_BYTES + 1


class ObjectionLandingError(Exception):
    """The kept change could not be turned into a branch; nothing was landed."""


def title_for(instruction: str) -> str:
    line = instruction.strip().splitlines()[0] if instruction.strip() else "dev task"
    return f"Reviewer objected: {line[:100]}"


async def delegation_facts(session: AsyncSession, tenant_id: str, appr: Any) -> dict[str, Any]:
    """What an owner's delegation rule is checked against (services/approval_delegation.py).

    All read here, server-side: the reviewer's verdict, the project and its
    ``pr_mode``, and the task's kept diff (its files, changed lines, whether
    it was cut).
    """
    payload = appr.payload or {}
    task_id = str(payload.get("task_id") or appr.source_ref or "")
    diff = await kept_diff.kept(session, tenant_id, task_id, max_chars=_MAX_CHARS)
    text = (diff or {}).get("diff") or ""
    return {
        "task_id": task_id,
        "project_id": str(payload.get("project_id") or ""),
        "verdict": str(payload.get("verdict") or ""),
        "pr_mode": await pr_mode(session, payload.get("project_id"), tenant_id),
        "has_diff": bool(text.strip()),
        "truncated": bool((diff or {}).get("truncated")),
        "files": kept_diff.changed_files(text),
        "changed_lines": changed_lines(text),
        "diff_hash": (diff or {}).get("diff_hash"),
    }


def detail_for(reviewer: str, verdict: str, objection: str, *, local: bool) -> str:
    """What the owner reads on the card before deciding."""
    asks = "asks a person to review" if verdict == "needs_person" else "objected"
    land = "merge it locally" if local else "push it and open a pull request"
    return (
        f"The checks passed, but the {reviewer} {asks}:\n\n{objection}\n\n"
        f"Approve (owner only) to overrule the objection and {land}. "
        "Reject to dismiss the task."
    )


def build_payload(
    *,
    task_id: str,
    driver: str,
    instruction: str,
    summary: str | None,
    repo_path: str,
    project_id: str | None,
    base_branch: str | None,
    checks: list[str] | None,
    reviewer: str,
    verdict: str,
    objection: str,
) -> dict[str, Any]:
    return {
        "task_id": task_id,
        "driver": driver,
        "instruction": instruction[:4000],
        "summary": (summary or "")[:4000],
        "repo_path": repo_path,
        "project_id": project_id,
        "base_branch": base_branch,
        "checks": list(checks or []),
        "reviewer": reviewer,
        "verdict": verdict,
        "objection": objection[:4000],
    }


async def file_approval(session: AsyncSession, tenant_id: str, payload: dict[str, Any]) -> Any:
    """Add the pending ``driver_objection`` approval for ``payload['task_id']`` (in *session*)."""

    local = await pr_mode(session, payload.get("project_id"), tenant_id) == "local"
    appr = Approval(
        tenant_id=tenant_id,
        kind=KIND,
        title=title_for(payload.get("instruction") or ""),
        detail=detail_for(
            payload.get("reviewer") or "reviewer",
            payload.get("verdict") or "objected",
            payload.get("objection") or "unspecified concern",
            local=local,
        ),
        source="driver",
        source_ref=str(payload["task_id"]),
        payload=payload,
    )
    async with session.begin_nested():
        session.add(appr)
    return appr


def _branch_for(task_id: str) -> str:
    # The same name drivers/workdir.preserve_verified_work gives a landed task.
    return f"lg/task-{str(task_id)[:8]}"


async def _branch_matches(repo: Path, branch: str, base_commit: str, diff_text: str) -> bool:
    """Whether *branch* already holds exactly the kept change on *base_commit* (a retry)."""

    code, parent, _ = await _git(repo, "rev-parse", f"refs/heads/{branch}^")
    if code != 0 or parent != base_commit:
        return False
    code, head, _ = await _git(repo, "rev-parse", f"refs/heads/{branch}")
    if code != 0:
        return False
    return (await landed_diff(repo, base_commit, head)).strip() == diff_text.strip()


async def _commit_kept_diff(
    repo: Path, task_id: str, base_commit: str, diff_text: str, summary: str
) -> str:
    """Apply *diff_text* on *base_commit* in a throwaway worktree; commit it to the task branch."""

    tmp = Path(tempfile.mkdtemp(prefix="lg-objection-"))
    worktree = tmp / "wt"
    try:
        code, _, err = await _git(repo, "worktree", "add", "--detach", str(worktree), base_commit)
        if code != 0:
            raise ObjectionLandingError(f"could not check out {base_commit[:8]}: {err[-300:]}")
        patch = tmp / "change.diff"
        patch.write_text(diff_text if diff_text.endswith("\n") else diff_text + "\n")
        code, _, err = await _git(worktree, "apply", "--index", "--whitespace=nowarn", str(patch))
        if code != 0:
            raise ObjectionLandingError(
                f"the kept change no longer applies on {base_commit[:8]}: {err[-300:]}"
            )
        branch = await preserve_verified_work(worktree, repo, task_id, summary=summary)
        if not branch:
            raise ObjectionLandingError("could not commit the kept change to a branch")
        return branch
    finally:
        await _git(repo, "worktree", "remove", "--force", str(worktree))
        shutil.rmtree(tmp, ignore_errors=True)


async def _check_task_waits(session: AsyncSession, tenant_id: str, task_id: str) -> None:
    """Refuse unless the task still stands where the objection stopped it.

    A task that was re-run, continued, dismissed or already given a PR
    approval since then has moved on: its kept diff may no longer be the
    change this objection was about.
    """

    try:
        pk = uuid.UUID(task_id)
    except ValueError:
        raise ObjectionLandingError("the approval names no task") from None
    task = (
        await session.execute(
            select(AgentTask).where(AgentTask.id == pk, AgentTask.tenant_id == tenant_id)
        )
    ).scalar_one_or_none()
    if task is None:
        raise ObjectionLandingError("the task no longer exists")
    if task.status != "failed" or (task.properties or {}).get("dismissed"):
        raise ObjectionLandingError(
            f"the task moved on since the objection (it is {task.status}); nothing landed"
        )
    landed = (
        await session.execute(
            select(Approval.id)
            .where(
                Approval.tenant_id == tenant_id,
                Approval.source_ref == task_id,
                Approval.kind.in_(("driver_pr", "driver_merge")),
            )
            .limit(1)
        )
    ).first()
    if landed is not None:
        raise ObjectionLandingError("the task already has a PR / merge approval; decide that")


def _pr_description(payload: dict[str, Any], reason: str) -> str:
    reviewer = payload.get("reviewer") or "reviewer"
    quoted = "\n".join(f"> {line}" for line in str(payload.get("objection") or "").splitlines())
    return (
        f"{(payload.get('summary') or '').strip()[:2500]}\n\n"
        f"## Reviewer objection, overruled by the owner\n\n"
        f"The {reviewer} objected:\n\n{quoted}\n\n"
        f"Owner's reason: {reason}"
    ).strip()


async def prepare_landing(
    session: AsyncSession, appr: Any, *, reason: str, decided_by: str
) -> dict[str, Any]:
    """The ``driver_pr`` payload landing *appr*'s task: its kept diff, on a branch.

    Re-applies the kept diff on the commit it was made against and commits it
    to ``lg/task-<id8>`` (reused when it already holds exactly that change, so
    a retried approval pushes / merges the same commit).

    Raises:
        ObjectionLandingError: no kept diff, a cut one, no repository, or the
            diff does not apply. Nothing was landed.
    """

    payload = appr.payload or {}
    task_id = str(payload.get("task_id") or "")
    await _check_task_waits(session, appr.tenant_id, task_id)
    kept = await kept_diff.kept(session, appr.tenant_id, task_id, max_chars=_MAX_CHARS)
    if not kept or not (kept.get("diff") or "").strip():
        raise ObjectionLandingError("the task kept no diff to land")
    if kept.get("truncated"):
        raise ObjectionLandingError("the kept diff was cut (too large); land it by hand")
    base_commit = str(kept.get("base_commit") or "")
    if not _SHA_RE.match(base_commit):
        raise ObjectionLandingError("the kept diff does not name the commit it applies to")
    try:
        repo = resolve_in_roots(payload.get("repo_path") or "", tool_name="objection override")
    except ToolDeniedError as exc:
        raise ObjectionLandingError(str(exc)) from exc

    diff_text = kept["diff"]
    branch = _branch_for(task_id)
    if not await _branch_matches(repo, branch, base_commit, diff_text):
        summary = payload.get("instruction") or f"Life Graph task {task_id}"
        branch = await _commit_kept_diff(repo, task_id, base_commit, diff_text, summary)
    landing = await describe_landing(repo, branch, base_branch=payload.get("base_branch"))
    if landing.get("base_commit") != base_commit:
        raise ObjectionLandingError(f"branch {branch} is not one commit on {base_commit[:8]}")
    return {
        "task_id": task_id,
        "driver": payload.get("driver"),
        "instruction": payload.get("instruction"),
        "summary": payload.get("summary"),
        "branch": branch,
        "repo_path": str(repo),
        "project_id": payload.get("project_id"),
        "checks": list(payload.get("checks") or []),
        "unverifiable_checks": [],
        "auto_merge": False,
        "verified": True,
        "pr_description": _pr_description(payload, reason),
        "overruled_objection": overruled_record(payload, reason, decided_by, appr.id),
        **landing,
    }


def overruled_record(
    payload: dict[str, Any], reason: str, decided_by: str, approval_id: Any
) -> dict[str, Any]:
    return {
        "reviewer": payload.get("reviewer"),
        "verdict": payload.get("verdict"),
        "objection": (payload.get("objection") or "")[:1000],
        "reason": reason,
        "decided_by": decided_by,
        "approval_id": str(approval_id) if approval_id else None,
        "at": datetime.now(UTC).isoformat(),
    }


async def record_on_task(
    session: AsyncSession, tenant_id: str, task_id: str, record: dict[str, Any]
) -> None:
    """Keep the overruling on the task (``properties.objection_overruled``) and its timeline."""

    task = (
        await session.execute(
            select(AgentTask).where(
                AgentTask.id == uuid.UUID(task_id), AgentTask.tenant_id == tenant_id
            )
        )
    ).scalar_one_or_none()
    if task is not None:
        task.properties = {**(task.properties or {}), "objection_overruled": record}
    await outcome_log.record_decision(
        session, tenant_id, task_id, "objection_overruled",
        decided_by=record.get("decided_by"), note=record.get("reason"),
    )  # fmt: skip
    task_events.emit(
        tenant_id, task_id, "objection_overruled",
        f"owner overruled the {record.get('reviewer') or 'reviewer'}: {record.get('reason')}",
        data=record, source="approvals",
    )  # fmt: skip

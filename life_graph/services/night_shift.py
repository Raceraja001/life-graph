"""Job 2 — the night shift report (docs/specs/night-shift-report.md).

What the coding engines did since the last report: merged (with the PR),
waiting for the owner and **why**, failed and **why**, checked with no changes
needed (and the agent's own one-line why), and how much is still queued. Plain code over dev tasks and approvals — the same stages the
dashboard shows, the reasons the quality gate actually gave
(``change_policy.auto_gate``) and the failure cause the insights page uses
(``agent_insights.cause_of``). No model call.
"""

from __future__ import annotations

import re
import uuid
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

WAITING = ("awaiting_pr", "awaiting_merge", "needs_review", "landed")
#: A run that finished normally and changed nothing because nothing needed
#: changing (services/dev/tasks.NO_CHANGES): listed as "no changes needed", never
#: as failed.
NO_CHANGES = "no_changes"
#: A failed task the owner dismissed (services/dev/tasks.DISMISSED): not listed.
DISMISSED = "dismissed"
#: Task origins that are not the night shift's work and never wait for the owner:
#: a skills-benchmark run (services/skills/bench.py) is graded, never landed;
#: its result lives in the skills catalog (2026-12-04: three showed as
#: "checks failed twice -- needs your review").
HIDDEN_ORIGINS = frozenset({"skill_bench"})
_MAX_LINES = 8
_SUMMARY_MAX = 160
_TEST_TITLE = re.compile(r"for `([\w.]+)` in ([\w/.]+)")


def short_title(title: str | None) -> str:
    """A readable line for a task: 'tests for merchant_from (services/finance/money.py)'
    rather than the whole nightly instruction."""
    text = (title or "").strip()
    m = _TEST_TITLE.search(text)
    if text.lower().startswith("write unit tests") and m:
        return f"tests for {m.group(1)} ({m.group(2).removeprefix('life_graph/')})"
    return text if len(text) <= 80 else text[:77] + "…"


def summary_of(output: str | None) -> str:
    """The agent's final message, one line, short: why nothing needed changing."""
    text = " ".join(str(output or "").split())
    return text if len(text) <= _SUMMARY_MAX else text[: _SUMMARY_MAX - 1] + "…"


def hidden(task: dict) -> bool:
    """Whether *task* is left out of the night shift, its counts and "needs you"."""
    return str(task.get("origin") or "") in HIDDEN_ORIGINS


def _settled_at(task: dict) -> datetime | None:
    stamps = [task.get("completed_at")] + [a.get("resolved_at") for a in task.get("approvals", [])]
    parsed = [datetime.fromisoformat(s) for s in stamps if s]
    return max(parsed) if parsed else None


async def _waiting_reason(session: AsyncSession, tenant_id: str, task: dict) -> str:
    """Why this task is waiting for the owner, in the gate's own words."""
    from life_graph.models.db import Approval
    from life_graph.services.dev.change_policy import auto_gate

    if task["stage"] == "needs_review":
        return "its checks failed twice — needs your review"
    pending = [a for a in task.get("approvals", []) if a["status"] == "pending"]
    if not pending:
        return "landed without a PR approval"
    appr = await session.get(Approval, uuid.UUID(pending[-1]["id"]))
    payload = (appr.payload or {}) if appr else {}
    if payload.get("verified") is False:
        return "unverified: some checks could not run"
    if not payload.get("auto_merge") and pending[-1]["kind"] == "driver_merge":
        return "auto-merge is off for this project"
    allowed, why, _ = await auto_gate(session, tenant_id, payload)
    if allowed:
        return "waiting for CI or a mergeable PR"
    return why


async def report(
    session: AsyncSession, tenant_id: str, since: datetime | None = None
) -> dict[str, Any]:
    """The night shift since *since* (default: the last 24 hours)."""
    from life_graph.models.db import AgentTask
    from life_graph.services.agent_insights import cause_of
    from life_graph.services.dev.tasks import list_dev_tasks

    since = since or datetime.now(UTC) - timedelta(hours=24)
    tasks = await list_dev_tasks(session, tenant_id, limit=300)
    merged, waiting, failed, no_changes = [], [], [], []
    queued = 0
    for t in tasks:
        if hidden(t):
            continue
        settled = _settled_at(t)
        item = {
            "id": t["id"],
            "title": short_title(t.get("title")),
            "stage": t["stage"],
            "pr_url": t.get("pr_url"),
        }
        if t["status"] == "queued":
            queued += 1
        elif t["stage"] == "merged" and settled and settled >= since:
            merged.append(item)
        elif t["stage"] == NO_CHANGES and t["status"] == "completed":
            if settled and settled >= since:
                no_changes.append({**item, "reason": summary_of(t.get("output"))})
        elif t["status"] == "parked" and (t.get("question") or {}).get("text"):
            # Parked by the triage gate with one question for the owner.
            waiting.append({**item, "reason": f"asks you: {t['question']['text']}"})
        elif t["stage"] in WAITING:
            item["failed_checks"] = t["stage"] == "needs_review"
            waiting.append({**item, "reason": await _waiting_reason(session, tenant_id, t)})
        elif t["stage"] == DISMISSED:
            continue  # acknowledged by the owner: neither waiting nor news
        elif t["status"] == "failed" and settled and settled >= since:
            row = await session.get(AgentTask, uuid.UUID(t["id"]))
            cause = await cause_of(session, tenant_id, row) if row else {}
            reason = cause.get("label") or t.get("error") or "failed"
            if (row.properties or {}).get("escalated_to") if row else False:
                reason += "; handed to OpenCode"
            failed.append({**item, "reason": reason})
    return {
        "since": since.isoformat(),
        "merged": merged,
        "waiting": waiting,
        "failed": failed,
        "no_changes": no_changes,
        "queued": queued,
    }


def failed_checks(rep: dict[str, Any]) -> int:
    """How many of the waiting tasks wait because their checks failed."""
    return sum(1 for t in rep["waiting"] if t.get("failed_checks"))


def waiting_note(rep: dict[str, Any]) -> str:
    """ " (4 failed their checks)", so "0 failed" next to it is not read as all well."""
    n = failed_checks(rep)
    return f" ({n} failed {'its' if n == 1 else 'their'} checks)" if n else ""


def lines(rep: dict[str, Any]) -> list[str]:
    """The brief section's lines; [] when nothing settled and nothing waits."""
    merged, waiting, failed, queued = rep["merged"], rep["waiting"], rep["failed"], rep["queued"]
    unchanged = rep.get("no_changes") or []
    if not (merged or waiting or failed or queued or unchanged):
        return []
    head = (
        f"{len(merged)} merged, {len(waiting)} waiting for you{waiting_note(rep)}, "
        f"{len(failed)} failed, "
        f"{queued} queued"
    )
    if unchanged:
        head += f", {len(unchanged)} checked with no changes needed"
    out = [head]
    for t in merged[:_MAX_LINES]:
        out.append(f"merged: {t['title']}" + (f" — {t['pr_url']}" if t["pr_url"] else ""))
    for t in waiting[:_MAX_LINES]:
        out.append(
            f"waiting: {t['title']} — {t['reason']}" + (f" ({t['pr_url']})" if t["pr_url"] else "")
        )
    for t in failed[:_MAX_LINES]:
        out.append(f"failed: {t['title']} — {t['reason']}")
    for t in unchanged[:_MAX_LINES]:
        out.append(
            f"no changes needed: {t['title']}" + (f" — {t['reason']}" if t.get("reason") else "")
        )
    hidden = sum(max(len(x) - _MAX_LINES, 0) for x in (merged, waiting, failed, unchanged))
    if hidden:
        out.append(f"(and {hidden} more on the Dev tasks page)")
    return out

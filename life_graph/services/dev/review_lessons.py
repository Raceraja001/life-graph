"""Review lessons into a project's AGENTS.md: a normal task and PR, landed by the owner alone.

When reviewers keep objecting to the same thing on one project, or the owner
keeps rejecting changes for the same reason, the lesson belongs where every
coding agent reads it natively: the project's ``AGENTS.md`` (``CLAUDE.md``
when that is the file the project keeps). Once a day :func:`sweep` looks back
:data:`WINDOW_DAYS` days per project:

1. **signals** -- each review objection (the panel's or a stage's ``concern``,
   and each member's veto reason) and each of the **owner's** own rejection
   notes (``decided_by == "owner"``; a delegate's rejection is not a lesson);
2. **patterns** -- signals grouped by their significant words (Jaccard
   similarity, no model call); a pattern *repeats* when it comes from at
   least :data:`MIN_TASKS` different tasks;
3. **a draft** -- for the strongest repeating pattern not drafted before (its
   signature is kept on the task), one ordinary dev task asks an agent to add
   a short rule to that file, quoting the evidence. At most one per project
   per sweep.

That task is a normal task: it is verified and reviewed and opens a PR like
any other. It **never lands without the owner**: ``AGENTS.md`` and
``CLAUDE.md`` are protected paths (change_policy.DEFAULT_PROTECTED: never
auto-merged), and :func:`owner_only_task` makes ApprovalService refuse a
delegate's approval of any of its approvals (plan, PR, merge). An agent may
propose the rules agents follow; only the owner may change them.

Idea from OpenHands' ``learn-from-code-review`` and ``github-agents-md-maintainer``
skills (MIT); no text or code was ported.
"""

from __future__ import annotations

import hashlib
import logging
import re
import uuid
from collections import Counter
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.models.db import AgentTask, Approval
from life_graph.models.dev_outcomes import DevOutcomeLog
from life_graph.services.dev.automation.breaker import normalise_reason

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

logger = logging.getLogger(__name__)

ORIGIN = "review_lessons"
WINDOW_DAYS = 30
#: A pattern repeats when this many different tasks show it.
MIN_TASKS = 3
#: Signals in one pattern share at least this share of their words.
SIMILARITY = 0.34
#: A pattern drafted before is not drafted again within this many days.
REDRAFT_DAYS = 60
MAX_EXAMPLES = 5
OWNER_REJECTIONS = ("pr_rejected", "closed", "dismissed")
DEFAULT_PERSONA = "code-fixer"
OWNER_ONLY = (
    "This task changes the rules coding agents follow (review lessons into AGENTS.md): "
    "only the owner may approve it, not a delegate."
)

_WORD = re.compile(r"[a-z][a-z_]{3,}")
_STOP = frozenset(
    [
        "this",
        "that",
        "with",
        "from",
        "have",
        "been",
        "were",
        "will",
        "would",
        "should",
        "could",
        "there",
        "their",
        "them",
        "they",
        "what",
        "when",
        "which",
        "while",
        "where",
        "your",
        "yours",
        "into",
        "onto",
        "than",
        "then",
        "also",
        "only",
        "just",
        "very",
        "more",
        "most",
        "such",
        "some",
        "each",
        "other",
        "same",
        "does",
        "done",
        "doing",
        "about",
        "after",
        "before",
        "because",
        "change",
        "changes",
        "changed",
        "code",
        "file",
        "files",
        "line",
        "lines",
        "test",
        "tests",
        "task",
        "the",
        "and",
        "for",
        "not",
        "but",
        "are",
        "make",
        "makes",
        "made",
        "used",
        "uses",
        "using",
        "need",
        "needs",
        "needed",
        "must",
        "still",
        "here",
    ]
)


class OwnerOnlyApprovalError(PermissionError):
    """A delegate tried to approve something only the owner may approve."""


@dataclass
class Signal:
    task_id: str
    source: str  # review | owner
    text: str
    words: frozenset[str]


@dataclass
class Pattern:
    words: Counter = field(default_factory=Counter)
    signals: list[Signal] = field(default_factory=list)

    @property
    def tasks(self) -> set[str]:
        return {s.task_id for s in self.signals}

    @property
    def signature(self) -> str:
        top = sorted(w for w, _ in self.words.most_common(5))
        return hashlib.sha256(" ".join(top).encode()).hexdigest()[:16]

    @property
    def topic(self) -> str:
        return ", ".join(w for w, _ in self.words.most_common(4))


def significant_words(text: str) -> frozenset[str]:
    """The words of *text* that can say what went wrong (ids, numbers, stop words gone)."""
    return frozenset(w for w in _WORD.findall(normalise_reason(text).lower()) if w not in _STOP)


def _similar(a: frozenset[str], b: frozenset[str]) -> bool:
    if not a or not b:
        return False
    return len(a & b) / len(a | b) >= SIMILARITY


def group(signals: list[Signal]) -> list[Pattern]:
    """Greedy grouping by word overlap with each pattern's first signal; biggest first."""
    patterns: list[Pattern] = []
    for sig in signals:
        if not sig.words:
            continue
        home = next((p for p in patterns if _similar(p.signals[0].words, sig.words)), None)
        if home is None:
            home = Pattern()
            patterns.append(home)
        home.signals.append(sig)
        home.words.update(sig.words)
    return sorted(patterns, key=lambda p: (-len(p.tasks), -len(p.signals)))


def repeating(patterns: list[Pattern], min_tasks: int = MIN_TASKS) -> list[Pattern]:
    return [p for p in patterns if len(p.tasks) >= min_tasks]


def _review_texts(reviews: Any) -> list[str]:
    out: list[str] = []
    for r in reviews if isinstance(reviews, list) else []:
        if not isinstance(r, dict) or r.get("verdict") != "objected":
            continue
        if r.get("concern"):
            out.append(str(r["concern"]))
        for m in r.get("members") or []:
            if isinstance(m, dict) and m.get("veto") and m.get("reason"):
                out.append(str(m["reason"]))
    return out


async def collect_signals(
    session: AsyncSession, tenant_id: str, since: datetime
) -> dict[str, list[Signal]]:
    """Review objections and the owner's rejection notes since *since*, by project id."""
    rows = (
        await session.execute(
            select(
                DevOutcomeLog.task_id,
                DevOutcomeLog.project_id,
                DevOutcomeLog.reviews,
                DevOutcomeLog.owner_decision,
                DevOutcomeLog.decided_by,
            ).where(
                DevOutcomeLog.tenant_id == tenant_id,
                DevOutcomeLog.created_at >= since,
                DevOutcomeLog.project_id.isnot(None),
            )
        )
    ).all()
    by_project: dict[str, list[Signal]] = {}
    seen: set[tuple[str, str]] = set()
    rejected: dict[str, str] = {}
    for task_id, project_id, reviews, decision, decided_by in rows:
        pid, tid = str(project_id), str(task_id)
        for text in _review_texts(reviews):
            if (tid, text) in seen:
                continue
            seen.add((tid, text))
            by_project.setdefault(pid, []).append(
                Signal(tid, "review", text[:300], significant_words(text))
            )
        if decision in OWNER_REJECTIONS and decided_by == "owner":
            rejected[tid] = pid
    if rejected:
        notes = (
            await session.execute(
                select(Approval.payload["task_id"].astext, Approval.resolution_note).where(
                    Approval.tenant_id == tenant_id,
                    Approval.status == "rejected",
                    Approval.resolution_note.isnot(None),
                    Approval.payload["task_id"].astext.in_(list(rejected)),
                )
            )
        ).all()
        for tid, note in notes:
            text = str(note or "").strip()
            if not text or (tid, text) in seen:
                continue
            seen.add((tid, text))
            by_project.setdefault(rejected[tid], []).append(
                Signal(tid, "owner", text[:300], significant_words(text))
            )
    return by_project


def knowledge_file(project_path: str | None) -> str:
    """``AGENTS.md``, or ``CLAUDE.md`` when that is the only one the project keeps."""
    root = Path(project_path or "")
    if (root / "AGENTS.md").is_file() or not (root / "CLAUDE.md").is_file():
        return "AGENTS.md"
    return "CLAUDE.md"


def instruction(pattern: Pattern, target: str) -> str:
    """The draft task's instruction: one short rule, with the evidence quoted."""
    quotes = "\n".join(
        f"- ({'owner rejected' if s.source == 'owner' else 'reviewer objected'}, task "
        f"{s.task_id[:8]}) {s.text}"
        for s in pattern.signals[:MAX_EXAMPLES]
    )
    return (
        f"Review lesson for {target}: reviewers and the owner keep raising the same problem "
        f"on this project ({len(pattern.tasks)} tasks in the last {WINDOW_DAYS} days; about: "
        f"{pattern.topic}).\n\nEvidence:\n{quotes}\n\n"
        f"Add one short, concrete rule to {target} (create it if it does not exist) under a "
        f'"## Review lessons" heading, so a coding agent avoids this problem next time. '
        "Say what to do, not what went wrong; one to three lines; no names, ids or dates. "
        f"Change only {target}. If {target} already says this, change nothing."
    )


async def _drafted(session: AsyncSession, tenant_id: str, signature: str, since: datetime) -> bool:
    found = await session.execute(
        select(AgentTask.id)
        .where(
            AgentTask.tenant_id == tenant_id,
            AgentTask.created_at >= since,
            AgentTask.properties["review_lessons"]["signature"].astext == signature,
        )
        .limit(1)
    )
    return found.first() is not None


async def owner_only_task(session: AsyncSession, tenant_id: str, approval: Approval) -> bool:
    """Whether *approval* belongs to a review-lessons task (only the owner may approve it)."""
    raw = (approval.payload or {}).get("task_id")
    try:
        task_uuid = uuid.UUID(str(raw))
    except (TypeError, ValueError):
        return False
    props = (
        await session.execute(
            select(AgentTask.properties).where(
                AgentTask.id == task_uuid, AgentTask.tenant_id == tenant_id
            )
        )
    ).scalar_one_or_none() or {}
    return props.get("origin") == ORIGIN


async def sweep(
    session_factory: async_sessionmaker[AsyncSession],
    tenant_id: str,
    *,
    now: datetime | None = None,
    create_task: Any = None,
    projects: Any = None,
) -> list[dict[str, Any]]:
    """Draft at most one review-lesson task per project; returns what was drafted.

    *create_task* (``services.dev.tasks.create_dev_task``) and *projects* (an
    async ``tenant_id, project_id -> project dict``) are injectable for tests.
    """
    from life_graph.services.dev import tasks as dev_tasks

    now = now or datetime.now(UTC)
    create_task = create_task or dev_tasks.create_dev_task
    if projects is None:
        from life_graph.runtime import get_project_registry

        projects = get_project_registry().get_by_id
    async with session_factory() as session:
        signals = await collect_signals(session, tenant_id, now - timedelta(days=WINDOW_DAYS))
    drafted: list[dict[str, Any]] = []
    for project_id, sigs in signals.items():
        for pattern in repeating(group(sigs)):
            async with session_factory() as session:
                if await _drafted(
                    session, tenant_id, pattern.signature, now - timedelta(days=REDRAFT_DAYS)
                ):
                    continue
            project = await projects(tenant_id, project_id)
            if not project or not project.get("is_active", True):
                break
            target = knowledge_file(project.get("path"))
            task = await create_task(
                session_factory,
                tenant_id,
                instruction=instruction(pattern, target),
                project=project,
                persona_name=DEFAULT_PERSONA,
                start=False,
                properties={
                    "origin": ORIGIN,
                    "review_lessons": {
                        "signature": pattern.signature,
                        "file": target,
                        "tasks": sorted(pattern.tasks)[:20],
                        "topic": pattern.topic,
                    },
                },
            )
            drafted.append(
                {
                    "project_id": project_id,
                    "task_id": task.get("id"),
                    "file": target,
                    "topic": pattern.topic,
                    "tasks": len(pattern.tasks),
                }
            )
            logger.info(
                "Review lessons: drafted %s for project %s (%s)", target, project_id, pattern.topic
            )
            break  # one per project per sweep
    return drafted

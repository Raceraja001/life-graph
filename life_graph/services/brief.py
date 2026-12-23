"""Daily Brief composer — one delivery channel for everything.

Compresses everything the system wants from or for the user into a single
daily notification: held notifications, today's interview questions,
yesterday's capture summary, and the watcher digest. Silence is
acceptable; noise is not — if there is no content, no brief is sent.

The composed brief is stored as a kernel ``Notification`` with
``metadata.kind = "daily_brief"`` and announced via ``BRIEF_COMPOSED``
(pushed over WebSocket through the Redis bridge; future surfaces like
WhatsApp/PWA subscribe to the same event).
"""

from __future__ import annotations

import logging
import uuid
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from sqlalchemy import func, select

from life_graph.config import settings
from life_graph.core.events import EventBus, EventType
from life_graph.models.db import (
    Approval,
    CaptureEvent,
    Decision,
    Memory,
    Notification,
    Prediction,
)
from life_graph.services import memory_map
from life_graph.services.interview import InterviewService
from life_graph.services.memory import capture_yield as memory_yield

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

logger = logging.getLogger(__name__)

BRIEF_KIND = "daily_brief"

#: Decisions that can still be revisited: a candidate has not been made yet,
#: and a superseded or discarded one has already been answered.
REVISIT_STATUSES = ("decided", "reviewed")
#: How many recent decisions are assessed for a revisit (newest first).
REVISIT_DECISION_LIMIT = 20
#: How many recent memories are read as possible circumstance-change evidence.
REVISIT_MEMORY_LIMIT = 200
#: At most this many revisit lines a day — the brief is a nudge, not a backlog.
REVISIT_MAX_LINES = 3


def _flags_circumstance_change(memory: Any) -> bool:
    """True when a memory *explicitly* says a premise changed.

    ``assess_decision_revisit`` also reads free text for "changed" / "no
    longer", which an ordinary day's captures are full of. Passing it every
    recent memory would mark every decision revisit-worthy and turn the brief
    into noise, so only memories whose own properties claim an invalidation —
    or that name the decision — are offered as circumstance evidence.
    """
    props = getattr(memory, "properties", None)
    if not isinstance(props, dict):
        return False
    return bool(
        props.get("circumstance_changed")
        or props.get("invalidates_decision")
        or props.get("decision_id")
    )


def _review_recorded(decision: Any) -> bool:
    """True when this decision's scheduled review has already been carried out."""
    review_at = getattr(decision, "review_at", None)
    reviewed_at = getattr(decision, "reviewed_at", None)
    if not isinstance(review_at, datetime) or not isinstance(reviewed_at, datetime):
        return False
    review_at = review_at if review_at.tzinfo else review_at.replace(tzinfo=UTC)
    reviewed_at = reviewed_at if reviewed_at.tzinfo else reviewed_at.replace(tzinfo=UTC)
    return reviewed_at >= review_at


def build_brief_evidence(
    *,
    held: list[Any],
    questions: list[dict[str, Any]],
    capture_summary: dict[str, Any],
    watcher_summary: Any,
    big_decisions: list[Any],
    approvals_line: str | None = None,
    memory_lines: list[str] | None = None,
    night_shift: list[str] | None = None,
    decision_revisits: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Build 'why am I seeing this?' evidence items for the daily brief (P3 §3.13)."""
    evidence: list[dict[str, Any]] = []
    if held:
        evidence.append(
            {
                "section": "held_notifications",
                "count": len(held),
                "why": "Unread high-priority notifications since last brief",
            }
        )
    if questions:
        evidence.append(
            {
                "section": "interview_questions",
                "count": len(questions),
                "why": "Daily memory-gap questions scheduled for user review",
            }
        )
    if capture_summary.get("total"):
        evidence.append(
            {
                "section": "captures",
                "count": capture_summary["total"],
                "why": "New captures recorded in the last 24 hours",
            }
        )
    if watcher_summary:
        evidence.append(
            {
                "section": "watchers",
                "count": len(watcher_summary) if isinstance(watcher_summary, (list, dict)) else 1,
                "why": "Background watcher activity in the last 24 hours",
            }
        )
    if big_decisions:
        evidence.append(
            {
                "section": "decisions",
                "count": len(big_decisions),
                "why": "High-impact decisions logged in the last 24 hours",
            }
        )
    if approvals_line:
        evidence.append(
            {"section": "approvals", "count": 1, "why": "Pending approval items awaiting sign-off"}
        )
    if memory_lines:
        evidence.append(
            {
                "section": "memory",
                "count": len(memory_lines),
                "why": "Memory yield and review-queue updates",
            }
        )
    if night_shift:
        evidence.append(
            {
                "section": "night_shift",
                "count": len(night_shift),
                "why": "Overnight automated tasks completed or queued",
            }
        )
    if decision_revisits:
        evidence.append(
            {
                "section": "decision_revisits",
                "count": len(decision_revisits),
                "why": "Decisions whose review date was reached or whose prediction was falsified",
            }
        )
    return evidence


class BriefComposer:
    """Composes and stores the daily brief for a tenant."""

    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
        event_bus: EventBus | None = None,
    ) -> None:
        self._session_factory = session_factory
        self._event_bus = event_bus

    # ── Compose ───────────────────────────────────────────────

    async def compose_daily(self, tenant_id: str) -> dict[str, Any] | None:
        """Compose today's brief. Returns None when there is nothing to say.

        Sections, in order:
        1. Held / high-priority notifications since the last brief
        2. Today's interview questions (generated here, budgeted)
        3. Yesterday's capture summary (one line)
        4. Watcher digest (event counts per watcher, last 24h)
        """
        now = datetime.now(UTC)
        since = now - timedelta(hours=24)

        # 1+2 — interview questions (generation includes the expire sweep)
        async with self._session_factory() as session:
            interview = InterviewService(session, self._event_bus)
            questions = await interview.generate_daily(
                tenant_id, max_questions=settings.interview_max_questions_per_day
            )
            question_data = [
                {"id": str(q.id), "question": q.question, "origin": q.origin} for q in questions
            ]
            await session.commit()

        held = await self._collect_held_notifications(tenant_id, since)
        capture_summary = await self._capture_summary(tenant_id, since)
        watcher_summary = await self._watcher_summary(tenant_id, since)
        big_decisions = await self._big_decisions(tenant_id, since)
        decision_revisits = await self._decision_revisit_lines(tenant_id, now)
        connector_sections = await self._connector_sections(tenant_id, now)
        assistant_lines = await self._assistant_lines(tenant_id)
        night_shift = await self._night_shift_lines(tenant_id, since)
        monday = now.weekday() == 0
        tech_watch = await self._tech_watch_lines(tenant_id) if monday else []
        money_week = await self._money_checkin_lines(tenant_id, now) if monday else []
        memory_review = await self._memory_review_line(tenant_id, since)
        memory_lines = await self._memory_yield_lines(tenant_id, since)
        if memory_review:
            memory_lines.append(memory_review)
        if now.weekday() == 6:  # Sunday: what the Memory map learned this week
            map_week = await self._map_week_line(tenant_id, now)
            if map_week:
                memory_lines.append(map_week)
        approvals_line = await self._approvals_line(tenant_id, now)

        core = self._format_body(
            held,
            question_data,
            capture_summary,
            watcher_summary,
            big_decisions,
            decision_revisits=decision_revisits,
        )
        sections = self._extra_sections(
            connector_sections,
            money_week,
            tech_watch,
            night_shift,
            memory_lines,
            assistant_lines,
            approvals_line,
        )
        if not sections and not core:
            logger.info("No brief content for tenant %s — staying silent", tenant_id)
            return None

        body = self._render_body(sections, core)
        title = f"Daily Brief — {now.date().isoformat()}"
        evidence = build_brief_evidence(
            held=held,
            questions=question_data,
            capture_summary=capture_summary,
            watcher_summary=watcher_summary,
            big_decisions=big_decisions,
            approvals_line=approvals_line,
            memory_lines=memory_lines,
            night_shift=night_shift,
            decision_revisits=decision_revisits,
        )

        logger.info(
            "Composed brief for %s: %d questions, %d held notifications",
            tenant_id,
            len(question_data),
            len(held),
        )
        return await self._store_brief(
            tenant_id,
            title,
            body,
            {
                "kind": BRIEF_KIND,
                "questions": question_data,
                "held_notification_ids": [h["id"] for h in held],
                "capture_summary": capture_summary,
                "watcher_summary": watcher_summary,
                "big_decisions": big_decisions,
                "decision_revisits": decision_revisits,
                "connectors": connector_sections["local"] if connector_sections else None,
                "evidence": evidence,
            },
        )

    async def _store_brief(
        self,
        tenant_id: str,
        title: str,
        body: str,
        metadata: dict[str, Any],
    ) -> dict[str, Any]:
        """Persist the brief as a Notification, announce it, and return the
        result payload."""
        async with self._session_factory() as session:
            notif = Notification(
                id=uuid.uuid4(),
                tenant_id=tenant_id,
                priority="info",
                channel="terminal",
                title=title,
                body=body,
                extra_metadata=metadata,
                source_type="brief",
            )
            session.add(notif)
            await session.commit()
            notif_id = str(notif.id)

        if self._event_bus:
            await self._event_bus.emit(
                EventType.BRIEF_COMPOSED,
                {
                    "notification_id": notif_id,
                    "tenant_id": tenant_id,
                    "title": title,
                },
            )

        return {
            "id": notif_id,
            "title": title,
            "body": body,
            "questions": metadata.get("questions"),
            "evidence": metadata.get("evidence"),
        }

    # ── Read ──────────────────────────────────────────────────

    @staticmethod
    def _extra_sections(
        connector_sections: dict[str, dict[str, Any]] | None,
        money_week: list[str],
        tech_watch: list[str],
        night_shift: list[str] | None,
        memory_lines: list[str],
        assistant_lines: list[str],
        approvals_line: str | None,
    ) -> list[tuple[str, list[str]]]:
        """The optional sections around the core body, in delivery order.

        Each new section is added here alone; the emptiness check and the
        rendered body derive from the returned list.
        """
        sections: list[tuple[str, list[str]]] = []
        if money_week:
            # Categories and percentages only: this body leaves the machine.
            sections.append(("Money this week", [f"- {x}" for x in money_week]))
        if tech_watch:
            # Public pages about public releases: fine to leave the machine.
            sections.append(("Tech watch", list(tech_watch)))
        if night_shift:
            # Code work, not personal data: fine to leave the machine.
            lines = [f"- {night_shift[0]}", *[f"  - {x}" for x in night_shift[1:]]]
            sections.append(("Night shift", lines))
        if memory_lines:
            # Counts only (yield per surface, review queue): this body leaves
            # the machine.
            sections.append(("Memory", [f"- {x}" for x in memory_lines]))
        if assistant_lines:
            # Kinds, dates and percentages only: this body leaves the machine.
            sections.append(("Coming up", [f"- {line}" for line in assistant_lines]))
        if approvals_line:
            # Kinds, counts and an age only: this body leaves the machine.
            sections.append(("Waiting for you", [f"- {approvals_line}"]))
        if connector_sections and connector_sections["external"]["text"]:
            # The stored body is what Telegram and Web Push send off the
            # machine, so it carries the cloud rendering; the dashboard reads
            # the full local rendering from the metadata below.
            sections.append(("", [connector_sections["external"]["text"]]))
        return sections

    @staticmethod
    def _render_body(sections: list[tuple[str, list[str]]], core: str) -> str:
        """Join the sections over the core body: each header gets a ``##``
        heading, and a headerless section is raw text on top."""
        out = core
        for header, lines in sections:
            block = "\n".join(lines)
            if header:
                out = f"## {header}\n{block}\n\n{out}".strip()
            else:
                out = f"{block}\n\n{out}".strip()
        return out

    async def get_today(self, tenant_id: str) -> dict[str, Any] | None:
        """Latest composed brief from the last 48h (dashboard/CLI rendering)."""
        since = datetime.now(UTC) - timedelta(hours=48)
        async with self._session_factory() as session:
            result = await session.execute(
                select(Notification)
                .where(
                    Notification.tenant_id == tenant_id,
                    Notification.source_type == "brief",
                    Notification.created_at >= since,
                )
                .order_by(Notification.created_at.desc())
                .limit(1)
            )
            notif = result.scalars().first()
            if notif is None:
                return None
            return {
                "id": str(notif.id),
                "title": notif.title,
                "body": notif.body,
                "created_at": notif.created_at.isoformat(),
                "metadata": notif.extra_metadata,
                "is_read": notif.is_read,
            }

    # ── Sections ──────────────────────────────────────────────

    async def _collect_held_notifications(
        self, tenant_id: str, since: datetime
    ) -> list[dict[str, Any]]:
        """Undelivered notifications held for the brief.

        Includes anything flagged ``deliver_at_brief`` plus undelivered
        critical/important notifications since the last brief. Marks
        collected rows as delivered.
        """
        async with self._session_factory() as session:
            result = await session.execute(
                select(Notification).where(
                    Notification.tenant_id == tenant_id,
                    Notification.is_delivered.is_(False),
                    Notification.is_read.is_(False),
                    Notification.created_at >= since,
                    Notification.source_type != "brief",
                )
            )
            rows = list(result.scalars())
            held = []
            now = datetime.now(UTC)
            for n in rows:
                flagged = (n.extra_metadata or {}).get("deliver_at_brief")
                if flagged or n.priority in ("critical", "important"):
                    held.append({"id": str(n.id), "title": n.title, "priority": n.priority})
                    n.is_delivered = True
                    n.delivered_at = now
            await session.commit()
            held.sort(key=lambda h: 0 if h["priority"] == "critical" else 1)
            return held

    async def _capture_summary(self, tenant_id: str, since: datetime) -> dict[str, int]:
        """One-line counts: captures, memories, decisions in the window."""
        async with self._session_factory() as session:
            captures = await session.scalar(
                select(func.count())
                .select_from(CaptureEvent)
                .where(
                    CaptureEvent.tenant_id == tenant_id,
                    CaptureEvent.occurred_at >= since,
                )
            )
            memories = await session.scalar(
                select(func.count())
                .select_from(Memory)
                .where(
                    Memory.tenant_id == tenant_id,
                    Memory.created_at >= since,
                )
            )
            decisions = await session.scalar(
                select(func.count())
                .select_from(Decision)
                .where(
                    Decision.tenant_id == tenant_id,
                    Decision.created_at >= since,
                )
            )
            pending = await session.scalar(
                select(func.count())
                .select_from(Memory)
                .where(Memory.tenant_id == tenant_id, Memory.status == "pending")
            )
        summary = {
            "captures": captures or 0,
            "memories": memories or 0,
            "decisions": decisions or 0,
        }
        summary["total"] = sum(summary.values())
        summary["pending_approval"] = int(pending or 0)
        return summary

    async def _big_decisions(self, tenant_id: str, since: datetime) -> list[dict[str, Any]]:
        """Big candidate decisions in the window, for a one-time challenge nudge.

        The 24h window + daily cadence means each big decision surfaces in at
        most one brief — "once, never nagging" without extra state.
        """
        from life_graph.services.judgment import BIG_DECISION_TAG

        async with self._session_factory() as session:
            result = await session.execute(
                select(Decision)
                .where(
                    Decision.tenant_id == tenant_id,
                    Decision.status == "candidate",
                    Decision.created_at >= since,
                    Decision.domain_tags.any(BIG_DECISION_TAG),
                )
                .order_by(Decision.created_at.desc())
                .limit(5)
            )
            return [{"id": str(d.id), "title": d.title} for d in result.scalars().all()]

    async def _decision_revisit_lines(self, tenant_id: str, now: datetime) -> list[str]:
        """Decisions a change has overtaken — review date reached, or a prediction falsified.

        The judgment engine already knows when a decision has gone stale
        (``services/judgment.assess_decision_revisit``: scheduled review
        reached, evidence-backed prediction falsified, or a premise that
        changed). The brief is where that reaches the owner, because nothing
        else asks: a review date nobody is told about is a column, not a review.

        Two noise gates, because a line that fires forever teaches the owner to
        skip the whole brief: a decision whose review has been recorded is
        dropped (:func:`_review_recorded`), and only predictions falsified
        inside the window and memories that explicitly flag an invalidation
        (:func:`_flags_circumstance_change`) are offered as evidence.
        """
        from life_graph.services.judgment import assess_decision_revisit

        since = now - timedelta(hours=24)
        try:
            async with self._session_factory() as session:
                decisions = list(
                    (
                        await session.execute(
                            select(Decision)
                            .where(
                                Decision.tenant_id == tenant_id,
                                Decision.status.in_(REVISIT_STATUSES),
                            )
                            .order_by(Decision.created_at.desc())
                            .limit(REVISIT_DECISION_LIMIT)
                        )
                    )
                    .scalars()
                    .all()
                )
                if not decisions:
                    return []
                predictions = list(
                    (
                        await session.execute(
                            select(Prediction).where(
                                Prediction.tenant_id == tenant_id,
                                Prediction.decision_id.in_([d.id for d in decisions]),
                            )
                        )
                    )
                    .scalars()
                    .all()
                )
                recent = list(
                    (
                        await session.execute(
                            select(Memory)
                            .where(
                                Memory.tenant_id == tenant_id,
                                Memory.created_at >= since,
                            )
                            .order_by(Memory.created_at.desc())
                            .limit(REVISIT_MEMORY_LIMIT)
                        )
                    )
                    .scalars()
                    .all()
                )
        except Exception:
            logger.warning("Decision revisit lines failed for %s", tenant_id, exc_info=True)
            return []

        changed = [m for m in recent if _flags_circumstance_change(m)]
        falsified: dict[Any, list[Any]] = {}
        for p in predictions:
            resolved = getattr(p, "resolved_at", None)
            if getattr(p, "outcome", "pending") != "incorrect":
                continue
            if resolved is not None:
                resolved = resolved if resolved.tzinfo else resolved.replace(tzinfo=UTC)
                if resolved < since:
                    continue
            falsified.setdefault(p.decision_id, []).append(p)

        lines: list[str] = []
        for d in decisions:
            if _review_recorded(d) and not falsified.get(d.id):
                continue
            assessment = assess_decision_revisit(
                d, falsified.get(d.id, []), memories=changed, now=now
            )
            if assessment.get("should_revisit"):
                reasons = ", ".join(assessment.get("reasons") or [])
                lines.append(f"Revisit decision '{d.title}': {reasons}")
            if len(lines) >= REVISIT_MAX_LINES:
                break
        return lines

    async def _watcher_summary(self, tenant_id: str, since: datetime) -> dict[str, int]:
        """Watch-event counts per watcher in the window (empty if none)."""
        try:
            from life_graph.watchers.models import WatchEvent
        except ImportError:
            return {}
        async with self._session_factory() as session:
            result = await session.execute(
                select(WatchEvent.watcher_name, func.count())
                .where(
                    WatchEvent.tenant_id == tenant_id,
                    WatchEvent.created_at >= since,
                )
                .group_by(WatchEvent.watcher_name)
            )
            return {name or "unknown": count for name, count in result.all()}

    async def _night_shift_lines(self, tenant_id: str, since: datetime) -> list[str]:
        """What the coding engines did (services/night_shift.py, Job 2)."""
        try:
            from life_graph.services import night_shift

            async with self._session_factory() as session:
                return night_shift.lines(await night_shift.report(session, tenant_id, since))
        except Exception:
            logger.warning("Night shift lines failed for %s", tenant_id, exc_info=True)
            return []

    async def _memory_review_line(self, tenant_id: str, since: datetime) -> str | None:
        """How many new memories wait for the owner's review. Counts only: this body
        leaves the machine (Telegram, Web Push), the memories themselves do not.

        A review queue nobody opens is not a gate: on 2026-10-22, 3,668 memories
        had waited nine days. One line a day keeps it small.
        """
        try:
            async with self._session_factory() as session:
                pending = Memory.tenant_id == tenant_id, Memory.status == "pending"
                new = await session.scalar(
                    select(func.count()).where(*pending, Memory.created_at >= since)
                )
                total = await session.scalar(select(func.count()).where(*pending))
        except Exception:
            logger.warning("Memory review line failed for %s", tenant_id, exc_info=True)
            return None
        if not new:
            return None
        days = settings.pending_memory_expiry_days
        expiry = (
            f" Ones you leave unanswered are dropped {days} days after I ask." if days > 0 else ""
        )
        word = "memory" if new == 1 else "memories"
        return (
            f"{new} new {word} to review ({total} waiting in all): Keep or Drop them in the "
            f"Memory check chat.{expiry}"
        )

    async def _map_week_line(self, tenant_id: str, now: datetime) -> str | None:
        """Sunday: what the Memory map learned in 7 days (docs/specs/memory-map.md AC-10)."""
        try:
            async with self._session_factory() as session:
                counts = await memory_map.week_counts(session, tenant_id, now - timedelta(days=7))
        except Exception:
            logger.warning("Map week line failed for %s", tenant_id, exc_info=True)
            return None
        return memory_map.week_line(counts)

    async def _memory_yield_lines(self, tenant_id: str, since: datetime) -> list[str]:
        """What the capture spine kept in the window (services/memory/capture_yield.py).

        Counts only. The line that says "935 captures → 2 kept" is the one
        nobody had on 2026-10-24.
        """
        try:
            async with self._session_factory() as session:
                return memory_yield.lines(await memory_yield.report(session, tenant_id, since))
        except Exception:
            logger.warning("Memory yield lines failed for %s", tenant_id, exc_info=True)
            return []

    async def _approvals_line(self, tenant_id: str, now: datetime) -> str | None:
        """How many approvals wait, by kind, and how old the oldest is.

        Both queues: autonomy's ``approval_queue`` (commands, agent tasks) and
        the memory/driver ``Approval`` rows. A queue nobody opens is not a
        gate — on 2026-10-24, 20 command approvals had waited since 4 Oct —
        and per-item pings were what trained the owner to ignore it. One
        line a day instead; the stale sweep closes what nobody answers.
        """
        from life_graph.autonomy.models import ApprovalQueueEntry

        try:
            async with self._session_factory() as session:
                rows = list(
                    (
                        await session.execute(
                            select(
                                ApprovalQueueEntry.kind,
                                func.count(),
                                func.min(ApprovalQueueEntry.created_at),
                            )
                            .where(
                                ApprovalQueueEntry.tenant_id == tenant_id,
                                ApprovalQueueEntry.status == "pending",
                            )
                            .group_by(ApprovalQueueEntry.kind)
                        )
                    ).all()
                )
                rows += list(
                    (
                        await session.execute(
                            select(Approval.kind, func.count(), func.min(Approval.created_at))
                            .where(Approval.tenant_id == tenant_id, Approval.status == "pending")
                            .group_by(Approval.kind)
                        )
                    ).all()
                )
        except Exception:
            logger.warning("Approvals line failed for %s", tenant_id, exc_info=True)
            return None
        return self.format_approvals_line(rows, now)

    @staticmethod
    def format_approvals_line(rows: list[tuple], now: datetime) -> str | None:
        """``(kind, count, oldest_created_at)`` rows → one line, or None when empty."""
        by_kind: dict[str, int] = {}
        oldest: datetime | None = None
        for kind, count, first in rows:
            if not count:
                continue
            by_kind[kind or "other"] = by_kind.get(kind or "other", 0) + int(count)
            if first is not None and (oldest is None or first < oldest):
                oldest = first
        total = sum(by_kind.values())
        if not total:
            return None
        age = ""
        if oldest is not None:
            days = max(0, (now - oldest).days)
            age = f" (oldest {days} day{'s' if days != 1 else ''})"
        kinds = ", ".join(f"{k} {n}" for k, n in sorted(by_kind.items(), key=lambda i: -i[1]))
        word = "approval" if total == 1 else "approvals"
        return f"{total} {word} waiting{age}: {kinds}."

    async def _money_checkin_lines(self, tenant_id: str, now: datetime) -> list[str]:
        """Monday's money check-in, cloud-safe (services/finance/checkin.py, Job 5)."""
        try:
            from life_graph.connectors.tools import user_tz
            from life_graph.services.finance import checkin as money_checkin

            today = now.astimezone(user_tz()).date()
            async with self._session_factory() as session:
                data = await money_checkin.checkin(session, tenant_id, today)
            return money_checkin.lines(data, amounts=False)
        except Exception:
            logger.warning("Money check-in lines failed for %s", tenant_id, exc_info=True)
            return []

    async def _tech_watch_lines(self, tenant_id: str) -> list[str]:
        """Monday's tech-watch digest (services/web_research.py, Job 10), then
        what changed this week on the v2 library's tools (the tool watch)."""
        lines: list[str] = []
        try:
            from life_graph.services.web_research import digest_lines

            async with self._session_factory() as session:
                lines += await digest_lines(session, tenant_id)
        except Exception:
            logger.warning("Tech watch lines failed for %s", tenant_id, exc_info=True)
        try:
            from life_graph.watchers.tool_watch_watcher import brief_lines

            async with self._session_factory() as session:
                lines += await brief_lines(session, tenant_id)
        except Exception:
            logger.warning("Tool watch lines failed for %s", tenant_id, exc_info=True)
        return lines

    async def _assistant_lines(self, tenant_id: str) -> list[str]:
        """Documents, budgets, study cards, invoices (services/assistant_daily.py)."""
        try:
            from life_graph.services.assistant_daily import brief_lines

            return await brief_lines(self._session_factory, tenant_id)
        except Exception:
            logger.warning("Assistant brief lines failed for %s", tenant_id, exc_info=True)
            return []

    async def _connector_sections(self, tenant_id: str, now: datetime) -> dict[str, Any] | None:
        """Calendar/mail sections; a connector problem never blocks the brief."""
        if not settings.connectors_enabled:
            return None
        try:
            from life_graph.connectors.brief import brief_sections

            return await brief_sections(tenant_id, now)
        except Exception:
            logger.warning("Connector brief sections failed for %s", tenant_id, exc_info=True)
            return None

    # ── Formatting ────────────────────────────────────────────

    @staticmethod
    def _format_body(
        held: list[dict[str, Any]],
        questions: list[dict[str, Any]],
        capture_summary: dict[str, int],
        watcher_summary: dict[str, int],
        big_decisions: list[dict[str, Any]] | None = None,
        decision_revisits: list[str] | None = None,
    ) -> str:
        lines: list[str] = []
        if held:
            lines.append("## Needs attention")
            for h in held:
                lines.append(f"- [{h['priority']}] {h['title']}")
            lines.append("")
        if big_decisions:
            lines.append("## Big decision — want me to argue against it first?")
            for d in big_decisions:
                lines.append(
                    f"- {d['title']}  _(challenge: POST /judgment/decisions/{d['id']}/challenge)_"
                )
            lines.append("")
        if decision_revisits:
            lines.append("## Revisit a decision")
            for line in decision_revisits:
                lines.append(f"- {line}")
            lines.append("")
        if questions:
            lines.append("## Questions for you")
            for q in questions:
                lines.append(f"- {q['question']}  _(answer: POST /interview/{q['id']}/answer)_")
            lines.append("")
        if capture_summary["total"]:
            lines.append(
                f"Yesterday: {capture_summary['captures']} captures, "
                f"{capture_summary['memories']} new memories, "
                f"{capture_summary['decisions']} decisions."
            )
            lines.append("")
        if capture_summary.get("pending_approval"):
            lines.append(
                f"{capture_summary['pending_approval']} memories are waiting for your approval."
            )
        if watcher_summary:
            parts = ", ".join(f"{name}: {n}" for name, n in sorted(watcher_summary.items()))
            lines.append(f"Watchers (24h): {parts}")
        return "\n".join(lines).strip()

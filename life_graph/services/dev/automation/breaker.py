"""Circuit breaker for automatic starts, per source (``intake:<id>``) or job (``schedule:<id>``).

A failure whose **normalised** reason (times, ids, hashes, paths and numbers
replaced by placeholders) equals the previous one counts up; a different
reason starts the count at 1; a success resets it. At the threshold (default
3) the key **trips**: automatic starts for it stop, and a notice goes out
("Automation paused: <label> — <reason>"). It stays tripped until the owner
resets it, or a manual start of that source/job succeeds. The breaker never
stops manual work and never starts anything. Each task's outcome is counted
once (``counted``). With the breaker disabled nothing is recorded and nothing
is tripped.

**Auto-pause** (2026-11-29, :meth:`Breaker.auto_pause`): a night-shift
(``nightly:<project id>``) or intake source whose tasks over the last
:data:`AUTO_PAUSE_WINDOW` were mostly bad -- at least
:data:`AUTO_PAUSE_MIN_TASKS` settled tasks, :data:`AUTO_PAUSE_BAD_SHARE` or
more of them failed, dismissed or rejected -- trips its breaker the same way
(``auto_paused_at`` set, a notice sent). Unlike a run of identical failures,
a later success does not un-trip it: only the owner's reset resumes it, and
the window then starts at the reset (``resumed_at``) so the same bad week does
not pause it again.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from life_graph.services.dev.automation.status import (
    bad_outcome,
    failure_reason,
    finished,
    settled,
)

if TYPE_CHECKING:
    from collections.abc import Iterable

    from life_graph.services.dev.automation.ports import Notifier, Store
    from life_graph.services.dev.automation.settings import BreakerSettings

logger = logging.getLogger(__name__)

LABEL_MAX = 120
#: Source auto-pause: the window, the fewest settled tasks, the bad share.
AUTO_PAUSE_WINDOW = timedelta(days=7)
AUTO_PAUSE_MIN_TASKS = 10
AUTO_PAUSE_BAD_SHARE = 0.7
REASON_MAX = 300
COUNTED_MAX = 50

_ISO_TIME = re.compile(
    r"\b\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:?\d{2})?\b"
)
_CLOCK = re.compile(r"\b\d{1,2}:\d{2}(:\d{2})?\b")
_UUID = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I)
# Unix paths (/a/b, ./a, ~/a) and Windows paths (C:\a\b).
_PATH = re.compile(r"(?:[A-Za-z]:\\|~/|\.{0,2}/)[^\s'\"`:,;()]+")
_PREFIXED_ID = re.compile(r"\b[a-z]{1,10}_[A-Za-z0-9]{4,}\b")
_HEX = re.compile(r"\b(?=[0-9a-f]*\d)[0-9a-f]{7,}\b", re.I)
_DIGITS = re.compile(r"\d+")


def intake_key(source_id: str) -> str:
    return f"intake:{source_id}"


def schedule_key(job_id: str) -> str:
    return f"schedule:{job_id}"


def nightly_key(project_id: str) -> str:
    """The night shift's suggestions for one project (services/dev/suggestions.py)."""
    return f"nightly:{project_id}"


def normalise_reason(reason: str | None) -> str:
    """The failure reason with its varying parts replaced, for comparing failures."""
    out = str(reason or "")
    for pattern, repl in (
        (_ISO_TIME, "<time>"),
        (_CLOCK, "<time>"),
        (_UUID, "<id>"),
        (_PATH, "<path>"),
        (_PREFIXED_ID, "<id>"),
        (_HEX, "<id>"),
        (_DIGITS, "#"),
    ):
        out = pattern.sub(repl, out)
    out = " ".join(out.split()) or "Unknown failure"
    return out if len(out) <= REASON_MAX else out[: REASON_MAX - 1] + "…"


@dataclass
class BreakerState:
    key: str
    label: str
    tripped: bool = False
    consecutive_failures: int = 0
    last_reason: str | None = None
    tripped_at: datetime | None = None
    updated_at: datetime | None = None
    counted: list[str] = field(default_factory=list)
    #: Set while the source is auto-paused (only the owner's reset clears it).
    auto_paused_at: datetime | None = None
    #: The owner's last reset: the auto-pause window starts here at the earliest.
    resumed_at: datetime | None = None

    def dump(self) -> dict[str, Any]:
        """The API shape (race-app ``BreakerState``). An auto-pause shows as
        ``tripped`` with its reason in ``lastReason`` ("auto-paused: ...")."""
        return {
            "key": self.key,
            "label": self.label,
            "tripped": self.tripped,
            "consecutiveFailures": self.consecutive_failures,
            "lastReason": self.last_reason,
            "trippedAt": self.tripped_at.isoformat() if self.tripped_at else None,
            "updatedAt": self.updated_at.isoformat() if self.updated_at else None,
        }


def _label(text: str | None) -> str:
    return (text or "").strip()[:LABEL_MAX] or "Automation"


def _counted(prev: list[str], task_id: str | None) -> list[str]:
    return [*prev, task_id][-COUNTED_MAX:] if task_id else list(prev)


def apply_failure(
    prev: BreakerState | None,
    key: str,
    label: str,
    reason: str,
    threshold: int,
    now: datetime,
    task_id: str | None = None,
) -> tuple[BreakerState, bool]:
    """The state after one failure, and whether this failure tripped it."""
    normal = normalise_reason(reason)
    same = prev is not None and prev.last_reason == normal and prev.consecutive_failures > 0
    count = prev.consecutive_failures + 1 if same else 1
    was_tripped = bool(prev and prev.tripped)
    tripping = not was_tripped and count >= threshold
    paused = prev.auto_paused_at if prev else None
    state = BreakerState(
        key=key,
        label=_label(label),
        tripped=was_tripped or tripping,
        consecutive_failures=count,
        # An auto-paused source keeps the pause's reason: that is why it stopped.
        last_reason=prev.last_reason if prev is not None and paused else normal,
        tripped_at=now if tripping else (prev.tripped_at if was_tripped and prev else None),
        updated_at=now,
        counted=_counted(prev.counted if prev else [], task_id),
        auto_paused_at=paused,
        resumed_at=prev.resumed_at if prev else None,
    )
    return state, tripping


def apply_success(
    prev: BreakerState | None, key: str, label: str, now: datetime, task_id: str | None = None
) -> BreakerState | None:
    """The state after a success (count 0, not tripped); None = nothing to write."""
    if prev is None:
        return None
    if prev.auto_paused_at is not None:
        # Auto-paused: one success does not resume a mostly failing source.
        return replace(prev, counted=_counted(prev.counted, task_id)) if task_id else None
    if prev.consecutive_failures == 0 and not prev.tripped:
        return replace(prev, counted=_counted(prev.counted, task_id)) if task_id else None
    return BreakerState(
        key=key,
        label=_label(label),
        updated_at=now,
        counted=_counted(prev.counted, task_id),
        resumed_at=prev.resumed_at,
    )


def _created(view: dict[str, Any]) -> datetime | None:
    raw = view.get("created_at")
    if not raw:
        return None
    try:
        parsed = datetime.fromisoformat(str(raw))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


def assess_window(
    views: Iterable[dict[str, Any]], since: datetime
) -> tuple[int, int, dict[str, int]]:
    """``(bad, settled, counts by kind)`` over the tasks created at or after *since*."""
    bad = total = 0
    kinds: dict[str, int] = {}
    seen: set[str] = set()
    for view in views:
        created = _created(view)
        task_id = str(view.get("id") or "")
        if created is None or created < since or not settled(view):
            continue
        if task_id and task_id in seen:
            continue
        seen.add(task_id)
        total += 1
        kind = bad_outcome(view)
        if kind:
            bad += 1
            kinds[kind] = kinds.get(kind, 0) + 1
    return bad, total, kinds


def should_auto_pause(bad: int, total: int) -> bool:
    """At least AUTO_PAUSE_MIN_TASKS settled tasks, AUTO_PAUSE_BAD_SHARE or more bad."""
    return total >= AUTO_PAUSE_MIN_TASKS and bad >= AUTO_PAUSE_BAD_SHARE * total


def auto_pause_reason(bad: int, total: int, kinds: dict[str, int]) -> str:
    parts = ", ".join(f"{n} {k}" for k, n in sorted(kinds.items(), key=lambda kv: -kv[1]))
    days = AUTO_PAUSE_WINDOW.days
    return f"auto-paused: {bad} of its last {total} tasks in {days} days went wrong ({parts})"


class Breaker:
    """The breaker of one tenant, over a :class:`Store` and a :class:`Notifier`."""

    def __init__(
        self,
        store: Store,
        notifier: Notifier,
        tenant_id: str,
        settings: BreakerSettings,
        now: datetime,
    ) -> None:
        self._store = store
        self._notifier = notifier
        self._tenant = tenant_id
        self._settings = settings
        self._now = now

    async def is_tripped(self, key: str) -> bool:
        """Automatic starts for *key* must stop (never while the breaker is disabled)."""
        if not self._settings.enabled:
            return False
        state = await self._store.get_breaker(self._tenant, key)
        return bool(state and state.tripped)

    async def record_failure(
        self,
        key: str,
        label: str,
        reason: str,
        task_id: str | None = None,
        *,
        trip_now: bool = False,
    ) -> BreakerState | None:
        """Count one failure (each *task_id* once); notify when it trips.

        *trip_now* trips on this failure whatever the threshold (a scheduled
        job's failed success check, automation/success_check.py)."""
        if not self._settings.enabled:
            return None
        tripped_now = False

        def update(prev: BreakerState | None) -> BreakerState | None:
            nonlocal tripped_now
            if task_id and prev and task_id in prev.counted:
                return None
            threshold = 1 if trip_now else self._settings.threshold
            state, tripped_now = apply_failure(
                prev, key, label, reason, threshold, self._now, task_id
            )
            return state

        state = await self._store.update_breaker(self._tenant, key, update)
        if tripped_now and state is not None:
            logger.warning(
                "Automation breaker %s tripped after %d failures: %s",
                key,
                state.consecutive_failures,
                state.last_reason,
            )
            await self._notifier.publish(
                self._tenant,
                kind="breaker",
                title=f"Automation paused: {state.label} — {state.last_reason}"[:500],
                body=(
                    f"Automatic starts for {state.label} stopped after "
                    f"{state.consecutive_failures} identical failures: {state.last_reason}. "
                    "Manual starts still work; reset the breaker in Settings → Automation."
                    if not trip_now
                    else f"Automatic starts for {state.label} stopped: {state.last_reason}. "
                    "Manual starts still work; reset the breaker in Settings → Automation."
                ),
                data={"key": key, "reason": state.last_reason},
            )
        return state

    async def record_success(self, key: str, label: str, task_id: str | None = None) -> None:
        """A success resets the count and un-trips (each *task_id* once)."""
        if not self._settings.enabled:
            return

        def update(prev: BreakerState | None) -> BreakerState | None:
            if task_id and prev and task_id in prev.counted:
                return None
            return apply_success(prev, key, label, self._now, task_id)

        await self._store.update_breaker(self._tenant, key, update)

    async def observe(self, key: str, label: str, view: dict[str, Any] | None) -> None:
        """Feed a task's outcome: failed / needs review → failure, finished → success."""
        if not view:
            return
        reason = failure_reason(view)
        if reason is not None:
            await self.record_failure(key, label, reason, view.get("id"))
        elif finished(view):
            await self.record_success(key, label, view.get("id"))

    async def auto_pause(
        self, key: str, label: str, views: Iterable[dict[str, Any]]
    ) -> BreakerState | None:
        """Trip *key* when its recent tasks (*views*) were mostly bad; notify once.

        Counts settled tasks created within :data:`AUTO_PAUSE_WINDOW`, and not
        before the owner's last reset. Returns the new state when this call
        paused it, else None (disabled, already tripped, or not bad enough).
        """
        if not self._settings.enabled:
            return None
        current = await self._store.get_breaker(self._tenant, key)
        if current is not None and current.tripped:
            return None
        since = self._now - AUTO_PAUSE_WINDOW
        if current is not None and current.resumed_at is not None:
            since = max(since, current.resumed_at)
        bad, total, kinds = assess_window(views, since)
        if not should_auto_pause(bad, total):
            return None
        reason = auto_pause_reason(bad, total, kinds)
        paused: list[BreakerState] = []

        def update(prev: BreakerState | None) -> BreakerState | None:
            if prev is not None and prev.tripped:
                return None  # tripped meanwhile: nothing more to say
            state = BreakerState(
                key=key,
                label=_label(label),
                tripped=True,
                consecutive_failures=prev.consecutive_failures if prev else 0,
                last_reason=reason[:REASON_MAX],
                tripped_at=self._now,
                updated_at=self._now,
                counted=list(prev.counted) if prev else [],
                auto_paused_at=self._now,
                resumed_at=prev.resumed_at if prev else None,
            )
            paused.append(state)
            return state

        await self._store.update_breaker(self._tenant, key, update)
        if not paused:
            return None
        state = paused[0]
        logger.warning("Automation source %s %s", key, reason)
        await self._notifier.publish(
            self._tenant,
            kind="breaker",
            title=f"Automation paused: {state.label} — {bad} of {total} tasks went wrong"[:500],
            body=(
                f"Automatic starts for {state.label} stopped: {reason}. "
                "Manual starts still work; resume it by resetting the breaker in "
                "Settings → Automation."
            ),
            data={"key": key, "reason": reason, "auto_paused": True, "bad": bad, "total": total},
        )
        return state

    async def reset(self, key: str) -> BreakerState | None:
        """Owner reset: count 0, not tripped, auto-pause lifted (its window
        restarts now). None for an unknown key."""
        found: list[BreakerState] = []

        def update(prev: BreakerState | None) -> BreakerState | None:
            if prev is None:
                return None
            state = BreakerState(
                key=key,
                label=prev.label,
                updated_at=self._now,
                counted=prev.counted,
                resumed_at=self._now,
            )
            found.append(state)
            return state

        await self._store.update_breaker(self._tenant, key, update)
        return found[0] if found else None

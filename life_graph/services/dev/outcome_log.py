"""The dev-task outcome log (``dev_outcome_log``): write, read, summarize.

docs/specs/agent-drivers.md, "Escalation ladder, starting floor, outcome log
(2026-11-28)". The dispatcher writes one row when a dispatch ends, on every
terminal path (landed, no changes, needs a person, failed, budget-denied,
parked, crashed); :func:`record_owner_decision` fills ``owner_decision`` when
``record_outcome`` (services/dev/outcomes.py, the trust recorder, unchanged)
settles the PR. Always on. Every write is best-effort: the log must never fail
a dispatch or an outcome.

Who decided each approve / reject / dismiss is ``decided_by`` (``owner`` or
``delegate``, :func:`record_decision`); the review panel's record lands in
``reviews`` (:func:`panel_review`, :func:`attach_panel`); :func:`close_gaps`
writes the row of a finished task no dispatch logged.

Read side: :func:`recent_failure` (the starting floor's "failed before"),
:func:`top_tier_usage` (the ladder's top-rung cap) and :func:`list_outcomes`
(``GET /kernel/drivers/outcomes``, the cockpit).
"""

from __future__ import annotations

import hashlib
import logging
import re
import uuid
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from sqlalchemy import String, cast, func, select

from life_graph.models.db import AgentTask
from life_graph.models.dev_outcomes import DevOutcomeLog
from life_graph.services.dev import routing_stats

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

#: Outcomes that count as "this failed" for the starting floor.
FAILED_OUTCOMES = ("failed", "needs_human", "error")
#: Owner decisions that count as a failure record too.
FAILED_DECISIONS = ("pr_rejected", "closed")

_WS = re.compile(r"\s+")


def instruction_fingerprint(instruction: str | None) -> str:
    """SHA-256 of the instruction, case- and whitespace-normalized."""
    text = _WS.sub(" ", (instruction or "").strip().lower())
    return hashlib.sha256(text.encode()).hexdigest()


def _uuid_or_none(value: Any) -> uuid.UUID | None:
    if value is None or isinstance(value, uuid.UUID):
        return value
    try:
        return uuid.UUID(str(value))
    except ValueError:
        return None


async def write(session_factory: Any, row: dict[str, Any]) -> bool:
    """Insert one outcome row in its own session. True when written."""
    try:
        async with session_factory() as session:
            prior = (
                await session.execute(
                    select(func.count())
                    .select_from(DevOutcomeLog)
                    .where(
                        DevOutcomeLog.tenant_id == row["tenant_id"],
                        DevOutcomeLog.task_id == str(row["task_id"]),
                    )
                )
            ).scalar_one()
            session.add(
                DevOutcomeLog(
                    **{
                        **row,
                        "task_id": str(row["task_id"]),
                        "project_id": _uuid_or_none(row.get("project_id")),
                        "attempt": int(prior or 0) + 1,
                    }
                )
            )
            await session.commit()
        return True
    except Exception:
        logger.debug("Could not write the outcome log for %s", row.get("task_id"), exc_info=True)
        return False


async def recent_failure(
    session_factory: Any,
    tenant_id: str,
    project_id: Any,
    instruction_sha: str,
    *,
    days: int,
) -> bool:
    """Whether this project + instruction failed (or was rejected) in the last *days*.

    Read from the outcome log, so it only knows dispatches logged since it
    exists. An unreadable log reads as "no record" (the floor then simply
    doesn't trigger -- today's behaviour).
    """
    since = datetime.now(UTC) - timedelta(days=days)
    pid = _uuid_or_none(project_id)
    try:
        async with session_factory() as session:
            found = (
                await session.execute(
                    select(DevOutcomeLog.id)
                    .where(
                        DevOutcomeLog.tenant_id == tenant_id,
                        DevOutcomeLog.instruction_sha == instruction_sha,
                        DevOutcomeLog.project_id.is_(None)
                        if pid is None
                        else DevOutcomeLog.project_id == pid,
                        DevOutcomeLog.created_at >= since,
                        (DevOutcomeLog.outcome.in_(FAILED_OUTCOMES))
                        | (DevOutcomeLog.owner_decision.in_(FAILED_DECISIONS)),
                    )
                    .limit(1)
                )
            ).first()
        return found is not None
    except Exception:
        logger.debug("Could not read the outcome log for %s", tenant_id, exc_info=True)
        return False


async def top_tier_usage(session_factory: Any, tenant_id: str) -> tuple[int, int] | None:
    """``(sent to the top rung by the ladder/floor, all dispatches)`` today (UTC).

    None when the log can't be read: the caller then refuses the top rung
    (fail-closed on spend).
    """
    start = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
    try:
        async with session_factory() as session:
            row = (
                await session.execute(
                    select(
                        func.count(),
                        func.count().filter(DevOutcomeLog.reached_top.is_(True)),
                    ).where(
                        DevOutcomeLog.tenant_id == tenant_id,
                        DevOutcomeLog.created_at >= start,
                        # A dispatch refused before any driver was chosen
                        # (WIP limit) is not one the cap is a share of.
                        DevOutcomeLog.start_driver.is_not(None),
                    )
                )
            ).first()
        total, top = row if row is not None else (0, 0)
        return int(top or 0), int(total or 0)
    except Exception:
        logger.debug("Could not count top-rung use for %s", tenant_id, exc_info=True)
        return None


#: ``decided_by`` values. ``owner``: a person (dashboard, race-app, a paired
#: phone, Telegram). ``delegate``: an agent acting under the owner's delegation,
#: or an automatic policy. Calibration and agreement read only ``owner``.
OWNER = "owner"
DELEGATE = "delegate"
DECIDERS = (OWNER, DELEGATE)
#: Decisions that settle the row (``owner_decision``); others are only appended
#: to ``properties.decisions`` (e.g. ``pr_opened``: the PR approval, not its fate).
FINAL_DECISIONS = ("merged", "pr_rejected", "closed", "dismissed")

# resolved_by labels (api/approval_identity.label_of, Telegram) that are a person.
_OWNER_LABELS = frozenset({"owner", "owner:local", "telegram"})


def decided_by_for(resolved_by: str | None) -> str:
    """``owner`` for a person's resolver label, else ``delegate``.

    A service key, ``auto: ...`` policies and ``system`` are delegates. The
    owner's own key is ``owner`` unless the caller said ``decided_by=delegate``
    (api/approval_identity.decided_by), which is stored on the approval.
    """
    label = (resolved_by or "").strip()
    if label in _OWNER_LABELS or label.startswith("phone:"):
        return OWNER
    return DELEGATE


async def record_decision(
    session: AsyncSession,
    tenant_id: str,
    task_id: Any,
    decision: str,
    *,
    decided_by: str | None,
    panel: dict[str, Any] | None = None,
    note: str | None = None,
) -> bool:
    """Record a decision on the task's latest logged dispatch (in *session*).

    Every decision is appended to ``properties.decisions`` as ``{decision,
    decided_by, at, note?}`` and sets ``decided_by``; a final one
    (:data:`FINAL_DECISIONS`) also sets ``owner_decision`` and its time.
    *panel* (``review_panel.panel_for_outcome``) is stored as
    ``properties.review_panel``. ``decided_by`` None = unknown (a PR settled on
    GitHub directly). True when a row was updated.

    Runs in a savepoint: a failure here never undoes the caller's work.
    """
    if not task_id:
        return False
    if decided_by is not None and decided_by not in DECIDERS:
        decided_by = DELEGATE
    try:
        async with session.begin_nested():
            row = (
                await session.execute(
                    select(DevOutcomeLog)
                    .where(
                        DevOutcomeLog.tenant_id == tenant_id,
                        DevOutcomeLog.task_id == str(task_id),
                    )
                    .order_by(DevOutcomeLog.created_at.desc())
                    .limit(1)
                    .with_for_update()
                )
            ).scalar_one_or_none()
            if row is None:
                return False
            now = datetime.now(UTC)
            entry: dict[str, Any] = {
                "decision": decision,
                "decided_by": decided_by,
                "at": now.isoformat(),
            }
            if note:
                entry["note"] = str(note)[:300]
            props = dict(row.properties or {})
            props["decisions"] = [*list(props.get("decisions") or []), entry][-20:]
            if panel is not None:
                props["review_panel"] = panel
            row.properties = props
            row.decided_by = decided_by
            if decision in FINAL_DECISIONS:
                row.owner_decision = decision
                row.owner_decided_at = now
        return True
    except Exception:
        logger.debug("Could not log the decision for %s", task_id, exc_info=True)
        return False


async def mark_reverted(
    session: AsyncSession,
    tenant_id: str,
    task_id: Any,
    *,
    how: str,
    sha: str | None = None,
) -> bool:
    """Flag the task's latest logged dispatch as reverted (in *session*).

    *how*: ``git_revert`` (a "This reverts commit" seen in the project's
    clone) or ``revert_pr`` (the post-merge CI revert PR merged). Sets
    ``reverted`` / ``reverted_at`` once and ``properties.revert``. Runs in a
    savepoint; True when a row was flagged now.
    """
    if not task_id:
        return False
    try:
        async with session.begin_nested():
            row = (
                await session.execute(
                    select(DevOutcomeLog)
                    .where(
                        DevOutcomeLog.tenant_id == tenant_id,
                        DevOutcomeLog.task_id == str(task_id),
                    )
                    .order_by(DevOutcomeLog.created_at.desc())
                    .limit(1)
                    .with_for_update()
                )
            ).scalar_one_or_none()
            if row is None or row.reverted:
                return False
            now = datetime.now(UTC)
            row.reverted = True
            row.reverted_at = now
            row.properties = {
                **(row.properties or {}),
                "revert": {"how": how, "sha": (sha or "")[:40] or None, "at": now.isoformat()},
            }
        return True
    except Exception:
        logger.debug("Could not flag %s as reverted", task_id, exc_info=True)
        return False


async def note_flaky_reruns(
    session: AsyncSession, tenant_id: str, task_id: Any, entries: list[dict[str, Any]]
) -> bool:
    """Append flaky-CI reruns (services/dev/flaky_ci.py) to the task's latest row.

    ``properties.flaky_ci_reruns``, each with its evidence. Runs in a
    savepoint, never raises; True when a row was updated.
    """
    if not task_id or not entries:
        return False
    try:
        async with session.begin_nested():
            row = (
                await session.execute(
                    select(DevOutcomeLog)
                    .where(
                        DevOutcomeLog.tenant_id == tenant_id,
                        DevOutcomeLog.task_id == str(task_id),
                    )
                    .order_by(DevOutcomeLog.created_at.desc())
                    .limit(1)
                    .with_for_update()
                )
            ).scalar_one_or_none()
            if row is None:
                return False
            props = dict(row.properties or {})
            props["flaky_ci_reruns"] = [*(props.get("flaky_ci_reruns") or []), *entries][-20:]
            row.properties = props
        return True
    except Exception:
        logger.debug("Could not note flaky reruns for %s", task_id, exc_info=True)
        return False


async def record_owner_decision(
    session: AsyncSession,
    tenant_id: str,
    task_id: Any,
    decision: str,
    *,
    panel: dict[str, Any] | None = None,
    decided_by: str | None = None,
) -> None:
    """Back-compat wrapper of :func:`record_decision` (a final decision)."""
    await record_decision(session, tenant_id, task_id, decision, decided_by=decided_by, panel=panel)


# ── The review panel on the row ───────────────────────────────

_PANEL_VERDICTS = {
    "approve": "approved",
    "objection": "objected",
    "not_reviewed": "not_reviewed",
    "skipped": "skipped",
}


def panel_review(rec: dict[str, Any] | None) -> dict[str, Any] | None:
    """The review panel's record as one ``reviews`` entry (reviewer ``panel``).

    Each member keeps its model, verdict, ``veto`` (it objected with
    evidence), evidence, logged score and reason; ``panel_verdict`` is the
    combined verdict as the panel said it, ``verdict`` the outcome log's word
    for it. None for no record.
    """
    if not isinstance(rec, dict) or not rec.get("verdict"):
        return None
    members = []
    for m in rec.get("members") or []:
        if not isinstance(m, dict):
            continue
        members.append(
            {
                "model": m.get("model"),
                "verdict": m.get("verdict"),
                "veto": m.get("verdict") == "objection",
                "evidence": m.get("evidence"),
                "score": m.get("score"),
                "reason": (str(m["reason"])[:300] if m.get("reason") else None),
            }
        )
    raw = str(rec["verdict"])
    entry: dict[str, Any] = {
        "reviewer": "panel",
        "verdict": _PANEL_VERDICTS.get(raw, "not_reviewed"),
        "panel_verdict": raw,
        "mode": rec.get("mode"),
        "gated": bool(rec.get("gated")),
        "risky": list(rec.get("risky") or []),
        "members": members,
    }
    if rec.get("reason"):
        entry["concern" if raw == "objection" else "reason"] = str(rec["reason"])[:300]
    return entry


async def attach_panel(
    session_factory: Any, tenant_id: str, task_id: Any, rec: dict[str, Any]
) -> bool:
    """Put a panel record that finished after the row was written on that row.

    Shadow panels run in the background and usually finish after the
    dispatch's row is written: this replaces the row's ``panel`` review entry
    (the overall ``review_verdict`` is left alone: a shadow verdict gated
    nothing) and sets ``properties.review_panel``. Best-effort.
    """
    entry = panel_review(rec)
    if entry is None:
        return False
    try:
        async with session_factory() as session:
            row = (
                await session.execute(
                    select(DevOutcomeLog)
                    .where(
                        DevOutcomeLog.tenant_id == tenant_id,
                        DevOutcomeLog.task_id == str(task_id),
                    )
                    .order_by(DevOutcomeLog.created_at.desc())
                    .limit(1)
                    .with_for_update()
                )
            ).scalar_one_or_none()
            if row is None:
                return False
            reviews = [r for r in (row.reviews or []) if r.get("reviewer") != "panel"]
            row.reviews = [*reviews, entry]
            row.properties = {**(row.properties or {}), "review_panel": rec}
            await session.commit()
        return True
    except Exception:
        logger.debug("Could not attach the panel verdict for %s", task_id, exc_info=True)
        return False


# ── Coverage: a row for every finished dev task ──────────────

#: Outcomes of a task that ended without any dispatch writing a row.
UNDISPATCHED_OUTCOMES = {"cancelled": "cancelled", "failed": "not_run", "completed": "not_run"}


def undispatched_row(task: Any) -> dict[str, Any]:
    """The outcome row of a finished task no dispatch logged (pure).

    Team workers cancelled before they started, plan tasks stopped by a
    failed predecessor, runs cancelled mid-dispatch (the dispatcher's
    ``CancelledError`` skips its own write), tasks failed during restart
    recovery. ``start_driver`` stays None, so the top-rung cap ignores it, and
    ``cancelled`` / ``not_run`` are not failures for the starting floor.
    """
    props = task.properties or {}
    history = task.status_history or []
    note = history[-1].get("note") if history and isinstance(history[-1], dict) else None
    started = task.started_at or task.created_at
    ended = task.completed_at or started
    duration = int((ended - started).total_seconds() * 1000) if started and ended else 0
    why = task.error or note or task.cancel_reason
    return {
        "tenant_id": task.tenant_id,
        "task_id": str(task.id),
        "project_id": task.project_id,
        "task_type": task.task_type or "general",
        "persona": task.assigned_agent,
        "instruction_sha": instruction_fingerprint(task.instructions or task.description),
        "start_reason": "not dispatched",
        "verification": "not_run",
        "reviews": [],
        "review_verdict": "skipped",
        "outcome": UNDISPATCHED_OUTCOMES.get(task.status, "not_run"),
        "duration_ms": max(0, duration),
        "error": str(why)[:300] if why else None,
        "properties": {
            "undispatched": True,
            "status": task.status,
            **({"origin": props["origin"]} if props.get("origin") else {}),
        },
    }


async def close_gaps(
    session_factory: Any,
    *,
    settle_seconds: int = 120,
    lookback_hours: int = 24,
    limit: int = 200,
) -> int:
    """Write the row of every recently finished dev task that has none.

    The dispatcher writes one row per dispatch; a task that finished without
    one (see :func:`undispatched_row`) gets one here, once. Only tasks that
    finished in the last *lookback_hours* (nothing older is backfilled) and at
    least *settle_seconds* ago (the dispatcher's own write has landed). Returns
    the rows written; never raises.
    """
    now = datetime.now(UTC)
    try:
        async with session_factory() as session:
            logged = select(DevOutcomeLog.id).where(
                DevOutcomeLog.tenant_id == AgentTask.tenant_id,
                DevOutcomeLog.task_id == cast(AgentTask.id, String),
            )
            tasks = (
                (
                    await session.execute(
                        select(AgentTask)
                        .where(
                            AgentTask.properties["kind"].astext == "dev_task",
                            AgentTask.status.in_(tuple(UNDISPATCHED_OUTCOMES)),
                            AgentTask.completed_at.is_not(None),
                            AgentTask.completed_at >= now - timedelta(hours=lookback_hours),
                            AgentTask.completed_at <= now - timedelta(seconds=settle_seconds),
                            ~logged.exists(),
                        )
                        .order_by(AgentTask.completed_at)
                        .limit(limit)
                    )
                )
                .scalars()
                .all()
            )
    except Exception:
        logger.debug("Could not look for finished dev tasks without an outcome row", exc_info=True)
        return 0
    written = 0
    for task in tasks:
        if await write(session_factory, undispatched_row(task)):
            written += 1
    if written:
        logger.info("Outcome log: wrote %d row(s) for dev tasks no dispatch logged", written)
    return written


def _row_dict(r: DevOutcomeLog) -> dict[str, Any]:
    return {
        "id": str(r.id),
        "task_id": r.task_id,
        "project_id": str(r.project_id) if r.project_id else None,
        "attempt": r.attempt,
        "task_type": r.task_type,
        "persona": r.persona,
        "start": {
            "driver": r.start_driver,
            "model": r.start_model,
            "tier": r.start_tier,
            "reason": r.start_reason,
        },
        "final": {"driver": r.final_driver, "model": r.final_model, "tier": r.final_tier},
        "escalations": list(r.escalations or []),
        "reached_top": bool(r.reached_top),
        "rounds_used": r.rounds_used,
        "verification": r.verification,
        "reviews": list(r.reviews or []),
        "review_verdict": r.review_verdict,
        "outcome": r.outcome,
        "owner_decision": r.owner_decision,
        "owner_decided_at": r.owner_decided_at.isoformat() if r.owner_decided_at else None,
        "decided_by": r.decided_by,
        "decisions": list((r.properties or {}).get("decisions") or []),
        "keep": r.keep,
        "keep_by": ((r.properties or {}).get("keep") or {}).get("decided_by"),
        "keep_weight": routing_stats.keep_weight((r.properties or {}).get("keep_stratum")),
        "review_panel": (r.properties or {}).get("review_panel"),
        "reverted": bool(r.reverted),
        # Measurement only (drivers/climb_audit.py): why it did not climb, the
        # pin vs the shadow tier, the compute it ran on, a team retry's climb.
        "climb": (r.properties or {}).get("climb"),
        "pin_override": (r.properties or {}).get("pin_override"),
        "billing": (r.properties or {}).get("billing"),
        "team_retry": (r.properties or {}).get("team_retry"),
        "undispatched": bool((r.properties or {}).get("undispatched")),
        # Stage 1 of local coding and resident model swap waits (ladder_steps).
        "local_scope": (r.properties or {}).get("local_scope"),
        "swap_waits": list((r.properties or {}).get("swap_waits") or []),
        "duration_ms": r.duration_ms,
        "cost_usd": r.cost_usd,
        "shadow": {"tier": r.shadow_tier, "reasons": list(r.shadow_reasons or [])},
        "error": r.error,
        "created_at": r.created_at.isoformat() if r.created_at else None,
    }


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Counts the cockpit shows over *rows*: outcomes, tiers, escalations, shadow agreement."""
    outcomes: dict[str, int] = {}
    final_tiers: dict[str, int] = {}
    for r in rows:
        outcomes[r["outcome"]] = outcomes.get(r["outcome"], 0) + 1
        tier = r["final"]["tier"] or "off_ladder"
        final_tiers[tier] = final_tiers.get(tier, 0) + 1
    shadowed = [r for r in rows if r["shadow"]["tier"] and r["final"]["tier"]]
    return {
        "total": len(rows),
        "outcomes": outcomes,
        "final_tiers": final_tiers,
        "escalated": sum(1 for r in rows if any(e.get("to") for e in r["escalations"])),
        "reached_top": sum(1 for r in rows if r["reached_top"]),
        "not_reviewed": sum(1 for r in rows if r["review_verdict"] == "not_reviewed"),
        "review_skipped": sum(1 for r in rows if r["review_verdict"] == "skipped"),
        "shadow_agrees": sum(1 for r in shadowed if r["shadow"]["tier"] == r["final"]["tier"]),
        "shadow_compared": len(shadowed),
        "reverted": sum(1 for r in rows if r.get("reverted")),
        # Each rate with its n, a Wilson 95% interval and "enough" (routing_stats).
        "measures": routing_stats.measures(rows),
    }


async def list_outcomes(
    session: AsyncSession,
    tenant_id: str,
    *,
    days: int = 30,
    project_id: str | None = None,
    limit: int = 500,
) -> dict[str, Any]:
    """The tenant's logged dispatches of the last *days*, newest first, and a summary."""
    since = datetime.now(UTC) - timedelta(days=days)
    stmt = select(DevOutcomeLog).where(
        DevOutcomeLog.tenant_id == tenant_id, DevOutcomeLog.created_at >= since
    )
    if project_id is not None:
        stmt = stmt.where(DevOutcomeLog.project_id == uuid.UUID(str(project_id)))
    rows = (
        (await session.execute(stmt.order_by(DevOutcomeLog.created_at.desc()).limit(limit)))
        .scalars()
        .all()
    )
    items = [_row_dict(r) for r in rows]
    return {
        "days": days,
        "project_id": project_id,
        "summary": summarize(items),
        "outcomes": items,
    }

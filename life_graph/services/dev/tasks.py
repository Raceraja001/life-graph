"""Dev tasks — "do X in project Y", submitted from the dashboard.

Each task is an ``AgentTask`` row (``properties.kind == "dev_task"``) run in
the background through :meth:`TaskDispatcher.dispatch_task`: isolated
worktree, sandboxed verification, landing on an ``lg/task-*`` branch, and the
``driver_pr`` / ``driver_merge`` approvals that follow. The row is what the
dashboard polls; the approvals carry the PR and merge state.

Runs happen in the dev-task runner (services/dev/runner.py), never the ARQ
worker: a dispatch plus one bounce can outlast the worker's job timeout, whose
automatic retry would re-run a coding agent. The runner lives in whichever
process holds the runner lock: the API (``dev_task_runner_mode=api``) or a
dedicated ``python -m life_graph.workers.dev_runner`` process (``worker``), in
which case API restarts no longer interrupt agent runs. A runner restart still
abandons what it was running; :func:`fail_interrupted` recovers those rows at
startup instead of leaving them "running" forever (which would also hold a
WIP slot).
"""

from __future__ import annotations

import hashlib
import logging
import re
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Any

from sqlalchemy import Integer, and_, func, or_, select, text

from life_graph.autonomy.approvals.durable_store import StoreUnavailableError
from life_graph.autonomy.kill_switch import autonomy_stopped, revoke_live_capabilities
from life_graph.config import settings
from life_graph.drivers.dispatch_stats import MAX_WIP_PER_PROJECT, MAX_WIP_PER_TENANT
from life_graph.drivers.errors import ClaudePausedError
from life_graph.drivers.execution_guard import recover_interrupted_dispatch
from life_graph.models.db import AgentTask, Approval, VerificationRun
from life_graph.services.dev import (
    conflict_rows,
    hands_free,
    kept_diff,
    landing_hold,
    model_health,
    outcome_log,
    review_notices,
    task_events,
)
from life_graph.services.dev.ui_mockup import view as ui_mockup_view
from life_graph.services.notifications.decision_hash import diff_hash as _diff_hash

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import (
        AsyncConnection,
        AsyncEngine,
        AsyncSession,
        async_sessionmaker,
    )

logger = logging.getLogger(__name__)

KIND = "dev_task"
AGENT_NAME = "dev_task"
QUEUE_MODE = "queue"
# A task in one of these is still to run; the same instruction for the same
# project again is a duplicate, not a second job. (A script that re-posted
# its backlog on every run queued 979 copies on 2026-10-19.) A parked task
# (waiting for a plan limit to reset, Phase 3b part 2) is still to run.
OPEN_STATUSES = ("queued", "running", "parked")
#: A recurring job's run is "already there" only while its task is still to run
#: or running (create_dev_task ``recurring_job_id``).
RECURRING_ACTIVE_STATUSES = ("queued", "running")
PARKED = "parked"
# The stage of a code task that finished normally and changed nothing because,
# in its own words, nothing needed changing (drivers/dispatcher.NO_CHANGES_OUTCOME):
# status "completed", error null, the agent's message as the output.
NO_CHANGES = "no_changes"
# The stage of a failed task the owner dismissed (dismiss_task): acknowledged,
# no longer waiting for anyone. Recorded in ``properties["dismissed"]``.
DISMISSED = "dismissed"
# What the owner may dismiss: a finished task stuck in one of these stages.
DISMISSABLE_STATUSES = frozenset({"completed", "failed"})
# pr_rejected: a failed task whose PR approval was already rejected by a
# decision -- nothing is left to decide, so the owner (or a delegate) may
# acknowledge it and it leaves the night shift's failed list.
# landed: a verified branch with no PR approval filed (e.g. its change reached
# main another way); dismissing only acknowledges it -- nothing is reverted.
DISMISSABLE_STAGES = frozenset({"needs_review", "failed", "pr_rejected", "landed"})
# A task parks at most this many times; the next rate limit fails it as before.
MAX_PARKS_PER_TASK = 5
# A task goes back to the queue for a refused Claude login at most this many times.
MAX_CLAUDE_WAITS = 5


def instruction_key(instruction: str) -> str:
    """A short key for "the same instruction": whitespace and case folded."""
    folded = " ".join(instruction.split()).lower()
    return hashlib.sha256(folded.encode()).hexdigest()[:16]


# ── The unattended duplicate guard (2026-11-29) ────────────────
#
# About 15 of the night's tasks were duplicates: the same work queued again by
# the night shift, an intake source or a schedule while an earlier copy was
# still open, waiting for its PR, or had just failed. Work nobody asked for
# right now is skipped when its normalised instruction, or its project and
# normalised title, match a task that is still open or awaiting its PR, or
# that failed or was rejected in the last DUPLICATE_WINDOW. Owner-started
# tasks are never guarded (create_dev_task(skip_recent_duplicates=False)).
DUPLICATE_WINDOW = timedelta(days=7)
#: Stages that block a new copy whatever their age: still to run or running,
#: or waiting for the owner (services/night_shift.WAITING, plus an open PR).
GUARD_OPEN_STAGES = frozenset(
    {
        "queued",
        "running",
        PARKED,
        "awaiting_pr",
        "pr_open",
        "awaiting_merge",
        "needs_review",
        "landed",
    }
)
#: Stages that block a new copy for DUPLICATE_WINDOW: failed (status failed, or
#: its checks failed twice: needs_review), dismissed, or its PR rejected/closed.
GUARD_BAD_STAGES = frozenset({"failed", "needs_review", "dismissed", "pr_rejected", "closed"})
_GUARD_CANDIDATES = 25
_NORM_DROP = re.compile(r"[`'\"“”‘’*]+")
_NORM_SPLIT = re.compile(r"[^\w/.-]+")


def normalise_text(text: str | None) -> str:
    """Lower case, quotes and markdown marks dropped, punctuation and whitespace
    collapsed: "Write tests for `f`." and "write tests for f" are the same."""
    folded = _NORM_DROP.sub("", (text or "").lower())
    words = [w.strip(".-") for w in _NORM_SPLIT.split(folded)]
    return " ".join(w for w in words if w)


def normalised_key(text: str | None) -> str:
    """A short key over :func:`normalise_text` ("" for empty text)."""
    norm = normalise_text(text)
    return hashlib.sha256(norm.encode()).hexdigest()[:16] if norm else ""


def task_title(instruction: str) -> str:
    """A task's title: the first line of its instruction (what create_dev_task stores)."""
    return instruction.strip().splitlines()[0][:200] if instruction.strip() else "Dev task"


def duplicate_reason(task: AgentTask, stage: str, now: datetime) -> str | None:
    """Why *task* (same normalised instruction or title) blocks a new copy, or None."""
    short = str(task.id)[:8]
    if task.status in OPEN_STATUSES or stage in GUARD_OPEN_STAGES:
        label = {
            "awaiting_pr": "waiting for its PR approval",
            "awaiting_merge": "waiting for its merge approval",
            "pr_open": "open as a PR",
            "needs_review": "waiting for review",
        }.get(stage, stage)
        return f"duplicate of task {short}, still {label}"
    created = task.created_at
    if created is not None and created.tzinfo is None:
        created = created.replace(tzinfo=UTC)
    recent = created is None or now - created <= DUPLICATE_WINDOW
    bad = task.status == "failed" or stage in GUARD_BAD_STAGES
    if recent and bad:
        what = {
            "pr_rejected": "had its PR rejected",
            "closed": "had its PR closed",
            "dismissed": "failed and was dismissed",
            "needs_review": "failed its checks twice",
        }.get(stage, "failed")
        day = created.date().isoformat() if created is not None else "recently"
        days = DUPLICATE_WINDOW.days
        return f"duplicate of task {short}, which {what} on {day} (within {days} days)"
    return None


async def _recent_duplicate(
    session: AsyncSession,
    tenant_id: str,
    project_id: uuid.UUID,
    keys: tuple[str, str, str],
) -> tuple[AgentTask, str] | None:
    """The newest task matching one of *keys* (plain instruction key, normalised
    instruction key, normalised title key) that blocks a new copy."""
    plain, norm, title = keys
    matches = [AgentTask.properties["instruction_key"].astext == plain]
    if norm:
        matches.append(AgentTask.properties["norm_instruction_key"].astext == norm)
    if title:
        matches.append(AgentTask.properties["norm_title_key"].astext == title)
    rows = list(
        (
            await session.execute(
                select(AgentTask)
                .where(
                    AgentTask.tenant_id == tenant_id,
                    AgentTask.project_id == project_id,
                    _kind_filter(),
                    or_(*matches),
                )
                .order_by(AgentTask.created_at.desc())
                .limit(_GUARD_CANDIDATES)
            )
        )
        .scalars()
        .all()
    )
    if not rows:
        return None
    approvals = await _approvals_by_task(session, tenant_id, [str(r.id) for r in rows])
    now = datetime.now(UTC)
    for row in rows:
        reason = duplicate_reason(row, _stage(row, approvals.get(str(row.id), [])), now)
        if reason:
            return row, reason
    return None


def _kind_filter():
    return AgentTask.properties["kind"].astext == KIND


def build_checkpoint(
    task: AgentTask,
    *,
    stage: str,
    completed_steps: list[str] | None = None,
    artifacts: list[str] | None = None,
    resume_instructions: str | None = None,
) -> dict[str, Any]:
    """Build a durable task checkpoint for restart/resume continuity (P3 §3.14)."""
    props = dict(task.properties or {})
    existing = dict(props.get("checkpoint") or {})
    instr = str(props.get("instruction") or getattr(task, "title", "") or "")
    idem = existing.get("idempotency_key") or f"{task.id}:{instruction_key(instr)}"
    return {
        "idempotency_key": idem,
        "checkpoint_at": datetime.now(UTC).isoformat(),
        "stage": stage,
        "completed_steps": list(
            completed_steps
            if completed_steps is not None
            else existing.get("completed_steps") or []
        ),
        "artifacts": list(artifacts if artifacts is not None else existing.get("artifacts") or []),
        "interrupt_requeues": int(props.get("interrupt_requeues") or 0),
        "resume_instructions": resume_instructions
        or existing.get("resume_instructions")
        or "Recheck preconditions before resuming.",
    }


def can_safely_resume(task: AgentTask, *, precondition_ok: bool = True) -> tuple[bool, str]:
    """Recheck preconditions before resuming an interrupted task (P3 §3.14)."""
    if not precondition_ok:
        return False, "precondition_failed"
    if getattr(task, "status", None) not in ("queued", "running"):
        return False, f"invalid_status:{getattr(task, 'status', None)}"
    return True, "ok"


def _history(task: AgentTask, status: str, note: str | None = None) -> list:
    entry = {"status": status, "at": datetime.now(UTC).isoformat()}
    if note:
        entry["note"] = note[:500]
    return [*(task.status_history or []), entry]


async def create_dev_task(
    session_factory: async_sessionmaker[AsyncSession],
    tenant_id: str,
    *,
    instruction: str,
    project: dict[str, Any],
    persona_name: str,
    task_type: str = "code_change",
    start: bool = True,
    properties: dict[str, Any] | None = None,
    spec_first: bool = False,
    verify_chain: list[str] | None = None,
    timeout_seconds: int | None = None,
    depends_on: list[str] | None = None,
    dedupe_scope: str | None = None,
    skip_recent_duplicates: bool = False,
    recurring_job_id: str | None = None,
) -> dict[str, Any]:
    """Record a dev task and hand it to the dev-task runner.

    Every task goes through the runner's queue (``properties.run_mode ==
    "queue"``): the runner — services/dev/runner.py, in the process holding
    the runner lock — is the only thing that executes dev tasks. ``start=True``
    marks it ``start_now`` (claimed ahead of unattended work, no GPU routing,
    not budget-gated: someone asked for it) and wakes the runner. It used to be
    an ``asyncio.create_task`` in whichever API process got the request, which
    bypassed the lock, the concurrency limits and cancellation.
    ``start=False`` leaves it for its turn (nightly suggestions, plan tasks).

    ``depends_on`` (Phase 4b, services/dev/dependencies.py): dev-task ids of
    this tenant; the task is held in the queue until each of them finished,
    and cancelled if one fails. Unknown ids or a cycle raise
    :class:`~life_graph.services.dev.dependencies.DependencyError` (nothing is
    created). ``dedupe_scope`` makes the duplicate check per scope (an arena
    races the same instruction several times on purpose).

    ``skip_recent_duplicates`` (unattended work only: the night shift, intake,
    schedules): also skip the task when its normalised instruction, or its
    normalised title in this project, matches a task still open or waiting
    for its PR, or one that failed or was rejected in the last
    :data:`DUPLICATE_WINDOW`. Nothing is created; the result is the matching
    task with ``duplicate_of``, ``skipped: True`` and ``skip_reason``.

    ``recurring_job_id`` (a scheduled recurring job's run, 2026-12-04): the job
    repeats on purpose, so neither the recent-duplicate guard nor an open task of
    another origin with the same instruction holds it back. Only a task of *that
    same schedule* still queued or running counts as "already there" (the
    scheduler's own overlap check refuses that run before it gets here).
    ``skip_recent_duplicates`` is ignored for it.
    """
    from life_graph.services.dev import dependencies

    if recurring_job_id:
        skip_recent_duplicates = False

    task_id = uuid.uuid4()
    title = task_title(instruction)
    key = instruction_key(f"{dedupe_scope}\n{instruction}" if dedupe_scope else instruction)
    norm_key = "" if dedupe_scope else normalised_key(instruction)
    title_key = "" if dedupe_scope else normalised_key(title)
    async with session_factory() as session:
        held = await dependencies.validate_dependencies(
            session, tenant_id, depends_on, new_id=str(task_id)
        )
        # Two identical requests at the same moment both passed the duplicate
        # check before either row existed (audit L12). Serialise them on the
        # dedupe key until this transaction ends: the second then sees the
        # first. Released on commit, or on the rollback when the session closes.
        await session.execute(
            select(
                func.pg_advisory_xact_lock(
                    func.hashtextextended(f"{KIND}:{tenant_id}:{project['id']}:{key}", 0)
                )
            )
        )
        existing = (
            await session.execute(
                select(AgentTask)
                .where(
                    AgentTask.tenant_id == tenant_id,
                    AgentTask.project_id == uuid.UUID(project["id"]),
                    _kind_filter(),
                    AgentTask.properties["instruction_key"].astext == key,
                    *(
                        (
                            AgentTask.status.in_(RECURRING_ACTIVE_STATUSES),
                            AgentTask.properties["automation"]["job_id"].astext
                            == str(recurring_job_id),
                        )
                        if recurring_job_id
                        else (AgentTask.status.in_(OPEN_STATUSES),)
                    ),
                )
                .order_by(AgentTask.created_at.desc())
                .limit(1)
            )
        ).scalar_one_or_none()
        if existing is not None:
            logger.info(
                "Dev task not created: %s already %s with the same instruction",
                existing.id,
                existing.status,
            )
            data = serialize(existing, [])
            data["duplicate_of"] = str(existing.id)
            return data
        if skip_recent_duplicates:
            found = await _recent_duplicate(
                session, tenant_id, uuid.UUID(project["id"]), (key, norm_key, title_key)
            )
            if found is not None:
                dup, reason = found
                logger.info(
                    "Dev task skipped (%s, %s): %s",
                    (properties or {}).get("origin", "unattended"),
                    project.get("name"),
                    reason,
                )
                data = serialize(dup, [])
                data.update(duplicate_of=str(dup.id), skipped=True, skip_reason=reason)
                return data
        task = AgentTask(
            id=task_id,
            tenant_id=tenant_id,
            agent_name=AGENT_NAME,
            task_name=title,
            title=title,
            instructions=instruction,
            task_type=task_type,
            assigned_agent=persona_name,
            project_id=uuid.UUID(project["id"]),
            status="queued",
            input={"instruction": instruction, "persona": persona_name, "project": project["name"]},
            properties={
                **(properties or {}),
                "kind": KIND,
                "instruction_key": key,
                **({"norm_instruction_key": norm_key} if norm_key else {}),
                **({"norm_title_key": title_key} if title_key else {}),
                "project_name": project["name"],
                "run_mode": QUEUE_MODE,
                **({"start_now": True} if start else {}),
                # A task started now was asked for by someone, so the Governor
                # never blocks it; kept so a re-queue after a restart runs it
                # the same way.
                "interactive": start,
                # What the runner needs to run it as asked (a queued plan is
                # still a plan).
                "spec_first": spec_first,
                "verify_chain": list(verify_chain or []),
                **({"timeout_seconds": int(timeout_seconds)} if timeout_seconds else {}),
                **(dependencies.hold_properties(held) if held else {}),
            },
            tags=[KIND],
            status_history=[{"status": "queued", "at": datetime.now(UTC).isoformat()}],
        )
        session.add(task)
        await session.commit()
        await session.refresh(task)
        data = serialize(task, [])

    if start:
        from life_graph.services.dev.runner import notify_runner

        await notify_runner()
    return data


def final_status(result: Any) -> str:
    """The row status a finished dispatch's ``DriverResult`` maps to.

    ``completed`` for a success and for "no changes needed" (Step 4c,
    2026-11-28: the run finished normally and said nothing needed changing --
    no error, shown as stage ``no_changes``); ``parked`` for the owner's
    wait_for_reset; ``failed`` for everything else.
    """
    metadata = result.metadata or {}
    # The same test as drivers/dispatcher.is_no_changes (an error always wins).
    if result.success or (not result.error and metadata.get("outcome") == NO_CHANGES):
        return "completed"
    if metadata.get("park"):
        return PARKED  # the owner's wait_for_reset: back once the limit resets
    return "failed"


async def _run(
    session_factory: async_sessionmaker[AsyncSession],
    tenant_id: str,
    task_id: str,
    instruction: str,
    project_id: str,
    persona_name: str,
    task_type: str,
    interactive: bool = True,
    spec_first: bool = False,
    verify_chain: list[str] | None = None,
) -> None:
    from life_graph.core.events import event_bus
    from life_graph.core.tenant import set_tenant_context
    from life_graph.drivers.dispatcher import TaskDispatcher

    set_tenant_context(tenant_id)
    pk = uuid.UUID(task_id)
    async with session_factory() as session:
        # Row-locked: request_cancel's JSONB merge waits for this write instead
        # of being overwritten by it.
        task = await session.get(AgentTask, pk, with_for_update=True)
        task.status = "running"
        task.started_at = datetime.now(UTC)
        task.status_history = _history(task, "running")
        # Read from the row, not passed in: a fanned-out plan task usually
        # reaches here via run_queue(), which only has the row to go on.
        acceptance_tests = list((task.properties or {}).get("acceptance_tests") or []) or None
        props = dict(task.properties or {})
        timeout_seconds = props.get("timeout_seconds")
        # Recovery asked for a land-only resume (fail_interrupted): read the
        # point to resume from before the trail is set aside below. Popped, so
        # a second interruption never loops on it.
        resume = props.pop("resume_action", None)
        resume_point = (
            _resume_point(props.get("checkpoints"))
            # A skills-benchmark run never lands, so it never resumes a landing.
            if resume == "land_only" and not props.get("skill_bench")
            else None
        )
        # continue_task (services/dev/continuation.py) queued this run: resume
        # the task's own session in its kept worktree instead of dispatching.
        continue_request = props.pop("continue_request", None)
        continuation = dict(props.get("continuation") or {}) if continue_request else None
        # A clash fix of this task's open PR (services/dev/conflict_fix.py). Not
        # popped: a restart must find it, or it would run the task again.
        conflict_request = conflict_rows.pending(task)
        # Phase 4b: a team task starts from earlier workers' hand-offs; a team
        # worker hands off on its branch; an arena racer is pinned.
        phase4b = await _phase4b_options(session, task)
        # A previous attempt's stage trail must not decide this attempt's
        # recovery: if this run crashed before its first checkpoint flush,
        # the old "finished, failed" trail would mark it failed unrun.
        if props.get("checkpoints"):
            props["previous_checkpoints"] = props.pop("checkpoints")
        # An infra retry (drivers/run_health._decide_infra_retry) runs on the
        # driver that failed for infra, once; a pin the task already has wins.
        retry_driver = props.pop("infra_retry_driver", None)
        if retry_driver and not phase4b.get("driver_pin"):
            phase4b["driver_pin"] = str(retry_driver)
        task.properties = props
        await session.commit()

    status, error, result_data = "failed", None, {}
    dispatcher = TaskDispatcher(session_factory=session_factory, event_bus=event_bus)
    try:
        result = None
        if props.get("site"):
            # A website's step (services/dev/site): its own folder, checks and next step.
            from life_graph.services.dev.site import steps as site_steps

            result = await site_steps.run(
                tenant_id, task_id, props["site"],
                int(timeout_seconds or settings.site_flow_timeout_seconds),
            )  # fmt: skip
        elif continue_request is not None:
            async with session_factory() as session:
                result = await dispatcher.continue_dispatch(
                    tenant_id=tenant_id,
                    task_id=task_id,
                    instruction=instruction,
                    task_type=task_type,
                    project_id=project_id,
                    persona_name=persona_name,
                    session=session,
                    saved=continuation or {},
                    feedback=str(continue_request.get("feedback") or ""),
                    reason=continue_request.get("reason"),
                    acceptance_tests=acceptance_tests,
                    timeout_seconds=timeout_seconds,
                )
                await session.commit()
        elif conflict_request is not None:
            async with session_factory() as session:
                result = await dispatcher.conflict_dispatch(
                    tenant_id=tenant_id,
                    task_id=task_id,
                    instruction=instruction,
                    task_type=task_type,
                    project_id=project_id,
                    persona_name=persona_name,
                    session=session,
                    request=conflict_request,
                    verify_chain=verify_chain,
                    acceptance_tests=acceptance_tests,
                    timeout_seconds=timeout_seconds,
                )
                await session.commit()
        elif resume_point is not None:
            # Verified (or landed) before the restart: finish from there, with
            # no second agent run, when the kept worktree/branch allows it.
            try:
                async with session_factory() as session:
                    result = await dispatcher.resume_landing(
                        tenant_id=tenant_id,
                        task_id=task_id,
                        instruction=instruction,
                        task_type=task_type,
                        project_id=project_id,
                        persona_name=persona_name,
                        session=session,
                        saved=resume_point,
                    )
                    await session.commit()
            except Exception:
                logger.warning("Resume of task %s failed; running it again", task_id, exc_info=True)
                result = None
            if result is None and resume_point.get("landed_branch"):
                # Already on a branch and nothing more could be done from
                # here: never re-run the agent for work that already landed.
                result = _already_landed_result(resume_point)
        if result is None:
            async with session_factory() as session:
                result = await dispatcher.dispatch_task(
                    tenant_id=tenant_id,
                    task_id=task_id,
                    instruction=instruction,
                    task_type=task_type,
                    project_id=project_id,
                    session=session,
                    persona_name=persona_name,
                    # A dashboard task is user-started, so the Governor must not
                    # block it; queued (unattended) work is subject to the budget
                    # like any other autonomous dispatch.
                    interactive=interactive,
                    isolate_workdir=True,
                    spec_first=spec_first,
                    verify_chain=verify_chain,
                    acceptance_tests=acceptance_tests,
                    timeout_seconds=timeout_seconds,
                    **phase4b,
                )
                await session.commit()
        status = final_status(result)
        error = result.error
        result_data = {
            "success": result.success,
            "output": (result.output or "")[:8000],
            "cost_usd": result.cost_usd,
            "duration_ms": result.duration_ms,
            "metadata": result.metadata or {},
        }
    except ClaudePausedError as exc:
        if await _wait_for_claude(session_factory, pk, str(exc), continue_request):
            return
        error = f"{exc} (waited {MAX_CLAUDE_WAITS} times already; not waiting again)"
    except Exception as exc:  # DispatchError (WIP, no driver) or a crash
        logger.warning("Dev task %s failed to dispatch: %s", task_id, exc, exc_info=True)
        error = str(exc)[:2000]

    if conflict_request is not None:
        await conflict_rows.finish(
            session_factory, pk, error, result_data, models_exhausted=_models_exhausted(error)
        )
        try:
            async with session_factory() as session:
                await dispatcher.land_alone(session, tenant_id, task_id)
        except Exception:  # its "Update PR" approval is still there for the owner
            logger.warning("Task %s: clash fix not landed alone", task_id, exc_info=True)
        return

    # Every event of the run is written BEFORE the row says it is over: a
    # viewer that sees a terminal status stops reading, so anything still
    # queued after that would never be shown.
    park: dict | None = None
    if status == PARKED:
        async with session_factory() as session:
            task = await session.get(AgentTask, pk)
            parks = int((task.properties or {}).get("parks") or 0) + 1
        park = dict((result_data.get("metadata") or {}).get("park") or {})
        if parks > MAX_PARKS_PER_TASK:
            status = "failed"
            error = f"{error} (parked {MAX_PARKS_PER_TASK} times already; not parking again)"
            park = None
        else:
            park.update({"parked_at": datetime.now(UTC).isoformat(), "count": parks})
    task_events.emit(
        tenant_id, task_id, "status", status,
        data={"error": (error or "")[:500], **({"park": park} if park else {})}
        if error else None,
    )  # fmt: skip
    await task_events.flush()
    async with session_factory() as session:
        task = await session.get(AgentTask, pk)
        task.status = status
        task.error = error
        task.result = result_data
        props = {k: v for k, v in (task.properties or {}).items() if k != "park"}
        if park is not None:
            props["park"] = park
            props["parks"] = park["count"]
            if park.get("infra"):
                props["infra_retries"] = int(props.get("infra_retries") or 0) + 1
            task.completed_at = None
            note = (
                f"{error} -- waiting for the owner's answer"
                if park.get("awaits_answer")
                else f"{error} -- resumes at {park.get('resume_at')}"
            )
        else:
            task.completed_at = datetime.now(UTC)
            note = error
        task.properties = props
        task.status_history = _history(task, status, note)
        await session.commit()
    if park is not None:
        await _emit_bus(
            "TASK_PARKED",
            {"tenant_id": tenant_id, "task_id": task_id, "resume_at": park.get("resume_at"),
             "reason": park.get("reason")},
        )  # fmt: skip


async def _wait_for_claude(
    session_factory: async_sessionmaker[AsyncSession],
    pk: uuid.UUID,
    why: str,
    continue_request: dict | None,
) -> bool:
    """Put a task Claude could not run back on the queue (``properties.claude_waits``).

    :func:`claim_next_queued` skips it while Claude is paused
    (services/dev/model_health.py). False once it waited MAX_CLAUDE_WAITS times.
    """
    async with session_factory() as session:
        task = await session.get(AgentTask, pk, with_for_update=True)
        props = dict(task.properties or {})
        waits = int(props.get("claude_waits") or 0) + 1
        if waits > MAX_CLAUDE_WAITS:
            return False
        now = datetime.now(UTC).isoformat()
        props["claude_waits"] = waits
        props["waiting"] = {"reason": "Claude's login is refused; runs when it works", "since": now}
        if continue_request is not None:
            props["continue_request"] = continue_request
        task.properties = props
        task.status = "queued"
        task.error = None
        task.started_at = None
        task.completed_at = None
        task.status_history = _history(task, "queued", why)
        tenant_id = task.tenant_id
        await session.commit()
    task_events.emit(tenant_id, str(pk), "status", "queued", data={"waiting": why}, source="runner")
    return True


async def _phase4b_options(session: AsyncSession, task: AgentTask) -> dict[str, Any]:
    """The dispatch options a team task or an arena racer runs with ({} otherwise).

    ``seed_from`` names the team tasks whose hand-offs this one starts from,
    read now (they finished before this task was released): a worker commits
    them as its starting point, the integration task keeps them uncommitted.
    """
    props = task.properties or {}
    out: dict[str, Any] = {}
    role = props.get("team_role")
    if role == "worker":
        out["handoff"] = "branch"
    seed_from = [str(t) for t in props.get("seed_from") or []]
    if role and seed_from:
        rows = (
            (
                await session.execute(
                    select(AgentTask).where(
                        AgentTask.tenant_id == task.tenant_id,
                        _kind_filter(),
                        AgentTask.id.in_([uuid.UUID(t) for t in seed_from]),
                    )
                )
            )
            .scalars()
            .all()
        )
        by_id = {str(r.id): r for r in rows}
        handoffs = []
        for tid in seed_from:  # plan order
            row = by_id.get(tid)
            handoff = (((row.result or {}).get("metadata") or {}).get("handoff")) if row else None
            handoffs.append(
                handoff if isinstance(handoff, dict) else {"task_id": tid, "branch": "(none)"}
            )
        out["seed"] = {"handoffs": handoffs, "commit": role == "worker"}
    if props.get("driver_pin"):
        out["driver_pin"] = str(props["driver_pin"])
    if props.get("account_pin"):
        out["account_pin"] = str(props["account_pin"])
    if props.get("arena_id"):
        out["hold_auto"] = True
    if isinstance(props.get("skill_bench"), dict):
        out["skill_bench"] = dict(props["skill_bench"])
    return out


async def _emit_bus(name: str, payload: dict[str, Any]) -> None:
    """Fire an EventBus event (best-effort: a dev task never fails on it)."""
    from life_graph.core.events import EventType, event_bus

    try:
        await event_bus.emit(getattr(EventType, name), payload, source="dev_tasks")
    except Exception:
        logger.debug("Could not emit %s", name, exc_info=True)


def _resume_point(trail: dict | None) -> dict | None:
    """What a land-only resume needs, read from a persisted stage trail.

    The dispatcher stores it on a *passing* ``verifier_completed`` checkpoint
    (worktree, origin, diff hash, driver, checks, the agent's summary) and the
    branch on ``landed``. None when the trail carries no such point (older
    runs, or a run that never verified).
    """
    if not isinstance(trail, dict):
        return None
    point: dict = {}
    for cp in trail.get("checkpoints") or []:
        if not isinstance(cp, dict) or not cp.get("ok"):
            continue
        meta = cp.get("metadata") or {}
        if cp.get("stage") == "verifier_completed" and isinstance(meta.get("resume"), dict):
            point.update(meta["resume"])
        if cp.get("stage") == "landed" and meta.get("branch"):
            point["landed_branch"] = meta["branch"]
    return point or None


def _already_landed_result(point: dict):
    from life_graph.drivers.base import DriverResult

    return DriverResult(
        success=True,
        output=str(point.get("output") or "")[:8000],
        metadata={
            "landed_branch": point.get("landed_branch"),
            "resumed": "already_landed",
        },
    )


def _not_incident():
    """Rows tagged ``properties.incident`` are kept as a record but left out of
    the list and the stats: the 978 duplicates a re-run script queued on
    2026-10-19 (all cancelled) would otherwise be most of what both show."""
    return AgentTask.properties["incident"].astext.is_(None)


async def list_dev_tasks(session: AsyncSession, tenant_id: str, limit: int = 50) -> list[dict]:
    rows = (
        (
            await session.execute(
                select(AgentTask)
                .where(AgentTask.tenant_id == tenant_id, _kind_filter(), _not_incident())
                .order_by(AgentTask.created_at.desc())
                .limit(limit)
            )
        )
        .scalars()
        .all()
    )
    approvals = await _approvals_by_task(session, tenant_id, [str(r.id) for r in rows])
    return [serialize(r, approvals.get(str(r.id), [])) for r in rows]


async def dev_task_stats(session: AsyncSession, tenant_id: str, limit: int = 2000) -> list[dict]:
    """Per (persona, project) merge rate and timing, aggregated from the same
    dev_task rows and the same :func:`_stage` logic the dashboard renders —
    so this always agrees with what ``/drivers`` shows, not a separate,
    driftable approximation of it. Answers "is this actually working" at a
    glance instead of scrolling task-by-task or reading logs.
    """
    tasks = await list_dev_tasks(session, tenant_id, limit=limit)
    groups: dict[tuple[str, str | None], list[dict]] = {}
    for t in tasks:
        groups.setdefault((t["persona"] or "?", t["project_id"]), []).append(t)

    out = []
    for (persona, project_id), rows in groups.items():
        in_flight = sum(1 for r in rows if r["stage"] in ("queued", "running"))
        merged = sum(1 for r in rows if r["stage"] == "merged")
        needs_review = sum(1 for r in rows if r["stage"] == "needs_review")
        settled = len(rows) - in_flight
        durations = [r["duration_ms"] for r in rows if r["duration_ms"] is not None]
        costs = [r["cost_usd"] for r in rows if r["cost_usd"] is not None]
        out.append(
            {
                "persona": persona,
                "project_id": project_id,
                "project_name": rows[0]["project_name"],
                "total": len(rows),
                "merged": merged,
                "needs_review": needs_review,
                "in_flight": in_flight,
                "merge_rate": round(merged / settled, 3) if settled else None,
                "avg_duration_ms": round(sum(durations) / len(durations)) if durations else None,
                "avg_cost_usd": round(sum(costs) / len(costs), 4) if costs else None,
            }
        )
    out.sort(key=lambda r: -r["total"])
    return out


async def auto_merge_status(session: AsyncSession, tenant_id: str) -> list[dict[str, Any]]:
    """For every (persona, project) pair with dev-task history: the exact
    trust-gate numbers auto_open_pr/auto_merge actually check.

    "Why isn't this auto-merging" used to mean hand-running /tasks/stats
    against a curl command and holding 80% in your head — this answers it
    directly: merge_rate, established, the threshold, whether the project
    opted in, and whether the gate is actually being met right now.

    Keyed on the persona's *driver* (dispatch_task and
    services.dev_outcomes.track_record both key trust by driver name, e.g.
    "local" or "claude_code" — not by persona name), resolved from each
    persona's static config. A persona pinned to "auto" driver selection has
    no single driver to report a track record for and is skipped — its
    trust is decided fresh per dispatch by the driver-selection cascade, not
    something a snapshot like this can summarize honestly.
    """
    from life_graph.drivers.dispatcher import AUTO_PR_MERGE_RATE
    from life_graph.kernel.personas import PersonaService
    from life_graph.kernel.project_registry import ProjectRegistry
    from life_graph.services.dev.outcomes import track_record
    from life_graph.storage.database import async_session

    stats = await dev_task_stats(session, tenant_id)
    personas, _ = await PersonaService(session_factory=async_session).list_all(
        tenant_id, include_inactive=True
    )
    driver_by_persona = {p["name"]: p["driver"] for p in personas}
    registry = ProjectRegistry(session_factory=async_session)

    project_cache: dict[str, dict[str, Any] | None] = {}
    out = []
    for row in stats:
        driver = driver_by_persona.get(row["persona"])
        if not driver or driver == "auto":
            continue
        project_id = row["project_id"]
        if project_id not in project_cache:
            project_cache[project_id] = (
                await registry.get_by_id(tenant_id, project_id) if project_id else None
            )
        meta = (project_cache[project_id] or {}).get("scan_metadata") or {}
        record = await track_record(session, tenant_id, driver, project_id)
        out.append(
            {
                "persona": row["persona"],
                "driver": driver,
                "project_id": project_id,
                "project_name": row["project_name"],
                "merged": record["merged"],
                "failed": record["failed"],
                "total": record["total"],
                "merge_rate": record["merge_rate"],
                "established": record["established"],
                "threshold": AUTO_PR_MERGE_RATE,
                "auto_open_pr": bool(meta.get("auto_open_pr")),
                "auto_merge": bool(meta.get("auto_merge")),
                "hands_free": hands_free.on(project_id),
                "earning_auto_merge": bool(
                    record["established"] and (record["merge_rate"] or 0) >= AUTO_PR_MERGE_RATE
                ),
            }
        )
    out.sort(key=lambda r: -r["total"])
    return out


_AUDIT_MANIFEST_CANDIDATES = (
    "uv.lock",
    "pyproject.toml",
    "requirements-dev.txt",
    "requirements.txt",
)


def _pip_audit_declared(project_path: str) -> tuple[bool, str | None]:
    """Whether *project_path* declares pip-audit as a dependency anywhere
    ``no_vulnerable_deps_in_diff`` would look for it.

    A static file read, not a live check: actually building the project's
    sandbox venv (services.sandbox.prepare_env) to find out for certain
    means docker and real time, which is too expensive to spend on every
    registered project just to answer "is this configured yet". This
    answers the same question a human skimming the manifest would, which
    is what a dashboard glance needs.
    """
    from life_graph.tools._guards import ToolDeniedError, resolve_in_roots

    try:
        root = resolve_in_roots(project_path, tool_name="dependency audit readiness")
    except ToolDeniedError:
        return False, None
    for name in _AUDIT_MANIFEST_CANDIDATES:
        candidate = root / name
        try:
            if not candidate.is_file():
                continue
            text = candidate.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if "pip-audit" in text or "pip_audit" in text:
            return True, name
    return False, None


async def dependency_audit_readiness(tenant_id: str) -> list[dict[str, Any]]:
    """For every active project: can no_vulnerable_deps_in_diff actually run
    for it, or would a dependency-manifest change there silently escalate to
    needs_human instead of being checked?

    The verifier itself already reports this correctly per-task (inconclusive,
    never a silent pass) — this answers it proactively, before anyone
    dispatches a task that touches a manifest and finds out the hard way.
    """
    from life_graph.kernel.project_registry import ProjectRegistry
    from life_graph.storage.database import async_session

    registry = ProjectRegistry(session_factory=async_session)
    projects, _ = await registry.list_all(tenant_id)

    out = []
    for p in projects:
        full = await registry.get_by_id(tenant_id, p["id"])
        path = (full or {}).get("path") or ""
        available, via = _pip_audit_declared(path) if path else (False, None)
        out.append(
            {
                "project_id": p["id"],
                "project_name": p["name"],
                "pip_audit_available": available,
                "checked_via": via,
            }
        )
    return out


async def get_dev_task(session: AsyncSession, tenant_id: str, task_id: str) -> dict | None:
    try:
        pk = uuid.UUID(task_id)
    except ValueError:
        return None
    task = await session.get(AgentTask, pk)
    if task is None or task.tenant_id != tenant_id or (task.properties or {}).get("kind") != KIND:
        return None
    approvals = await _approvals_by_task(session, tenant_id, [task_id])
    data = serialize(task, approvals.get(task_id, []))
    data["verification"] = await _verification_summary(session, tenant_id, pk)
    # The owner's review stages and the change's risk report, when this run
    # produced them (drivers/review_stages.py); null otherwise.
    props = task.properties or {}
    data["review_stages"] = props.get("review_stages")
    data["risk_report"] = props.get("risk_report")
    return data


async def _verification_summary(
    session: AsyncSession, tenant_id: str, task_id: uuid.UUID
) -> list[dict[str, Any]]:
    """Every verifier-chain run for this task, oldest attempt first.

    This is the detail behind a generic "Verification failed" error — which
    verifier failed and its evidence (stdout tail, returncode, ...) — kept
    out of list_dev_tasks/serialize() because it's one extra query per task
    and only ever useful once you're already looking at a single stalled or
    needs_human task, not scanning a list of them.
    """
    rows = (
        (
            await session.execute(
                select(VerificationRun)
                .where(VerificationRun.tenant_id == tenant_id, VerificationRun.task_id == task_id)
                .order_by(VerificationRun.attempt)
            )
        )
        .scalars()
        .all()
    )
    return [{"attempt": r.attempt, "passed": r.passed, "results": r.results} for r in rows]


async def _approvals_by_task(
    session: AsyncSession, tenant_id: str, task_ids: list[str]
) -> dict[str, list[Approval]]:
    if not task_ids:
        return {}
    rows = (
        (
            await session.execute(
                select(Approval).where(
                    Approval.tenant_id == tenant_id,
                    Approval.source_ref.in_(task_ids),
                )
            )
        )
        .scalars()
        .all()
    )
    out: dict[str, list[Approval]] = {}
    for a in rows:
        out.setdefault(a.source_ref, []).append(a)
    return out


def _created_key(approval: Approval) -> datetime:
    created = getattr(approval, "created_at", None)
    if created is None:
        return datetime.min.replace(tzinfo=UTC)
    return created if created.tzinfo else created.replace(tzinfo=UTC)


def _pr_outcome(pr: Approval | None, approvals: list[Approval]) -> str | None:
    """``merged`` | ``closed`` once the newest approval's pull request is settled.

    An update that never went out has no outcome of its own; its PR has one.
    """

    def url(appr: Approval) -> str | None:
        payload = appr.payload or {}
        return payload.get("pr_url") or (payload.get("continuation") or {}).get("pr_url")

    if pr is None:
        return None
    same = [pr, *(a for a in approvals if a.kind == "driver_pr" and url(pr) and url(a) == url(pr))]
    found = ((a.payload or {}).get("outcome") for a in same)
    return next((o for o in found if o in ("merged", "closed")), None)


def _stage(task: AgentTask, approvals: list[Approval]) -> str:
    """One word for where the task is in the pipeline, for the UI."""
    # Newest last: a continued task can have more than one approval per kind.
    by_kind = {a.kind: a for a in sorted(approvals, key=_created_key)}
    merge, pr = by_kind.get("driver_merge"), by_kind.get("driver_pr")
    outcome = _pr_outcome(pr, approvals)
    if outcome is not None:
        return outcome
    # An "Update PR" waiting for the owner replaces the merge decided before it.
    if (
        merge is not None
        and pr is not None
        and (merge.status, pr.status) == ("rejected", "pending")
        and _created_key(pr) > _created_key(merge)
    ):
        return "awaiting_pr"
    if merge is not None:
        return {"approved": "merged", "rejected": "pr_open"}.get(merge.status, "awaiting_merge")
    if pr is not None:
        if pr.status == "rejected" and (getattr(task, "properties", None) or {}).get("dismissed"):
            return DISMISSED  # rejected, then acknowledged (dismiss_task)
        return {"approved": "pr_open", "rejected": "pr_rejected"}.get(pr.status, "awaiting_pr")
    if task.status in ("queued", "running", PARKED):
        return task.status
    if (
        task.status == "completed"
        and (task.result or {}).get("metadata", {}).get("outcome") == NO_CHANGES
    ):
        return NO_CHANGES  # finished normally; the run said nothing needed changing
    if (getattr(task, "properties", None) or {}).get("dismissed"):
        return DISMISSED  # the owner acknowledged it (dismiss_task)
    if (task.result or {}).get("metadata", {}).get("landed_branch"):
        return "landed"  # verified branch, but no PR approval was filed
    if (task.result or {}).get("metadata", {}).get("needs_human") or any(
        a.status == "pending" for a in approvals
    ):
        return "needs_review"
    return task.status


def driver_of(task: AgentTask) -> str | None:
    """Which driver ran the task: recorded since 2026-10-13, inferred before.

    Older rows never stored it, but each driver leaves its own metadata:
    claude_code a CLI ``session_id``, local an orchestrator ``tool_calls`` count.
    A run that failed before leaving either (a timeout, a budget refusal) falls
    back to the driver its persona pins.
    """
    metadata = (task.result or {}).get("metadata") or {}
    if metadata.get("driver"):
        return str(metadata["driver"])
    if "session_id" in metadata or "num_turns" in metadata:
        return "claude_code"
    if "tool_calls" in metadata:
        return "local"
    return _pinned_driver(task.assigned_agent)


def _pinned_driver(persona: str | None) -> str | None:
    """The driver a built-in persona pins (code-fixer -> claude_code, ...)."""
    from life_graph.kernel.personas import _BUILTIN_PERSONAS

    for p in _BUILTIN_PERSONAS:
        if p["name"] == persona and p.get("driver") not in (None, "auto"):
            return str(p["driver"])
    return None


def _triage_view(record: Any) -> dict[str, Any] | None:
    """``properties.triage`` for the API: the verdict and evidence, not the test source."""
    if not isinstance(record, dict):
        return None
    view = {k: v for k, v in record.items() if k != "repro"}
    repro = record.get("repro")
    if isinstance(repro, dict):
        view["repro"] = {k: v for k, v in repro.items() if k != "content"}
    return view


def serialize(task: AgentTask, approvals: list[Approval]) -> dict[str, Any]:
    result = task.result or {}
    metadata = result.get("metadata") or {}
    props = task.properties or {}
    newest = {a.kind: a for a in sorted(approvals, key=_created_key)}  # one per round
    pr, merge = newest.get("driver_pr"), newest.get("driver_merge")
    return {
        "id": str(task.id),
        "title": task.title,
        "instruction": task.instructions,
        "task_type": task.task_type,
        "project_id": str(task.project_id) if task.project_id else None,
        "project_name": props.get("project_name"),
        "persona": task.assigned_agent,
        "driver": driver_of(task),
        "model": metadata.get("model"),
        "num_turns": metadata.get("num_turns"),
        "origin": props.get("origin", "dashboard"),
        "plan_task_id": props.get("plan_task_id"),
        "plan_task_index": props.get("plan_task_index"),
        "plan_task_count": props.get("plan_task_count"),
        "status": task.status,
        "stage": _stage(task, approvals),
        "error": task.error,
        "output": result.get("output"),
        "cost_usd": result.get("cost_usd"),
        "duration_ms": result.get("duration_ms"),
        "branch": metadata.get("landed_branch"),
        "spec": metadata.get("spec"),
        "conformance": (task.properties or {}).get("conformance"),
        "pr_url": (pr.payload or {}).get("pr_url") if pr else None,
        "merge_commit": (merge.payload or {}).get("merge_commit") if merge else None,
        "approvals": [
            {
                "id": str(a.id),
                "kind": a.kind,
                "status": a.status,
                "title": a.title,
                # The reviewer's reasoning: why it was approved or rejected.
                "note": a.resolution_note,
                "resolved_by": a.resolved_by,
                "resolved_at": a.resolved_at.isoformat() if a.resolved_at else None,
            }
            for a in approvals
        ],
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "started_at": task.started_at.isoformat() if task.started_at else None,
        "completed_at": task.completed_at.isoformat() if task.completed_at else None,
        # What the run was allowed and where it ran (Stage 4 runtime panel):
        # the execution boundary and the task runtime's audit record.
        "boundary": metadata.get("boundary"),
        "runtime": _runtime_view(metadata.get("runtime")),
        "lease": props.get("lease"),
        "cancel_requested_at": props.get("cancel_requested_at"),
        "timeout_seconds": props.get("timeout_seconds"),
        # Why a queued task has not started (claim-time WIP limits).
        "waiting": props.get("waiting") if task.status == "queued" else None,
        # Waiting for a plan limit to reset (Phase 3b part 2): resume_at, reason.
        # A triage park has awaits_answer and no resume_at.
        "park": props.get("park") if task.status == PARKED else None,
        # The one question a parked task asks the owner ({text, options?,
        # asked_by: "triage", verdict, asked_at}; drivers/triage_step.py).
        "question": props.get("question") if task.status == PARKED else None,
        # Mockup-first (services/dev/ui_mockup.py): state, why, revision, its
        # approval and artifacts; no landmarks or source.
        "ui_mockup": ui_mockup_view(props.get("ui_mockup")),
        # The readiness / bug triage verdict, without the test's source.
        "triage": _triage_view(props.get("triage")),
        # Whether continue_task can resume this task's session (no paths here).
        "continuation": _continuation_view(props.get("continuation")),
        # Phase 4b: what it waits for, which team or arena race it belongs to.
        "depends_on": list(props.get("depends_on") or []),
        "dependency_wait": props.get("dependency_wait") if props.get("deps_pending") else None,
        "dependency_failed": props.get("dependency_failed"),
        "team": _team_view(props),
        "arena": (
            {
                "id": props.get("arena_id"),
                "index": props.get("arena_index"),
                "driver": props.get("driver_pin"),
                "account_id": props.get("account_pin"),
            }
            if props.get("arena_id")
            else None
        ),  # fmt: skip
        "handoff": metadata.get("handoff"),
        # Model routing and review (2026-11-28): which rung the run started on and
        # why plus each climb; the second opinion's status (approved | objected |
        # not_reviewed | skipped); the review panel's verdict (shadow or enforce).
        "ladder": metadata.get("ladder"),
        "second_opinion_status": metadata.get("second_opinion_status"),
        "second_opinion_reason": (
            metadata.get("second_opinion_reason") or metadata.get("second_opinion_concern")
        ),
        "review_panel": props.get("review_panel"),
    }


def _team_view(props: dict) -> dict | None:
    """A team task's place in its parallel plan (no paths)."""
    role = props.get("team_role")
    if not role:
        return None
    return {
        "group_id": props.get("plan_group_id"),
        "role": role,
        "files": list(props.get("team_files") or []),
        "seed_from": list(props.get("seed_from") or []),
    }


def _continuation_view(record: dict | None) -> dict | None:
    """What a viewer may see of a kept worktree/session: when, how often, which driver."""
    if not isinstance(record, dict) or not record.get("session_id"):
        return None
    return {
        "driver": record.get("driver"),
        "branch": record.get("branch"),
        "rounds": record.get("rounds") or 0,
        "kept_at": record.get("kept_at"),
        "keep_until": record.get("keep_until"),
    }


def _runtime_view(runtime: dict | None) -> dict | None:
    """The task runtime's metadata, trimmed to what a person reads: image,
    network policy, limits, teardown, the egress proxy's audit records
    (services/dev/egress_audit.py). (It holds no secrets.)"""
    if not isinstance(runtime, dict):
        return None
    keys = (
        "runtime", "policy_version", "image", "image_id", "egress_image", "network",
        "egress_allowlist", "limits", "user", "binds", "exit_code", "timed_out",
        "duration_ms", "teardown", "started_at", "finished_at", "egress_audit",
    )  # fmt: skip
    return {k: runtime[k] for k in keys if k in runtime}


# One dev-task runner per database. Every API process used to run the queue
# and the startup recovery, so a preview server from another worktree (older
# code, same DB) claimed a plan's queued tasks and ran them without the merge
# gate, and its startup recovery would fail the real runner's in-flight task.
RUNNER_LOCK_KEY = 0x4C474456  # "LGDV"


async def acquire_runner_lock(engine: AsyncEngine) -> AsyncConnection | None:
    """Hold the dev-task runner lock on a dedicated connection, or return None.

    A Postgres session-level advisory lock: it lives as long as the returned
    connection, so the caller keeps it open for the process's lifetime and
    closes it on shutdown. None means another process is the runner.
    """
    conn = await engine.connect()
    try:
        got = (
            await conn.execute(text("SELECT pg_try_advisory_lock(:k)"), {"k": RUNNER_LOCK_KEY})
        ).scalar()
        # Session-level locks survive commit; committing keeps this connection
        # from sitting idle in a transaction for hours.
        await conn.commit()
    except BaseException:
        await conn.close()
        raise
    if not got:
        await conn.close()
        return None
    return conn


async def runner_lock_alive(conn: AsyncConnection) -> bool:
    """Whether *conn*'s Postgres session still holds the runner lock.

    A session-level advisory lock is lost silently when its connection drops
    (Postgres restart, a killed backend). The runner checks this on every
    heartbeat and stops claiming when it is gone.
    """
    try:
        held = (
            await conn.execute(
                text(
                    "SELECT EXISTS (SELECT 1 FROM pg_locks WHERE locktype = 'advisory'"
                    " AND classid = 0 AND objid = :k AND granted AND pid = pg_backend_pid())"
                ),
                {"k": RUNNER_LOCK_KEY},
            )
        ).scalar()
        await conn.commit()
        return bool(held)
    except Exception:
        logger.warning("Runner lock check failed; treating the lock as lost", exc_info=True)
        return False


async def release_runner_lock(conn: AsyncConnection) -> None:
    """Release the lock, then hand the connection back.

    An explicit unlock, not just close(): close() returns the connection to
    the pool with its Postgres session -- and so the lock -- still alive.
    """
    try:
        await conn.execute(text("SELECT pg_advisory_unlock(:k)"), {"k": RUNNER_LOCK_KEY})
        await conn.commit()
    finally:
        await conn.close()


# A task cut short by a restart runs again once (from the start, in a fresh
# worktree) before it counts as failed: restarts are routine, and failing the
# task made a plan stop for a reason that had nothing to do with its work.
INTERRUPT_REQUEUES = 1
SITE_INTERRUPT_REQUEUES = 10
_INTERRUPTED = "Interrupted: the API restarted while this task was running"


async def fail_interrupted(
    session_factory: async_sessionmaker[AsyncSession], *, runner_id: str | None = None
) -> int:
    """Recover dev tasks abandoned by a previous process.

    That is every ``running`` task, and ``queued`` tasks that were meant to
    start immediately (tasks queued for :func:`run_queue` are still waiting
    for their turn and are left alone).

    What each one gets is decided by how far its dispatch had actually got,
    read from the stage trail the dispatcher persists into
    ``properties.checkpoints`` (see
    :func:`~life_graph.drivers.execution_guard.recover_interrupted_dispatch`):

    * already landed -- completed, with nothing re-run;
    * verification passed, landing interrupted -- re-queued to land only,
      so no second LLM dispatch is paid for a verdict it already earned;
    * anything earlier, or no trail at all -- re-queued to re-dispatch in a
      clean worktree.

    A re-queue sets ``run_mode`` to ``queue`` so :func:`run_queue` picks it
    up, and happens once: a task interrupted again is failed. Returns how
    many were failed.
    """
    abandoned_queued = and_(
        AgentTask.status == "queued",
        or_(
            AgentTask.properties["run_mode"].astext.is_(None),
            AgentTask.properties["run_mode"].astext != QUEUE_MODE,
        ),
    )
    failed = 0
    async with session_factory() as session:
        rows = (
            (
                await session.execute(
                    select(AgentTask).where(
                        _kind_filter(), or_(AgentTask.status == "running", abandoned_queued)
                    )
                )
            )
            .scalars()
            .all()
        )
        now = datetime.now(UTC)
        from life_graph.services.dev.runner import lease_is_stale

        for task in rows:
            props = dict(task.properties or {})
            lease = props.get("lease")
            # Ours (still running here), or another runner's that is still
            # heartbeating: not abandoned. Without this a standby that took
            # over a lock whose connection had dropped would re-queue live runs
            # and execute them a second time. A stale lease is recovered by the
            # periodic pass in the runner.
            if (
                task.status == "running"
                and isinstance(lease, dict)
                and lease.get("runner")
                and (lease["runner"] == runner_id or not lease_is_stale(lease, now))
            ):
                continue
            if conflict_rows.recover(task):
                if conflict_rows.pending(task) is None:
                    await conflict_rows.clear_note(session, task.tenant_id, task.id)
                # A clash fix of a finished task: never re-run the task itself.
                continue
            if props.get("cancel_requested_at"):
                # Asked to stop before the restart: honour it, don't re-run.
                task.status = "cancelled"
                task.completed_at = now
                task.status_history = _history(task, "cancelled", "cancel requested before restart")
                continue
            # What the dispatcher got through before the process died, read
            # from the stage trail it flushed on every step
            # (TaskDispatcher._persist_checkpoint). Without this the recovery
            # was blind: a run whose changes were already committed to an
            # lg/task-* branch got re-dispatched and did the work twice, and
            # a run that had already passed verification paid for a second
            # LLM dispatch to re-earn a verdict it had.
            recovery = recover_interrupted_dispatch(props.get("checkpoints"))
            action = recovery.get("action")

            if action == "skip_already_landed":
                # The branch exists and the PR approval was already filed:
                # there is nothing left to redo, only a row to close out.
                task.status = "completed"
                task.completed_at = now
                task.status_history = _history(task, "completed", "already landed before restart")
                logger.info("Marked dev task %s completed: already landed before restart", task.id)
                continue

            if action == "already_failed":
                # The dispatch finished and failed; only the row's final write
                # was lost. Re-running would pay to fail again.
                task.status = "failed"
                task.error = task.error or "The dispatch had already failed before the restart"
                task.completed_at = now
                task.status_history = _history(task, "failed", "dispatch failed before restart")
                failed += 1
                continue

            done = int(props.get("interrupt_requeues") or 0)
            # A website's step keeps its place however often the machine restarts.
            if done >= (SITE_INTERRUPT_REQUEUES if props.get("site") else INTERRUPT_REQUEUES):
                if recovery.get("already_landed"):
                    # Out of retries, but the work is on its branch: close it
                    # out rather than call landed work a failure.
                    task.status = "completed"
                    task.completed_at = now
                    task.status_history = _history(
                        task, "completed", "already landed; interrupted again"
                    )
                    continue
                task.status = "failed"
                task.error = _INTERRUPTED
                task.completed_at = now
                failed += 1
                continue

            land_only = action == "land_only"
            props["interrupt_requeues"] = done + 1
            props["run_mode"] = QUEUE_MODE
            if land_only:
                props["resume_action"] = "land_only"
                props["checkpoint"] = build_checkpoint(
                    task,
                    stage="land_only",
                    # TaskDispatcher.resume_landing: lands the kept worktree if
                    # it is intact and unchanged (diff hash), or files the PR
                    # approval for work already on its branch. Otherwise the
                    # task re-runs from the start.
                    resume_instructions=(
                        "Verification had passed before the restart; land the kept, "
                        "unchanged worktree without re-running the agent, or re-run "
                        "from the start if it is gone or changed."
                    ),
                )
            else:
                props["checkpoint"] = build_checkpoint(
                    task,
                    stage="re_dispatch_in_clean_worktree",
                    resume_instructions="Clean worktree and re-dispatch from prepared stage.",
                )
            # Routed to the cloud for that run only: route it afresh.
            if props.get("routed_from"):
                task.assigned_agent = props.pop("routed_from")
            props.pop("route", None)
            task.properties = props
            task.status = "queued"
            task.started_at = None
            if land_only:
                task.status_history = _history(
                    task, "queued", "re-queued to land verified changes after restart"
                )
                logger.warning(
                    "Re-queued dev task %s to land verified changes after restart", task.id
                )
            else:
                task.status_history = _history(task, "queued", "re-queued after an API restart")
                logger.warning("Re-queued dev task %s after an API restart", task.id)
        await session.commit()
    return failed


# ── Queue runner ─────────────────────────────────────────────

QUEUE_POLL_SECONDS = 60
_QUEUE_SCAN_LIMIT = 50

# A fanned-out plan task only starts once the task before it is merged.
# Each task's worktree is cut from the project checkout, so starting task 2
# while task 1 still sits on an unmerged lg/task-* branch would build it on
# code that doesn't have task 1's change -- "sequential" in name only.
_PLAN_PREDECESSOR_DONE = frozenset({"merged", "completed", "no_changes"})
# Stages a predecessor can't get out of without a person re-dispatching it:
# the rest of the plan is stopped rather than left waiting forever.
_PLAN_PREDECESSOR_DEAD = frozenset(
    {"closed", "pr_rejected", "failed", "cancelled", "needs_review", "landed", DISMISSED}
)


async def _plan_gate(session: AsyncSession, task: AgentTask) -> tuple[str, AgentTask | None, str]:
    """('ready' | 'wait' | 'blocked', predecessor, predecessor_stage)."""
    props = task.properties or {}
    group, index = props.get("plan_group_id"), props.get("plan_task_index")
    if props.get("team_role"):
        # A parallel plan's task (Phase 4b) waits on its depends_on instead.
        return "ready", None, ""
    if not group or not isinstance(index, int) or index <= 1:
        return "ready", None, ""
    prev = (
        (
            await session.execute(
                select(AgentTask).where(
                    AgentTask.tenant_id == task.tenant_id,
                    _kind_filter(),
                    AgentTask.properties["plan_group_id"].astext == group,
                    AgentTask.properties["plan_task_index"].astext == str(index - 1),
                )
            )
        )
        .scalars()
        .first()
    )
    if prev is None:
        # The predecessor row is gone; waiting on it would wedge the plan.
        return "ready", None, ""
    approvals = await _approvals_by_task(session, task.tenant_id, [str(prev.id)])
    stage = _stage(prev, approvals.get(str(prev.id), []))
    if stage in _PLAN_PREDECESSOR_DONE:
        return "ready", prev, stage
    if stage in _PLAN_PREDECESSOR_DEAD:
        return "blocked", prev, stage
    return "wait", prev, stage


async def _notify_plan_stopped(task: AgentTask, prev: AgentTask, stage: str) -> None:
    """Tell the person a plan stopped -- once, at the task right after the failure."""
    from life_graph.core.events import EventType, event_bus

    props = task.properties or {}
    try:
        await event_bus.emit(
            # Reuses the "needs your attention" channel (push + Telegram): a
            # stopped plan isn't an approval, but it is waiting on a person.
            EventType.APPROVAL_FILED,
            {
                "tenant_id": task.tenant_id,
                "kind": "plan_stopped",
                "title": f"Plan stopped at task {props.get('plan_task_index')} of "
                f"{props.get('plan_task_count')}",
                "detail": (
                    f"Task {props.get('plan_task_index', 1) - 1} ({prev.title}) ended as "
                    f"'{stage}', so the remaining plan tasks were not run. Re-dispatch it, "
                    "then re-approve the plan to continue."
                ),
            },
            source="dev_tasks",
        )
    except Exception:
        logger.warning("Could not send the plan-stopped notification", exc_info=True)


def _without(props: dict, key: str) -> dict:
    return {k: v for k, v in props.items() if k != key}


async def _running_counts(session: AsyncSession) -> tuple[dict, dict]:
    """Running AgentTasks per tenant and per (tenant, project) -- every kind,
    exactly what the dispatcher's WIP check counts."""
    from sqlalchemy import func

    rows = (
        await session.execute(
            select(AgentTask.tenant_id, AgentTask.project_id, func.count(AgentTask.id))
            .where(AgentTask.status == "running")
            .group_by(AgentTask.tenant_id, AgentTask.project_id)
        )
    ).all()
    tenant: dict = {}
    project: dict = {}
    for tenant_id, project_id, n in rows:
        tenant[tenant_id] = tenant.get(tenant_id, 0) + n
        if project_id is not None:
            project[(tenant_id, project_id)] = n
    return tenant, project


async def _running_team_workers(session: AsyncSession) -> dict[str, tuple[int, int]]:
    """Running workers per parallel plan (plan_group_id): ``(count, lowest limit)``.

    The lowest ``team_max_parallel`` of the running workers: a non-local wave
    (limit 2) must not start beside a still-running local worker (limit 1).
    """
    group = AgentTask.properties["plan_group_id"].astext
    limit = func.min(
        func.coalesce(AgentTask.properties["team_max_parallel"].astext.cast(Integer), 1)
    )
    rows = (
        await session.execute(
            select(group, func.count(AgentTask.id), limit)
            .where(
                _kind_filter(),
                AgentTask.status == "running",
                AgentTask.properties["team_role"].astext == "worker",
            )
            .group_by(group)
        )
    ).all()
    return {str(g): (int(n), int(m or 1)) for g, n, m in rows if g}


def _show_wait(task: AgentTask, reason: str, now: datetime) -> None:
    """Put why a queued task is not started on the task, where the owner sees it.

    Minutes in the reason ("chat 4 min ago") change on every pass; the row is
    written again only when the rest of the reason does.
    """
    props = task.properties or {}
    shown = str((props.get("waiting") or {}).get("reason") or "")
    if re.sub(r"\d+", "", shown) == re.sub(r"\d+", "", reason):
        return
    task.properties = {**props, "waiting": {"reason": reason, "since": now.isoformat()}}


async def claim_next_queued(
    session_factory: async_sessionmaker[AsyncSession],
    *,
    runner_id: str | None = None,
    allow_unattended: bool = True,
) -> AgentTask | None:
    """Atomically claim the next *runnable* queue-mode task (status -> running).

    ``start_now`` tasks (someone pressed start) come first and run as they
    always did: no GPU routing, no plan gate. The rest go oldest first. A plan
    task whose predecessor isn't merged yet is skipped (it waits); one whose
    predecessor can no longer merge is marked failed, along with the rest of
    its plan as the scan reaches them. With ``allow_unattended=False`` (the
    runner already has its one unattended task) only interactive tasks are
    claimed. The claim records ``properties.lease`` for ``runner_id``.
    """
    from life_graph.services.llm import compute_router

    stopped: list[tuple[AgentTask, AgentTask, str]] = []
    claimed: AgentTask | None = None
    # One snapshot per tenant per claim: where the GPU stands right now.
    snaps: dict[str, compute_router.Snapshot] = {}
    async with session_factory() as session:
        # The dispatcher's WIP limits (drivers/dispatch_stats.py), applied at
        # claim time: a task whose project or tenant is full waits in the
        # queue. Claimed anyway, the dispatcher failed it outright ("Project
        # WIP limit reached") -- found by scripts/runtime_reliability.py when
        # three starts for one project arrived together. Excluded in the query
        # itself, so blocked tasks never fill the scan window and starve
        # everyone else.
        tenant_wip, project_wip = await _running_counts(session)
        full_tenants = [t for t, n in tenant_wip.items() if n >= MAX_WIP_PER_TENANT]
        full_projects = [p for (_t, p), n in project_wip.items() if n >= MAX_WIP_PER_PROJECT]
        not_full = []
        if full_tenants:
            not_full.append(AgentTask.tenant_id.notin_(full_tenants))
        if full_projects:
            not_full.append(
                or_(AgentTask.project_id.is_(None), AgentTask.project_id.notin_(full_projects))
            )
        # A task Claude could not run waits until Claude's login works again.
        not_full.append(
            or_(
                AgentTask.properties["claude_waits"].astext.is_(None),
                AgentTask.tenant_id.notin_(model_health.tenants_down(model_health.CLAUDE_KEY)),
            )
        )
        landing = await landing_hold.landing_projects(session)
        if landing:
            not_full.append(landing_hold.may_start(landing))
            await landing_hold.show_wait(session, landing)
        if full_tenants or full_projects:
            # Say why they wait, once (no history spam): a held task used to
            # fail loudly; now it waits, and the reason must be visible.
            await session.execute(
                text(
                    "UPDATE agent_tasks SET properties = properties || jsonb_build_object("
                    "'waiting', jsonb_build_object('reason', CAST(:reason AS text),"
                    " 'since', CAST(:now AS text)))"
                    " WHERE status = 'queued' AND properties->>'kind' = :kind"
                    " AND properties->'waiting' IS NULL"
                    " AND (tenant_id = ANY(CAST(:tenants AS text[]))"
                    "      OR project_id = ANY(CAST(:projects AS uuid[])))"
                ),
                {
                    "reason": "the project or tenant is at its limit of running tasks",
                    "now": datetime.now(UTC).isoformat(),
                    "kind": KIND,
                    "tenants": full_tenants,
                    "projects": full_projects,
                },
            )
        candidates = (
            (
                await session.execute(
                    select(AgentTask)
                    .where(
                        _kind_filter(),
                        AgentTask.status == "queued",
                        AgentTask.properties["run_mode"].astext == QUEUE_MODE,
                        # Held until its dependencies finished (Phase 4b):
                        # released by dependencies.release_dependencies.
                        AgentTask.properties["deps_pending"].astext.is_(None),
                        *not_full,
                    )
                    # start_now first (IS NULL sorts false first), then oldest.
                    .order_by(
                        AgentTask.properties["start_now"].astext.is_(None),
                        AgentTask.created_at,
                    )
                    .limit(_QUEUE_SCAN_LIMIT)
                    .with_for_update(skip_locked=True)
                )
            )
            .scalars()
            .all()
        )
        now = datetime.now(UTC)
        lease = {
            "runner": runner_id,
            "claimed_at": now.isoformat(),
            "heartbeat_at": now.isoformat(),
        }
        # A paused tenant's tasks wait in the queue (start_now ones too): the
        # kill switch stops new agent runs, and resuming lets them run.
        paused = {t for t in {c.tenant_id for c in candidates} if await autonomy_stopped(t)}
        team_running = (
            await _running_team_workers(session)
            if any((c.properties or {}).get("team_role") == "worker" for c in candidates)
            else {}
        )
        for task in candidates:
            props = task.properties or {}
            if task.tenant_id in paused:
                continue
            if props.get("team_role") == "worker":
                # A parallel plan runs at most team_max_parallel workers at once
                # (the lowest of this worker's and the running ones').
                group = str(props.get("plan_group_id"))
                running, running_limit = team_running.get(group, (0, 0))
                own = max(1, int(props.get("team_max_parallel") or 1))
                if running >= (min(own, running_limit) if running else own):
                    continue
            if (
                tenant_wip.get(task.tenant_id, 0) >= MAX_WIP_PER_TENANT
                or project_wip.get((task.tenant_id, task.project_id), 0) >= MAX_WIP_PER_PROJECT
            ):
                continue
            if props.get("start_now"):
                # Exactly what an immediate start used to do: run now, as
                # asked, without waiting on the GPU router or a plan gate.
                task.status = "running"
                task.started_at = now
                task.status_history = _history(task, "running", "started")
                task.properties = {**_without(props, "waiting"), "lease": lease}
                claimed = task
                break
            # A parallel plan's tasks may run beside other unattended work: the
            # team's own max_parallel and the WIP limits bound them instead.
            if not allow_unattended and not props.get("interactive") and not props.get("team_role"):
                continue
            gate, prev, stage = await _plan_gate(session, task)
            if gate == "wait":
                continue
            if gate == "blocked":
                props = task.properties or {}
                note = (
                    f"Not run: task {props.get('plan_task_index', 1) - 1} of this plan "
                    f"ended as '{stage}' and was never merged."
                )
                task.status = "failed"
                task.error = note
                task.completed_at = datetime.now(UTC)
                task.status_history = _history(task, "failed", note)
                task.properties = {**props, "plan_stopped": True}
                # Notify once: only where the real failure is, not again for
                # every later task that was stopped because of it.
                if not (prev.properties or {}).get("plan_stopped"):
                    stopped.append((task, prev, stage))
                continue
            persona = task.assigned_agent or settings.dev_default_code_persona
            route = None
            if persona in compute_router.LOCAL_CODE_PERSONAS:
                if task.tenant_id not in snaps:
                    snaps[task.tenant_id] = await compute_router.snapshot(
                        session_factory, task.tenant_id
                    )
                route = compute_router.decide(persona, task.properties, snaps[task.tenant_id])
                if route.where == "wait":
                    logger.debug("Queued task %s waits: %s", task.id, route.reason)
                    _show_wait(task, route.reason, now)
                    continue
            note = "claimed from queue"
            if route is not None and route.where in ("local", "cloud"):
                note = f"claimed from queue ({route.where}: {route.reason})"
                task.properties = {**(task.properties or {}), "route": route.where}
                if route.where == "cloud":
                    task.properties = {**task.properties, "routed_from": persona}
                    task.assigned_agent = route.persona
            task.status = "running"
            task.started_at = now
            task.status_history = _history(task, "running", note)
            task.properties = {**_without(task.properties or {}, "waiting"), "lease": lease}
            claimed = task
            break
        await session.commit()
        if claimed is not None:
            await session.refresh(claimed)
    for task, prev, stage in stopped:
        await _notify_plan_stopped(task, prev, stage)
    return claimed


async def run_claimed(session_factory: async_sessionmaker[AsyncSession], task: AgentTask) -> None:
    """Run one task :func:`claim_next_queued` returned."""
    await _run(
        session_factory,
        task.tenant_id,
        str(task.id),
        task.instructions or "",
        str(task.project_id),
        task.assigned_agent or settings.dev_default_code_persona,
        task.task_type or "code_change",
        # Queued work is unattended and under the budget. But a task someone
        # started that an API restart put back on the queue stays theirs:
        # before this, task eda04c34 (started from MCP) was re-queued and then
        # denied for "monthly budget exhausted" (2026-10-17).
        interactive=bool((task.properties or {}).get("interactive", False)),
        spec_first=bool((task.properties or {}).get("spec_first", False)),
        verify_chain=list((task.properties or {}).get("verify_chain") or []) or None,
    )
    try:
        await _after_queued_run(session_factory, str(task.id))
    except Exception:
        logger.warning("Post-run handling of queued task %s failed", task.id, exc_info=True)


# The orchestrator's message when every model in the run's chain failed (for a
# cloud run, whose chain is only free cloud models, that means rate-limited),
# and a 429 that arrived mid-stream, which skips failover ("Internal error:
# RateLimitError").
MODELS_EXHAUSTED = ("All models are currently unavailable", "RateLimitError")
MAX_CLOUD_REQUEUES = 3
ESCALATION_PERSONA = "code-fixer-opencode"


def _models_exhausted(error: str | None) -> bool:
    return any(s in (error or "") for s in MODELS_EXHAUSTED)


def _cloud_exhausted(task: AgentTask) -> bool:
    props = task.properties or {}
    return (
        task.status == "failed"
        and props.get("route") == "cloud"
        and _models_exhausted(task.error)
        and int(props.get("cloud_requeues") or 0) < MAX_CLOUD_REQUEUES
    )


def _escalatable(task: AgentTask) -> bool:
    """A failed nightly local-model task that the 30B OpenCode engine may still do.

    Only when the agent actually ran and fell short: not a budget denial, a
    dispatch error (no result), or models being unavailable. Once per finding.
    """
    props = task.properties or {}
    result = task.result or {}
    original = props.get("routed_from") or task.assigned_agent
    return (
        # OpenCode is parked unless switched back on (config/drivers.py).
        settings.driver_opencode_enabled
        and task.status == "failed"
        and props.get("origin") == "nightly"
        and original == "code-fixer-local"
        and not props.get("escalated_from")
        and not props.get("escalated_to")
        and "metadata" in result
        and not (result.get("metadata") or {}).get("budget_throttled")
        and not _models_exhausted(task.error)
    )


async def _after_queued_run(
    session_factory: async_sessionmaker[AsyncSession], task_id: str
) -> None:
    """After a queued run: put a rate-limited cloud run back on the queue, or
    hand a failed nightly local run to OpenCode.

    A cloud run whose free models were all exhausted did nothing wrong; it
    benches the cloud route (compute_router.cool_cloud_route) and goes back on
    the queue as the persona it was routed from, so it runs locally once the
    user is away. A nightly task the local model could not finish is queued
    once more for OpenCode, which the router only runs while the user is away
    and enough RAM is free; it stays local (``local_only``).
    """
    from life_graph.services.llm import compute_router

    async with session_factory() as session:
        task = await session.get(AgentTask, uuid.UUID(task_id))
        if task is None:
            return
        props = task.properties or {}
        if _cloud_exhausted(task):
            await compute_router.cool_cloud_route()
            note = "no free cloud model answered; back on the queue"
            task.assigned_agent = props.get("routed_from") or task.assigned_agent
            task.properties = {
                **{k: v for k, v in props.items() if k not in ("route", "routed_from")},
                "cloud_requeues": int(props.get("cloud_requeues") or 0) + 1,
            }
            task.status = "queued"
            task.error = None
            task.result = {}
            task.started_at = None
            task.completed_at = None
            task.status_history = _history(task, "queued", note)
            await session.commit()
            logger.info("Queued task %s: %s", task_id, note)
            return
        if not _escalatable(task):
            return
        project = {"id": str(task.project_id), "name": props.get("project_name") or ""}
        instruction = task.instructions or ""
        tenant_id = task.tenant_id
        task.properties = {**props, "escalated_to": ESCALATION_PERSONA}
        await session.commit()

    new = await create_dev_task(
        session_factory,
        tenant_id,
        instruction=instruction,
        project=project,
        persona_name=ESCALATION_PERSONA,
        start=False,
        properties={
            "origin": "nightly",
            "finding_key": props.get("finding_key"),
            "finding_kind": props.get("finding_kind"),
            "escalated_from": task_id,
            "local_only": True,
        },
        spec_first=bool(props.get("spec_first")),
        verify_chain=list(props.get("verify_chain") or []) or None,
    )
    logger.info(
        "Nightly task %s failed on the local model; queued %s for OpenCode", task_id, new["id"]
    )


# ── Parked tasks (Phase 3b part 2) ──────────────────────────────
#
# A task whose driver run stayed rate limited with no agent account left, on
# a policy with ``wait_for_reset``, is ``parked`` (not failed) with
# ``properties.park = {resume_at, resets_at, reason, parked_at, count}``. The
# runner's loop (services/dev/runner.py) calls :func:`release_parked` before
# each claim: a park whose ``resume_at`` passed goes back to ``queued`` and
# runs like any queued task (a fresh dispatch: its kill-switch, WIP and budget
# checks apply). The row is the state, so a restart loses nothing.


def _park_due(task: AgentTask, now: datetime) -> bool:
    park = (task.properties or {}).get("park") or {}
    if park.get("awaits_answer"):
        # Parked by the triage gate with a question (properties.question): only
        # the owner releases it (an answer, or "resume now"), never the clock.
        return False
    resume = park.get("resume_at")
    if not isinstance(resume, str):
        return True  # a park with no time: resume rather than wait forever
    try:
        when = datetime.fromisoformat(resume.replace("Z", "+00:00"))
    except ValueError:
        return True
    return (when if when.tzinfo else when.replace(tzinfo=UTC)) <= now


def _unpark(task: AgentTask, note: str, *, now: datetime, start_now: bool = False) -> None:
    props = dict(task.properties or {})
    park = props.pop("park", None) or {}
    props["unparked"] = {"at": now.isoformat(), "resume_at": park.get("resume_at"), "note": note}
    if park.get("awaits_answer") and start_now and park.get("reason") != "ui_mockup":
        # The owner resumed a task triage parked: their call, so the next run
        # skips triage (drivers/triage_step.py) and carries any answer given.
        props["triage"] = {**(props.get("triage") or {}), "resumed_by_owner": now.isoformat()}
        question = props.get("question")
        if isinstance(question, dict) and not question.get("resolved_at"):
            # Answered through the questions API: whoever answered (owner or
            # delegate) released it; otherwise the owner's "resume now" did.
            answer = question.get("answer")
            by = (answer.get("decided_by") if isinstance(answer, dict) else None) or "owner"
            props["question"] = {**question, "resolved_at": now.isoformat(), "resolved_by": by}
    if park.get("infra") and park.get("driver"):
        props["infra_retry_driver"] = park["driver"]
    if start_now:
        props["start_now"] = True
    task.properties = props
    task.status = "queued"
    task.error = None
    task.started_at = None
    task.completed_at = None
    task.status_history = _history(task, "queued", note)


async def release_parked(
    session_factory: async_sessionmaker[AsyncSession], *, now: datetime | None = None
) -> list[str]:
    """Put every parked dev task whose reset time passed back on the queue.

    Install-wide like the claim (one runner per database); each row keeps its
    tenant. A paused tenant's tasks stay parked until autonomy resumes (the
    kill switch stops automatic resumes). Returns the ids released.
    """
    now = now or datetime.now(UTC)
    released: list[tuple[str, str, Any]] = []
    async with session_factory() as session:
        rows = (
            (
                await session.execute(
                    select(AgentTask)
                    .where(_kind_filter(), AgentTask.status == PARKED)
                    .order_by(AgentTask.properties["park"]["resume_at"].astext)
                    .limit(_QUEUE_SCAN_LIMIT)
                    .with_for_update(skip_locked=True)
                )
            )
            .scalars()
            .all()
        )
        due = [t for t in rows if _park_due(t, now)]
        paused = {t for t in {r.tenant_id for r in due} if await autonomy_stopped(t)}
        for task in due:
            if task.tenant_id in paused:
                continue
            park = (task.properties or {}).get("park") or {}
            resume_at = park.get("resume_at")
            note = (
                "infra retry: running again after an egress failure"
                if park.get("infra")
                else "plan limit reset; resuming"
            )
            _unpark(task, note, now=now)
            released.append((str(task.id), task.tenant_id, resume_at))
        await session.commit()
    for task_id, tenant_id, resume_at in released:
        task_events.emit(
            tenant_id, task_id, "status", "queued",
            data={"unparked": True, "resume_at": resume_at}, source="runner",
        )  # fmt: skip
        await _emit_bus(
            "TASK_UNPARKED", {"tenant_id": tenant_id, "task_id": task_id, "by": "schedule"}
        )
    if released:
        logger.info("Released %d parked dev task(s)", len(released))
    return [r[0] for r in released]


def _retriage(task: AgentTask, *, now: datetime, decided_by: str) -> None:
    """Put a task triage parked back on the queue to be triaged again.

    Not the owner's waiver: no answer, no ``resumed_by_owner``. The earlier
    verdict and its question move to ``triage.previous`` (still on the task's
    record), so the gate (drivers/triage_step.py) runs from the start with
    today's code context and lookup guard.
    """
    props = dict(task.properties or {})
    prior = dict(props.get("triage") or {})
    question = props.pop("question", None)
    props.pop("park", None)
    record = {k: v for k, v in prior.items() if k != "previous"}
    if isinstance(question, dict):
        record["question"] = question
    props["triage"] = {
        "previous": record,
        "retriage": {"at": now.isoformat(), "decided_by": decided_by},
    }
    props["unparked"] = {"at": now.isoformat(), "note": "triage again"}
    props["start_now"] = True
    task.properties = props
    task.status = "queued"
    task.error = None
    task.started_at = None
    task.completed_at = None
    task.status_history = _history(task, "queued", f"triage again ({decided_by})")


async def resume_parked(
    session_factory: async_sessionmaker[AsyncSession],
    tenant_id: str,
    task_id: str,
    *,
    retriage: bool = False,
    decided_by: str = "owner",
) -> dict[str, Any] | None:
    """The owner's "resume now": a parked task goes to the front of the queue.

    Ignores the reset time (the owner knows, e.g. after adding an account).
    Returns None for no such task of this tenant; ``resumed: False`` with its
    status when it is not parked.

    *retriage* (only for a task the triage gate parked with a question): run
    triage again instead of skipping it (:func:`_retriage`); ``resumed: False``
    with a ``reason`` for any other park.
    """
    from life_graph.services.dev.runner import notify_runner

    pk = uuid.UUID(task_id)
    async with session_factory() as session:
        task = (
            await session.execute(
                select(AgentTask)
                .where(AgentTask.id == pk, AgentTask.tenant_id == tenant_id, _kind_filter())
                .with_for_update()
            )
        ).scalar_one_or_none()
        if task is None:
            return None
        if task.status != PARKED:
            return {"id": task_id, "status": task.status, "resumed": False}
        park = (task.properties or {}).get("park") or {}
        if retriage:
            if park.get("reason") != "triage":
                return {
                    "id": task_id,
                    "status": task.status,
                    "resumed": False,
                    "reason": "only a task the triage gate parked can be triaged again",
                }
            _retriage(task, now=datetime.now(UTC), decided_by=decided_by)
        else:
            _unpark(task, "resumed by the owner", now=datetime.now(UTC), start_now=True)
        await session.commit()
        data = serialize(task, [])
    by = decided_by if retriage else "owner"
    task_events.emit(
        tenant_id, task_id, "status", "queued",
        data={"unparked": True, "by": by, **({"retriage": True} if retriage else {})},
        source="api",
    )  # fmt: skip
    await _emit_bus("TASK_UNPARKED", {"tenant_id": tenant_id, "task_id": task_id, "by": by})
    await notify_runner()
    return {**data, "resumed": True}


async def dismiss_task(
    session_factory: async_sessionmaker[AsyncSession],
    tenant_id: str,
    task_id: str,
    *,
    by: str,
    note: str | None = None,
    decided_by: str | None = None,
    log_decision: bool = True,
) -> dict[str, Any] | None:
    """The owner's "dismiss": a finished task stuck in ``needs_review``,
    ``failed``, ``pr_rejected`` or ``landed`` is acknowledged and leaves the
    waiting lists. A ``landed`` task's branch and outcome row are kept as they
    are (only a ``dismissed`` decision is logged); nothing is reverted.
    A task the triage gate parked with a question (``park.awaits_answer``) is
    dropped: it leaves the park and ends ``cancelled``, never having run.
    A ``pr_rejected`` task's outcome row keeps its rejection (no ``dismissed``
    decision is logged over it).

    *decided_by* (``owner`` | ``delegate``, api/approval_identity.decided_by;
    default from *by*) is kept on the record and on the outcome log row
    (decision ``dismissed``).

    Records ``properties["dismissed"] = {by, decided_by, at, note}`` (its stage becomes
    :data:`DISMISSED`) and a ``dismissed`` task event. Returns None for no such
    task of this tenant; ``dismissed: False`` with ``status``/``stage``/``reason``
    when it cannot be dismissed (still running, another stage, already
    dismissed, or a pending approval the owner should decide instead).
    """
    async with session_factory() as session:
        state = await dismiss_in_session(
            session, tenant_id, task_id, by=by, note=note, decided_by=decided_by,
            log_decision=log_decision,
        )  # fmt: skip
        if state is None or not state.get("dismissed"):
            return state
        await session.commit()
    task_id = state["id"]
    record = state["dismissal"]
    task_events.emit(
        tenant_id, task_id, "dismissed", note or "dismissed by the owner",
        data={**record, "from_stage": state["from_stage"]}, source="api",
    )  # fmt: skip
    # Its "review task X" notices are obsolete now (services/dev/review_notices.py).
    await review_notices.close_for_task(session_factory, tenant_id, task_id)
    return state


async def dismiss_in_session(
    session: AsyncSession,
    tenant_id: str,
    task_id: str,
    *,
    by: str,
    note: str | None = None,
    decided_by: str | None = None,
    log_decision: bool = True,
) -> dict[str, Any] | None:
    """:func:`dismiss_task`'s checks and writes in the caller's *session*, uncommitted.

    *log_decision* False (a skills-benchmark run closed once graded) writes no
    ``dismissed`` decision to the outcome log: nobody decided anything about it.

    Also used when the owner rejects a ``driver_objection`` approval
    (services/approvals.py), in the same transaction as that decision. Returns
    what :func:`dismiss_task` returns plus ``from_stage``; emits nothing (the
    caller emits after its commit).
    """
    pk = uuid.UUID(task_id)
    task_id = str(pk)
    task = (
        await session.execute(
            select(AgentTask)
            .where(AgentTask.id == pk, AgentTask.tenant_id == tenant_id, _kind_filter())
            .with_for_update()
        )
    ).scalar_one_or_none()
    if task is None:
        return None
    approvals = (await _approvals_by_task(session, tenant_id, [task_id])).get(task_id, [])
    stage = _stage(task, approvals)
    refusal = {"id": task_id, "status": task.status, "stage": stage, "dismissed": False}
    # Parked by the triage gate, waiting for the owner's answer: never ran,
    # so dropping it is a dismissal too (the questions API's drop option).
    awaiting = task.status == PARKED and bool(
        ((task.properties or {}).get("park") or {}).get("awaits_answer")
    )
    if not awaiting and (
        task.status not in DISMISSABLE_STATUSES or stage not in DISMISSABLE_STAGES
    ):
        return {**refusal, "reason": f"Dev task is {task.status} at stage {stage}"}
    if any(a.status == "pending" for a in approvals):
        return {**refusal, "reason": "Dev task has a pending approval; decide that instead"}
    who = decided_by if decided_by in outcome_log.DECIDERS else outcome_log.decided_by_for(by)
    now = datetime.now(UTC)
    record = {"by": by, "decided_by": who, "at": now.isoformat(), "note": note}
    props = {**(task.properties or {}), "dismissed": record}
    if awaiting:
        # Off the park (release_parked never sees it again), finished as cancelled.
        props.pop("park", None)
        task.status = "cancelled"
        task.completed_at = now
        task.status_history = _history(task, "cancelled", note or "dismissed while parked")
    task.properties = props
    if stage != "pr_rejected" and log_decision:
        # A rejected PR already settled the outcome row (owner_decision
        # pr_rejected, and who rejected it): acknowledging it later must
        # not overwrite that decision or its decider.
        await outcome_log.record_decision(
            session, tenant_id, task_id, "dismissed", decided_by=who, note=note
        )
    data = serialize(task, approvals)
    return {**data, "dismissed": True, "dismissal": record, "from_stage": stage}


async def list_parked(session: AsyncSession, tenant_id: str) -> list[dict[str, Any]]:
    """This tenant's parked dev tasks, soonest resume first."""
    rows = (
        (
            await session.execute(
                select(AgentTask)
                .where(AgentTask.tenant_id == tenant_id, _kind_filter(), AgentTask.status == PARKED)
                .order_by(AgentTask.properties["park"]["resume_at"].astext)
                .limit(200)
            )
        )
        .scalars()
        .all()
    )
    return [serialize(t, []) for t in rows]


# ── Kept worktrees (continue_task, Phase 3b part 2) ─────────────────

# A kept worktree stays while its task's PR is open or awaiting approval.
_OPEN_PR_STAGES = frozenset({"awaiting_pr", "pr_open", "awaiting_merge"})


def _keep_expired(record: dict, now: datetime) -> bool:
    raw = record.get("keep_until")
    try:
        until = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
    except ValueError:
        return True
    return (until if until.tzinfo else until.replace(tzinfo=UTC)) <= now


async def sweep_kept_worktrees(
    session_factory: async_sessionmaker[AsyncSession], *, now: datetime | None = None
) -> int:
    """Remove kept worktrees past the retention rule; how many were removed.

    Kept while the task's PR is open (or its PR approval pending), or for
    ``driver_continue_keep_hours`` after the last run; never while the task is
    queued, running or parked. With ``driver_continue_enabled`` off every
    kept worktree goes. Install-wide like the runner; approvals are read per
    tenant.
    """
    from life_graph.drivers.dispatcher import _discard_worktree

    now = now or datetime.now(UTC)
    removed = 0
    async with session_factory() as session:
        rows = (
            (
                await session.execute(
                    select(AgentTask)
                    .where(
                        _kind_filter(),
                        AgentTask.properties.has_key("continuation"),
                        AgentTask.status.notin_(OPEN_STATUSES),
                    )
                    .limit(200)
                )
            )
            .scalars()
            .all()
        )
        by_tenant: dict[str, list[AgentTask]] = {}
        for task in rows:
            by_tenant.setdefault(task.tenant_id, []).append(task)
        for tenant_id, tasks in by_tenant.items():
            approvals = await _approvals_by_task(session, tenant_id, [str(t.id) for t in tasks])
            for task in tasks:
                record = (task.properties or {}).get("continuation") or {}
                stage = _stage(task, approvals.get(str(task.id), []))
                if settings.driver_continue_enabled and (
                    stage in _OPEN_PR_STAGES or not _keep_expired(record, now)
                ):
                    continue
                if record.get("worktree") and record.get("origin"):
                    await _discard_worktree(Path(record["worktree"]), record["origin"])
                props = {k: v for k, v in (task.properties or {}).items() if k != "continuation"}
                props["continuation_removed_at"] = now.isoformat()
                task.properties = props
                removed += 1
        await session.commit()
    if removed:
        logger.info("Removed %d kept dev-task worktree(s)", removed)
    return removed


TASK_DIFF_MAX_CHARS = 200_000


async def task_diff(session: AsyncSession, tenant_id: str, task_id: str) -> dict | None:
    """A landed dev task's change, from its newest ``driver_pr`` approval, so a
    reviewer can read it without git (GET /kernel/drivers/tasks/{id}/diff).

    Without a landed change, the final diff the task kept when it failed or
    stopped for review (services/dev/kept_diff.py, ``landed: False``), else
    None. Otherwise a dict with
    task_id, branch, base_commit, head_commit, files (changed paths), the
    diff text capped at :data:`TASK_DIFF_MAX_CHARS`, and ``truncated``.

    Written by the dev agent (OpenCode, task 90033c3e); its tests were not
    usable and were replaced.
    """
    from life_graph.services.dev.github_pr import landed_diff

    # Find the newest Approval with kind "driver_pr" and matching payload.task_id
    result = await session.execute(
        select(Approval)
        .where(
            Approval.tenant_id == tenant_id,
            Approval.kind == "driver_pr",
            Approval.payload["task_id"].astext == task_id,
        )
        .order_by(Approval.created_at.desc())
        .limit(1)
    )

    approval = result.scalar_one_or_none()
    if approval is None:
        # Not landed: the final diff a failed / needs-review task kept, if any.
        return await kept_diff.kept(session, tenant_id, task_id, max_chars=TASK_DIFF_MAX_CHARS)

    # Extract the required fields from the payload
    payload = approval.payload
    repo_path = payload["repo_path"]
    base_commit = payload["base_commit"]
    head_commit = payload["head_commit"]
    branch = payload["branch"]

    # Get the diff text
    diff_text = await landed_diff(repo_path, base_commit, head_commit)

    # Parse file paths from the diff
    files = []
    if diff_text:
        for line in diff_text.splitlines():
            if line.startswith("diff --git a/"):
                # Extract the file path after "a/"
                start_pos = line.find("a/") + 2
                end_pos = line.find(" b/", start_pos)
                if end_pos != -1:
                    files.append(line[start_pos:end_pos])

    # The hash of the full diff, before the cap: what a decision made from
    # this view is bound to (services/notifications/decision_hash.py).
    full_hash = _diff_hash(diff_text) if diff_text else None

    # Cap the diff text
    truncated = False
    if len(diff_text) > TASK_DIFF_MAX_CHARS:
        diff_text = diff_text[:TASK_DIFF_MAX_CHARS]
        truncated = True

    return {
        "task_id": task_id,
        "branch": branch,
        "base_commit": base_commit,
        "head_commit": head_commit,
        "files": files,
        "diff": diff_text,
        "truncated": truncated,
        "diff_hash": full_hash,
        "landed": True,
    }


async def run_queue(
    session_factory: async_sessionmaker[AsyncSession], lock_conn: AsyncConnection | None = None
) -> None:
    """Run dev tasks forever: the runner-lock holder's lifespan task.

    Kept as the entry point main.py and the worker call; the work is
    :class:`~life_graph.services.dev.runner.DevTaskRunner` (concurrency, lease
    heartbeat, cancellation).
    """
    from life_graph.services.dev.runner import DevTaskRunner, set_local_runner

    lock_alive = (lambda: runner_lock_alive(lock_conn)) if lock_conn is not None else None
    runner = DevTaskRunner(session_factory, lock_alive=lock_alive)
    set_local_runner(runner)
    try:
        await runner.run_forever()
    finally:
        set_local_runner(None)


CANCELLABLE = ("queued", "running", PARKED)


async def cancel_running_for_tenant(
    session_factory: async_sessionmaker[AsyncSession], tenant_id: str
) -> int:
    """Ask every running dev task of *tenant_id* to stop; how many were asked.

    The kill switch's stop for work already under way (autonomy/safety/router.py):
    each goes through :func:`request_cancel`, so its runner stops the agent's
    process group or container and its capabilities are revoked. Queued tasks
    are left queued; the paused tenant's claims are refused until resume.
    """
    async with session_factory() as session:
        ids = (
            (
                await session.execute(
                    select(AgentTask.id).where(
                        _kind_filter(),
                        AgentTask.tenant_id == tenant_id,
                        AgentTask.status == "running",
                    )
                )
            )
            .scalars()
            .all()
        )
    for task_id in ids:
        await request_cancel(session_factory, tenant_id, str(task_id))
    return len(ids)


async def request_cancel(
    session_factory: async_sessionmaker[AsyncSession], tenant_id: str, task_id: str
) -> dict[str, Any] | None:
    """Cancel a dev task: at once if queued, through its runner if running.

    A queued task is marked cancelled here. A running one gets
    ``properties.cancel_requested_at`` (merged atomically, so it can't race a
    checkpoint write) and the runner is woken; the runner cancels the run,
    which stops the agent's process group or container, and writes the final
    ``cancelled`` status. Returns the new state, or None when there is no such
    task for this tenant.

    Either way the task's live capabilities (errand mandates bound to this
    task id) are revoked once the cancel is recorded: an abandoned task must
    not leave a mandate someone could still spend. The cancel stands even if
    that fails; the state then says so (``capabilities_revoked: None`` and
    ``revoke_error``) instead of looking like a clean cancel. Cancelling an
    already-cancelled task revokes again (that is how a failed revocation is
    retried); a task that finished any other way is left alone.
    """
    pk = uuid.UUID(task_id)
    state = await _request_cancel(session_factory, tenant_id, task_id, pk)
    if state is None:
        return state
    if state.get("cancel") == "not_cancellable" and state.get("status") != "cancelled":
        return state

    try:
        # The count is logged, not returned: the state's shape is a contract
        # (drivers + kernel routes, MCP), and only a failure needs saying.
        await revoke_live_capabilities(tenant_id, task_id)
    except StoreUnavailableError as exc:
        logger.error(
            "Dev task %s cancelled, but revoking its live capabilities failed: %s", task_id, exc
        )
        state["capabilities_revoked"] = None
        state["revoke_error"] = str(exc)
    return state


async def _request_cancel(
    session_factory: async_sessionmaker[AsyncSession],
    tenant_id: str,
    task_id: str,
    pk: uuid.UUID,
) -> dict[str, Any] | None:
    """:func:`request_cancel` without the capability revocation."""
    from life_graph.services.dev.runner import notify_runner

    async with session_factory() as session:
        task = (
            await session.execute(
                select(AgentTask)
                .where(AgentTask.id == pk, AgentTask.tenant_id == tenant_id, _kind_filter())
                .with_for_update()
            )
        ).scalar_one_or_none()
        if task is None:
            return None
        if task.status not in CANCELLABLE:
            return {"id": task_id, "status": task.status, "cancel": "not_cancellable"}
        if task.status in ("queued", PARKED):
            note = (
                "cancelled before it started"
                if task.status == "queued"
                else "cancelled while parked"
            )
            if task.status == PARKED:
                task.properties = {k: v for k, v in (task.properties or {}).items() if k != "park"}
            if conflict_rows.cancel(task):
                await conflict_rows.clear_note(session, tenant_id, task_id)
            else:
                task.status = "cancelled"
                task.completed_at = datetime.now(UTC)
                task.status_history = _history(task, "cancelled", note)
            await session.commit()
            return {"id": task_id, "status": "cancelled", "cancel": "done"}
        now = datetime.now(UTC).isoformat()
        await session.execute(
            text(
                "UPDATE agent_tasks SET properties = coalesce(properties, '{}'::jsonb)"
                " || jsonb_build_object('cancel_requested_at', CAST(:now AS text))"
                " WHERE id = :id AND tenant_id = :tenant"
            ),
            {"now": now, "id": pk, "tenant": tenant_id},
        )
        await session.commit()
    from life_graph.services.dev import task_events

    task_events.emit(tenant_id, task_id, "cancel_requested", "cancel requested", source="api")
    await notify_runner(cancel=True)
    return {"id": task_id, "status": "running", "cancel": "requested"}

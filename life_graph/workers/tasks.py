"""Background task definitions for Life Graph ARQ worker.

Tasks run in a separate worker process from the API server.
Each task operates on a single tenant and records results
in the job_runs table for monitoring.
"""

from __future__ import annotations

import logging
import uuid
from datetime import UTC, datetime

from sqlalchemy import select, update

from life_graph.autonomy.kill_switch import autonomy_stopped
from life_graph.config import settings
from life_graph.connectors.locality import CLOUD, audience
from life_graph.core.tenant import set_tenant_context
from life_graph.kernel.ambient import (
    AMBIENT_ACTION,
    AMBIENT_ACTION_READONLY_TOOLS,
    AMBIENT_ADVISORY,
)
from life_graph.models.db import JobRun, Memory, Project
from life_graph.runtime import get_scheduler_service
from life_graph.services.ambient_context import build_ambient_input
from life_graph.services.dev import review_notices
from life_graph.services.skills import bench as skills_bench
from life_graph.storage.database import async_session
from life_graph.workers.pr_turn import pr_turn

logger = logging.getLogger(__name__)


async def run_tenant_consolidation(ctx: dict, tenant_id: str) -> dict:
    """Run consolidation pipeline for a single tenant.

    Records the job run in the database with status tracking.
    Implements Redis-based locking to prevent concurrent runs.

    Args:
        ctx: ARQ context (contains Redis connection).
        tenant_id: The tenant to run consolidation for.

    Returns:
        Dict with consolidation results summary.
    """
    redis = ctx.get("redis")
    lock_key = f"job:lock:{tenant_id}:consolidate"

    # Acquire lock (prevent concurrent runs for same tenant)
    if redis:
        locked = await redis.set(lock_key, "1", nx=True, ex=3600)
        if not locked:
            logger.info("Consolidation already running for tenant %s, skipping", tenant_id)
            return {"status": "skipped", "reason": "already_running"}

    # Set tenant context for this task
    set_tenant_context(tenant_id, "system")

    # Create job run record
    job_id = uuid.uuid4()
    async with async_session() as session:
        job = JobRun(
            id=job_id,
            tenant_id=tenant_id,
            job_name="consolidation",
            status="running",
            started_at=datetime.now(UTC),
        )
        session.add(job)
        await session.commit()

    try:
        # Run the consolidation pipeline
        from life_graph.runtime import get_consolidation_pipeline

        pipeline = get_consolidation_pipeline()
        report = await pipeline.run()

        # Update job as success
        # Direct attribute access, not getattr(..., 0): four of these keys
        # previously named fields ConsolidationReport does not have, so every
        # nightly JobRun recorded zeros. A rename should fail loudly here.
        result_data = {
            "gathered": report.gathered,
            "clusters_found": report.clusters_found,
            "duplicates_removed": report.duplicates_removed,
            "principles_created": report.principles_created,
            "memories_archived": report.memories_archived,
            "contradictions_found": report.contradictions_found,
            "llm_cost_usd": report.llm_cost_usd,
            "duration_seconds": report.duration_seconds,
        }

        async with async_session() as session:
            await session.execute(
                update(JobRun)
                .where(JobRun.id == job_id)
                .values(
                    status="success",
                    completed_at=datetime.now(UTC),
                    result=result_data,
                )
            )
            await session.commit()

        logger.info("Consolidation complete for tenant %s: %s", tenant_id, result_data)
        return result_data

    except Exception as e:
        # Update job as failed
        async with async_session() as session:
            await session.execute(
                update(JobRun)
                .where(JobRun.id == job_id)
                .values(
                    status="failed",
                    completed_at=datetime.now(UTC),
                    error=str(e),
                )
            )
            await session.commit()

        logger.exception("Consolidation failed for tenant %s", tenant_id)
        raise  # ARQ will retry based on max_tries

    finally:
        # Release lock
        if redis:
            await redis.delete(lock_key)


async def run_all_consolidations(ctx: dict) -> dict:
    """Run consolidation for all active tenants.

    Queries distinct tenant_ids from the memories table and
    enqueues individual consolidation jobs for each.

    This is the nightly cron entry point.
    """
    logger.info("Starting nightly consolidation for all tenants")

    # Find all active tenants
    async with async_session() as session:
        result = await session.execute(select(Memory.tenant_id).distinct())
        tenant_ids = [row[0] for row in result.fetchall()]

    if not tenant_ids:
        logger.info("No tenants found, skipping consolidation")
        return {"tenants": 0}

    logger.info("Enqueuing consolidation for %d tenants: %s", len(tenant_ids), tenant_ids)

    # Enqueue individual jobs via ARQ
    redis = ctx.get("redis")
    if redis:
        # The worker's own ArqRedis pool (audit L15), not a new one per run.
        for tid in tenant_ids:
            await redis.enqueue_job("life_graph.workers.tasks.run_tenant_consolidation", tid)
    else:
        # Fallback: run sequentially
        for tid in tenant_ids:
            await run_tenant_consolidation(ctx, tid)

    return {"tenants": len(tenant_ids), "tenant_ids": tenant_ids}


async def run_tenant_merge_suggestions(ctx: dict, tenant_id: str) -> dict:
    """Queue merge-suggestion approvals for near-duplicate memories (one tenant)."""
    set_tenant_context(tenant_id, "system")
    from life_graph.services.merge_suggestions import MergeSuggestionService
    from life_graph.storage.postgres import PostgresMemoryStore

    store = PostgresMemoryStore()
    async with async_session() as session:
        queued = await MergeSuggestionService(session, store).scan_and_queue(tenant_id)
        await session.commit()
    logger.info("Merge suggestions for tenant %s: queued %d", tenant_id, queued)
    return {"tenant_id": tenant_id, "queued": queued}


async def run_all_merge_suggestions(ctx: dict) -> dict:
    """Nightly cron: queue merge suggestions across all tenants."""
    async with async_session() as session:
        result = await session.execute(select(Memory.tenant_id).distinct())
        tenant_ids = [row[0] for row in result.fetchall()]

    total = 0
    for tid in tenant_ids:
        try:
            res = await run_tenant_merge_suggestions(ctx, tid)
            total += res.get("queued", 0)
        except Exception:
            logger.exception("Merge suggestions failed for tenant %s", tid)
    return {"tenants": len(tenant_ids), "queued": total}


async def run_all_research(ctx: dict) -> dict:
    """Weekly research: check stale preferences across all tenants.

    Queries all active tenants from preferences table and runs
    the autonomous research engine for each.

    This is the weekly cron entry point (Sunday 02:00 UTC).
    """
    logger.info("Starting weekly research cycle for all tenants")

    from life_graph.models.db import Preference

    # Find all active tenants with preferences
    async with async_session() as session:
        result = await session.execute(select(Preference.tenant_id).distinct())
        tenant_ids = [row[0] for row in result.fetchall()]

    if not tenant_ids:
        logger.info("No tenants with preferences found, skipping research")
        return {"tenants": 0}

    logger.info("Running research for %d tenants: %s", len(tenant_ids), tenant_ids)

    from life_graph.runtime import get_research_engine

    engine = get_research_engine()

    results = {}
    for tid in tenant_ids:
        try:
            set_tenant_context(tid, "system")
            result = await engine.run_research_cycle(tid)
            results[tid] = result
        except Exception:
            logger.exception("Research failed for tenant %s", tid)
            results[tid] = {"status": "error"}

    return {"tenants": len(tenant_ids), "results": results}


async def run_nightly_self_heal(ctx: dict) -> dict:
    """Nightly self-heal: evaluate + optimize prompts for all tenants.

    Runs at 03:30 UTC daily. Queries distinct tenant_ids from
    eval suites and runs the self-healing pipeline for each.
    """
    from life_graph.config import settings

    if not settings.self_improving_enabled:
        # Traces still accumulate (self_improving_trace_enabled); only the
        # evaluate-and-optimize pass is off.
        return {"skipped": "self_improving_enabled=false"}

    logger.info("Starting nightly self-heal for all tenants")

    from life_graph.runtime import (
        get_eval_service,
        get_optimizer_service,
        get_prompt_version_service,
    )
    from life_graph.self_improving.models import ExtractionTrace
    from life_graph.self_improving.nightly_cron import nightly_self_heal

    # Tenants with extraction traces — the job builds their suites itself, so
    # selecting tenants that already *have* suites would never start it.
    async with async_session() as session:
        result = await session.execute(select(ExtractionTrace.tenant_id).distinct())
        tenant_ids = [row[0] for row in result.fetchall()]

    if not tenant_ids:
        logger.info("No tenants with extraction traces yet, skipping self-heal")
        return {"tenants": 0}

    logger.info("Running self-heal for %d tenants: %s", len(tenant_ids), tenant_ids)

    eval_service = get_eval_service()
    prompt_service = get_prompt_version_service()
    optimizer = get_optimizer_service()

    results = {}
    for tid in tenant_ids:
        try:
            set_tenant_context(tid, "system")
            result = await nightly_self_heal(
                tenant_id=tid,
                session_factory=async_session,
                eval_service=eval_service,
                prompt_service=prompt_service,
                optimizer=optimizer,
            )
            results[tid] = result
        except Exception:
            logger.exception("Self-heal failed for tenant %s", tid)
            results[tid] = {"status": "error"}

    return {"tenants": len(tenant_ids), "results": results}


# ── Watcher Framework (Era 6) ────────────────────────────────────────────────


# ── Watcher dispatch helpers ─────────────────────────────────────────────────


async def _run_lifecycle_watcher(watcher_cls, tenant_id, wconfig, WatchEvent):  # noqa: N803
    """Run a BaseWatcher subclass and return (events, run_id).

    ``BaseWatcher.run()`` persists its own WatcherRun and WatchEvent rows and
    reports only counts, so the events are read back by run_id in order to
    route notifications for them. Returns ``(None, None)`` when the watcher
    skipped itself (no config, disabled, or auto-disabled after 5 consecutive
    failures) — a case the ad-hoc path has no equivalent of.
    """
    watcher = watcher_cls(
        tenant_id=tenant_id,
        session_factory=async_session,
        settings=wconfig.config or {},
    )
    outcome = await watcher.run()

    if outcome.get("status") != "success":
        logger.info(
            "Watcher %s for tenant %s: %s (%s)",
            wconfig.watcher_name,
            tenant_id,
            outcome.get("status"),
            outcome.get("reason", ""),
        )
        return None, None

    run_id = uuid.UUID(outcome["run_id"])
    async with async_session() as session:
        result = await session.execute(
            select(WatchEvent).where(
                WatchEvent.tenant_id == tenant_id,
                WatchEvent.run_id == run_id,
            )
        )
        rows = result.scalars().all()

    events = [
        {
            "id": str(row.id),
            "severity": row.severity,
            "title": row.title,
            "details": row.details,
            "watcher_name": row.watcher_name,
        }
        for row in rows
    ]
    return events, run_id


async def _announce_watcher_events(watcher_name, tenant_id, events, duration_ms, origination):
    """Emit WATCHER_COMPLETED and spawn kernel tasks from actionable findings.

    Shared by both watcher conventions so a BaseWatcher subclass originates
    tasks exactly like an ad-hoc one.
    """
    from life_graph.core.events import EventType, event_bus

    payload = {
        "watcher_name": watcher_name,
        "tenant_id": tenant_id,
        "events_created": len(events),
        "duration_ms": duration_ms,
        "findings": list(events),
    }
    await event_bus.emit(EventType.WATCHER_COMPLETED, payload, source="watcher_framework")

    if origination is not None:
        try:
            await origination.originate(payload)
        except Exception:
            logger.warning(
                "Origination failed for watcher %s / tenant %s",
                watcher_name,
                tenant_id,
                exc_info=True,
            )


async def run_watchers(ctx: dict) -> dict:
    """Hourly cron: run all enabled watchers for all tenants.

    Iterates distinct tenants from watcher configs, runs each
    enabled watcher, stores events, and routes notifications.

    A tenant whose owner pulled the kill switch (``autonomy_stopped``) is
    skipped whole: none of its watchers run, so nothing is stored, notified
    or turned into a task until autonomy is resumed. That includes the
    read-only health checks, because every watcher here routes notifications
    and feeds origination; pausing means "stay quiet and start nothing". If
    the pause flag cannot be read, the tenant is skipped too (fail closed,
    as the kill switch does everywhere).
    """
    logger.info("Starting hourly watcher run for all tenants")

    try:
        from life_graph.watchers.models import WatchConfig, WatcherRun, WatchEvent
    except ImportError:
        logger.warning("Watcher models not available — skipping watcher run")
        return {"status": "skipped", "reason": "models_unavailable"}

    from life_graph.core.events import EventType, event_bus
    from life_graph.runtime import get_watcher_notification_engine
    from life_graph.watchers.agent_transcripts.watcher import AgentTranscriptWatcher
    from life_graph.watchers.app_uptime_watcher import AppUptimeWatcher
    from life_graph.watchers.base import BaseWatcher
    from life_graph.watchers.code_quality_watcher import CodeQualityWatcher
    from life_graph.watchers.dependency_watcher import DependencyWatcher
    from life_graph.watchers.page_monitor_watcher import PageMonitorWatcher
    from life_graph.watchers.server_health_watcher import ServerHealthWatcher
    from life_graph.watchers.tech_radar_watcher import TechRadarWatcher

    # Keyed by WatchConfig.watcher_name — a config naming something absent
    # here is skipped in silence, so every implemented watcher must appear.
    # Two calling conventions coexist:
    #   BaseWatcher subclasses  __init__(tenant_id, session_factory, settings)
    #                           execute() -> None, emits via self.emit_event(),
    #                           and run() owns the whole lifecycle
    #   ad-hoc watchers         __init__(config, session_factory)
    #                           execute() -> list[dict], no lifecycle
    # dispatch_watcher() below handles both.
    # Not here on purpose: tool_watch (watchers/tool_watch_watcher.py) is
    # weekly, run by its own cron (workers/web_research.run_tool_watch).
    watcher_map = {
        ServerHealthWatcher.name: ServerHealthWatcher,
        CodeQualityWatcher.name: CodeQualityWatcher,
        DependencyWatcher.name: DependencyWatcher,
        TechRadarWatcher.name: TechRadarWatcher,
        PageMonitorWatcher.name: PageMonitorWatcher,
        AppUptimeWatcher.name: AppUptimeWatcher,
        AgentTranscriptWatcher.name: AgentTranscriptWatcher,
    }

    notification_engine = get_watcher_notification_engine()

    # Watcher → task origination: actionable findings become kernel tasks.
    # Called directly (not via EventBus) because the cron runs in the ARQ
    # worker and the Redis bridge is publish-only — an API-process subscriber
    # would never receive worker-emitted events.
    try:
        from life_graph.runtime import get_process_manager
        from life_graph.watchers.origination import TaskOriginationService

        origination = TaskOriginationService(get_process_manager())
    except Exception:
        logger.warning("Task origination unavailable — findings won't spawn tasks", exc_info=True)
        origination = None

    # Find all tenants with watcher configs
    async with async_session() as session:
        result = await session.execute(select(WatchConfig.tenant_id).distinct())
        tenant_ids = [row[0] for row in result.fetchall()]

    if not tenant_ids:
        logger.info("No tenants with watcher configs found")
        return {"tenants": 0}

    total_events = 0
    results = {}

    for tid in tenant_ids:
        set_tenant_context(tid, "system")

        if await autonomy_stopped(tid):
            logger.warning("Watchers skipped for tenant %s: autonomy is paused (kill switch)", tid)
            results[tid] = {"events": 0, "skipped": "autonomy_paused"}
            continue

        async with async_session() as session:
            result = await session.execute(
                select(WatchConfig).where(
                    WatchConfig.tenant_id == tid,
                    WatchConfig.enabled == True,  # noqa: E712
                )
            )
            configs = result.scalars().all()

        tenant_events = 0

        for wconfig in configs:
            watcher_cls = watcher_map.get(wconfig.watcher_name)
            if watcher_cls is None:
                continue

            # Create run record
            import time

            run_id = uuid.uuid4()
            t_start = time.monotonic()

            # BaseWatcher subclasses own their whole lifecycle — config load,
            # enabled + auto-disable checks, WatcherRun record, event
            # persistence. Running the ad-hoc path over them would duplicate
            # the run record and call an execute() that returns None.
            if issubclass(watcher_cls, BaseWatcher):
                events, run_id = await _run_lifecycle_watcher(watcher_cls, tid, wconfig, WatchEvent)
                if events is None:  # skipped by its own preconditions
                    continue
                for evt_data in events:
                    await notification_engine.route_event(tid, evt_data)
                tenant_events += len(events)
                await _announce_watcher_events(
                    wconfig.watcher_name,
                    tid,
                    events,
                    (time.monotonic() - t_start) * 1000,
                    origination,
                )
                continue

            async with async_session() as session:
                run = WatcherRun(
                    id=run_id,
                    tenant_id=tid,
                    watcher_name=wconfig.watcher_name,
                    status="running",
                    started_at=datetime.now(UTC),
                )
                session.add(run)
                await session.commit()

            try:
                watcher = watcher_cls(
                    config=wconfig.config or {},
                    session_factory=async_session,
                )
                events = await watcher.execute()

                # Store events
                for evt_data in events:
                    event_id = uuid.uuid4()
                    async with async_session() as session:
                        event = WatchEvent(
                            id=event_id,
                            tenant_id=tid,
                            watcher_name=wconfig.watcher_name,
                            severity=evt_data.get("severity", "info"),
                            title=evt_data.get("title", ""),
                            details=evt_data.get("details", ""),
                            run_id=run_id,
                        )
                        session.add(event)
                        await session.commit()

                    # Route notification. WatcherNotification.event_id is NOT
                    # NULL and FKs to watch_events.id, but watcher event dicts
                    # carry no id of their own — hand over the row we just
                    # wrote, or the notification cannot be persisted.
                    evt_data["id"] = str(event_id)
                    await notification_engine.route_event(tid, evt_data)

                duration_ms = (time.monotonic() - t_start) * 1000

                async with async_session() as session:
                    await session.execute(
                        update(WatcherRun)
                        .where(WatcherRun.id == run_id)
                        .values(
                            status="success",
                            completed_at=datetime.now(UTC),
                            events_generated=len(events),
                            duration_ms=duration_ms,
                        )
                    )
                    await session.commit()

                tenant_events += len(events)

                completed_payload = {
                    "watcher_name": wconfig.watcher_name,
                    "tenant_id": tid,
                    "events_created": len(events),
                    "duration_ms": duration_ms,
                    # Findings carried so downstream origination can act on
                    # them (actionable ones become tasks).
                    "findings": list(events),
                }
                await event_bus.emit(
                    EventType.WATCHER_COMPLETED,
                    completed_payload,
                    source="watcher_framework",
                )

                # Spawn kernel tasks from actionable findings.
                if origination is not None:
                    try:
                        await origination.originate(completed_payload)
                    except Exception:
                        logger.warning(
                            "Origination failed for watcher %s / tenant %s",
                            wconfig.watcher_name,
                            tid,
                            exc_info=True,
                        )

            except Exception as e:
                logger.exception(
                    "Watcher %s failed for tenant %s",
                    wconfig.watcher_name,
                    tid,
                )
                async with async_session() as session:
                    await session.execute(
                        update(WatcherRun)
                        .where(WatcherRun.id == run_id)
                        .values(
                            status="failed",
                            completed_at=datetime.now(UTC),
                            error=str(e),
                        )
                    )
                    await session.commit()

                await event_bus.emit(
                    EventType.WATCHER_FAILED,
                    {
                        "watcher_name": wconfig.watcher_name,
                        "tenant_id": tid,
                        "error": str(e),
                    },
                    source="watcher_framework",
                )

        results[tid] = {"events": tenant_events}
        total_events += tenant_events

    logger.info(
        "Watcher run complete: %d tenants, %d total events",
        len(tenant_ids),
        total_events,
    )

    return {
        "tenants": len(tenant_ids),
        "total_events": total_events,
        "results": results,
    }


async def run_daily_digest(ctx: dict) -> dict:
    """Daily cron (08:00 UTC): generate daily digests for all tenants."""
    logger.info("Starting daily digest generation for all tenants")

    try:
        from life_graph.watchers.models import WatchConfig
    except ImportError:
        logger.warning("Watcher models not available — skipping digest")
        return {"status": "skipped"}

    from life_graph.runtime import get_digest_generator

    digest_gen = get_digest_generator()

    async with async_session() as session:
        result = await session.execute(select(WatchConfig.tenant_id).distinct())
        tenant_ids = [row[0] for row in result.fetchall()]

    results = {}
    for tid in tenant_ids:
        try:
            set_tenant_context(tid, "system")
            result = await digest_gen.generate_daily(tid)
            results[tid] = result
        except Exception:
            logger.exception("Digest generation failed for tenant %s", tid)
            results[tid] = {"status": "error"}

    return {"tenants": len(tenant_ids), "results": results}


# ── Autonomous AI (Era 8) ────────────────────────────────────────────────


async def decay_trust_scores(ctx: dict) -> dict:
    """Nightly cron (05:00 UTC): decay trust scores for inactive agents.

    Queries all tenants with trust scores and applies time-based decay.

    Note the imports: TrustScore lives in ``autonomy.models``, and the method
    is ``decay_all`` (not ``decay_scores``). Both were wrong here, and both
    failures were swallowed — the job reported "skipped" or
    "decay_not_implemented" every night and never decayed anything. They are
    no longer guarded: if the model cannot be imported the job should fail
    loudly rather than report a successful no-op.
    """
    logger.info("Starting nightly trust score decay")

    from life_graph.autonomy.models import TrustScore
    from life_graph.autonomy.trust.service import TrustScoreService

    # Find all tenants with trust scores
    async with async_session() as session:
        result = await session.execute(select(TrustScore.tenant_id).distinct())
        tenant_ids = [row[0] for row in result.fetchall()]

    if not tenant_ids:
        logger.info("No tenants with trust scores found")
        return {"tenants": 0}

    results = {}
    total = 0
    for tid in tenant_ids:
        try:
            set_tenant_context(tid, "system")
            # decay_all() only flushes; the session must be committed here or
            # the recalculated scores are discarded when it closes.
            async with async_session() as session:
                count = await TrustScoreService(session).decay_all(tid)
                await session.commit()
            results[tid] = {"decayed": count}
            total += count
        except Exception:
            logger.exception("Trust decay failed for tenant %s", tid)
            results[tid] = {"status": "error"}

    logger.info("Trust decay: %d tenants, %d scores decayed", len(tenant_ids), total)
    return {"tenants": len(tenant_ids), "decayed": total, "results": results}


async def _close_settled_review_notices(approval_service) -> int:
    """services/dev/review_notices.py: "review task X" notices of settled tasks."""
    try:
        return await review_notices.sweep(async_session, approval_service)
    except Exception:
        logger.exception("Closing review notices of settled tasks failed")
        return 0


async def check_approval_timeouts(ctx: dict) -> dict:
    """Every 5 minutes: end passed notify-before windows (handed to the owner,
    never auto-approved), mark old entries stale, close feed copies the
    queue left pending, and mark "review task X" notices obsolete once task X
    is settled (never approved)."""
    logger.info("Checking approval timeouts")

    from life_graph.config import settings
    from life_graph.runtime import get_approval_service

    try:
        approval_service = get_approval_service()
        expired = await approval_service.check_expirations()
        stale = await approval_service.expire_stale(settings.autonomy_approval_stale_days)
        reconciled = await approval_service.reconcile_feed_copies()
        obsolete = await _close_settled_review_notices(approval_service)
        logger.info(
            "Approval timeout check: %d windows passed, %d stale, %d feed copies closed, "
            "%d review notices of settled tasks closed",
            expired,
            stale,
            reconciled,
            obsolete,
        )
        return {
            "expired_count": expired,
            "stale_count": stale,
            "reconciled_count": reconciled,
            "obsolete_review_count": obsolete,
        }
    except Exception:
        logger.exception("Approval timeout check failed")
        return {"status": "error"}


async def send_approval_escalations(ctx: dict) -> dict:
    """Every 30 minutes: send escalation notifications for pending approvals."""
    logger.info("Sending approval escalations")

    from life_graph.runtime import get_approval_service

    try:
        approval_service = get_approval_service()
        escalated = await approval_service.send_escalations()
        logger.info("Escalation check: %d escalated", escalated)
        return {"escalated_count": escalated}
    except Exception:
        logger.exception("Approval escalation check failed")
        return {"status": "error"}


# ── Capture Spine: Daily Brief (Phase G) ─────────────────────────────────


async def run_daily_brief(ctx: dict) -> dict:
    """Daily cron: compose the daily brief for every active tenant.

    Composition runs the interview expire sweep + generation first, then
    bundles held notifications, capture summary, and watcher digest into
    a single notification. Tenants with no content get no brief.
    """
    logger.info("Starting daily brief composition for all tenants")

    from life_graph.core.events import event_bus
    from life_graph.models.db import TenantConfig
    from life_graph.services.brief import BriefComposer

    async with async_session() as session:
        result = await session.execute(
            select(TenantConfig.tenant_id).where(TenantConfig.status == "active")
        )
        tenant_ids = [row[0] for row in result.fetchall()]

    composer = BriefComposer(async_session, event_bus)
    results: dict[str, dict] = {}
    composed = 0
    for tid in tenant_ids:
        try:
            set_tenant_context(tid, "system")
            brief = await composer.compose_daily(tid)
            if brief:
                composed += 1
                results[tid] = {"status": "composed", "id": brief["id"]}
            else:
                results[tid] = {"status": "silent"}
        except Exception:
            logger.exception("Brief composition failed for tenant %s", tid)
            results[tid] = {"status": "error"}

    logger.info("Daily brief run: %d/%d tenants briefed", composed, len(tenant_ids))
    return {"tenants": len(tenant_ids), "composed": composed, "results": results}


# ── Assistant: daily reminders (documents, budgets, invoices) ────────────


async def run_assistant_daily(ctx: dict) -> dict:
    """Daily cron, an hour before the brief: send due assistant reminders.

    docs/specs/assistant-capabilities.md. services/assistant_daily.py walks
    each feature (document expiry, budgets, overdue invoices) for every
    tenant that has rows, so the reminders are held for the brief.
    """
    from life_graph.runtime import get_notification_engine
    from life_graph.services.assistant_daily import run_daily

    report = await run_daily(async_session, get_notification_engine())
    logger.info("Assistant daily sweep: %s", report)
    return report


# ── Judgment Engine: Nightly Recalibration ───────────────────────────────


async def run_nightly_calibration(ctx: dict) -> dict:
    """Nightly cron: write calibration snapshots for every tenant with outcomes.

    Pure math over resolved predictions, no LLM. A tenant below 20 resolved
    predictions gets no snapshot (the API reports progress instead). Nothing
    ran this before, so ``calibration_snapshots`` stayed empty and the
    advisor's "your calibration" section always said there was no data.
    """
    from life_graph.core.events import event_bus
    from life_graph.models.db import Prediction
    from life_graph.services.calibration import RESOLVED_OUTCOMES, CalibrationService

    async with async_session() as session:
        result = await session.execute(
            select(Prediction.tenant_id).where(Prediction.outcome.in_(RESOLVED_OUTCOMES)).distinct()
        )
        tenant_ids = [row[0] for row in result.fetchall()]

    results: dict[str, dict] = {}
    for tid in tenant_ids:
        try:
            set_tenant_context(tid, "system")
            async with async_session() as session:
                results[tid] = await CalibrationService(session, event_bus).recompute(tid)
                await session.commit()
        except Exception:
            logger.exception("Calibration failed for tenant %s", tid)
            results[tid] = {"status": "error"}

    written = sum(len(r.get("written", [])) for r in results.values())
    logger.info("Nightly calibration: %d tenants, %d snapshots", len(tenant_ids), written)
    return {"tenants": len(tenant_ids), "snapshots": written, "results": results}


# ── Judgment Engine: Monthly Failure-Pattern Mining (Phase H) ────────────


async def failure_pattern_mining(ctx: dict) -> dict:
    """Monthly cron: mine recurring failure patterns from resolved decisions.

    One LLM pass per tenant over failed decisions (incorrect predictions or
    reversed/superseded decisions). Patterns are stored as ``failure_pattern``
    memories only when they cite >=3 decision instances (else dropped).
    """
    logger.info("Starting monthly failure-pattern mining for all tenants")

    from life_graph.models.db import TenantConfig
    from life_graph.services.failure_mining import FailurePatternMiner
    from life_graph.services.llm.client import LMStudioClient

    async with async_session() as session:
        result = await session.execute(
            select(TenantConfig.tenant_id).where(TenantConfig.status == "active")
        )
        tenant_ids = [row[0] for row in result.fetchall()]

    miner = FailurePatternMiner(session_factory=async_session, llm=LMStudioClient())
    results: dict[str, dict] = {}
    total_stored = 0
    for tid in tenant_ids:
        try:
            set_tenant_context(tid, "system")
            summary = await miner.run(tid)
            total_stored += summary.get("patterns_stored", 0)
            results[tid] = summary
        except Exception:
            logger.exception("Failure mining failed for tenant %s", tid)
            results[tid] = {"status": "error"}

    logger.info(
        "Failure-pattern mining: %d tenants, %d patterns stored",
        len(tenant_ids),
        total_stored,
    )
    return {"tenants": len(tenant_ids), "patterns_stored": total_stored, "results": results}


# ── Ambient Advisory Roles: Scheduler Ticker ─────────────────────────────


async def tick_scheduled_jobs(ctx: dict) -> dict:
    """Per-minute cron: fire every kernel ScheduledJob whose next_run_at has passed.

    Uses the ProcessManager singleton belonging to THIS worker (advisory tasks
    then run + emit TASK_COMPLETED here, where the findings bridge is subscribed).
    Each job is fired in isolation so one failure never blocks the rest.

    Args:
        ctx: ARQ context (unused; required by the ARQ task signature).

    Returns:
        Dict with counts of due, fired, and failed jobs.
    """
    scheduler = get_scheduler_service()
    due = await scheduler.get_due_jobs(None)
    fired = 0
    failed = 0
    for job in due:
        try:
            set_tenant_context(job["tenant_id"], "system")
            from life_graph.services import scheduled_asks

            override = None
            tool_override = None
            session_id = None
            if scheduled_asks.is_ask(job):
                # The owner's own ask, as a turn of the chat it was set in.
                override, session_id = scheduled_asks.turn_input(job)
            elif job["agent_name"] in AMBIENT_ADVISORY:
                override = await build_ambient_input(
                    job["agent_name"], job.get("input") or {}, job["tenant_id"]
                )
            elif job["agent_name"] in AMBIENT_ACTION:
                override = await build_ambient_input(
                    job["agent_name"], job.get("input") or {}, job["tenant_id"]
                )
                tool_override = AMBIENT_ACTION_READONLY_TOOLS
            # Scheduled runs report through notifications that can leave the
            # machine (Telegram, Web Push), so connector data they read is
            # rendered for a cloud audience whatever model runs them. The
            # tasks fire_job spawns inherit this context.
            with audience(CLOUD):
                await scheduler.fire_job(
                    job["tenant_id"],
                    job["id"],
                    input_override=override,
                    tool_override=tool_override,
                    session_id=session_id,
                )
            fired += 1
        except Exception:
            logger.exception("tick_scheduled_jobs: fire failed for job %s", job.get("id"))
            failed += 1
    if due:
        logger.info("tick_scheduled_jobs: %d fired, %d failed", fired, failed)
    return {"due": len(due), "fired": fired, "failed": failed}


async def sync_dev_task_prs(ctx: dict) -> dict:
    """Every 15 min: settle agent PRs merged/closed on GitHub, pull review comments.

    See ``life_graph/services/dev/outcomes.py``. Outcomes recorded from the
    approvals feed are handled by its event subscriber; this catches what
    happens on GitHub directly.
    """
    from life_graph.core.events import event_bus
    from life_graph.drivers.dispatcher import TaskDispatcher
    from life_graph.services.approvals import flag_stale_claims, retry_auto_merges
    from life_graph.services.dev.outcomes import settle_local_merges, sync_all

    # Approvals whose attempt died mid-way: marked "unknown", owner told.
    try:
        stale = await flag_stale_claims(async_session)
    except Exception:
        logger.warning("Stale approval-claim sweep failed", exc_info=True)
        stale = -1
    # First, so a PR that auto-merges now is settled by this same sync.
    try:
        async with pr_turn(wait_seconds=300) as mine:
            retried = await retry_auto_merges(async_session) if mine else {"tried": 0, "merged": 0}
    except Exception:  # never let a retry failure stop the sync itself
        logger.warning("Auto-merge retry failed", exc_info=True)
        retried = {"tried": 0, "merged": 0, "error": True}
    # Clash fixes of hands-free projects whose push was cut short by a restart.
    try:
        await TaskDispatcher(session_factory=async_session, event_bus=event_bus).retry_alone(
            async_session
        )
    except Exception:
        logger.warning("Retry of clash fixes failed", exc_info=True)
    # Local-mode merges whose outcome was never recorded (no GitHub involved).
    try:
        local = await settle_local_merges(async_session)
    except Exception:
        logger.warning("Local merge outcome sweep failed", exc_info=True)
        local = [{"error": True}]
    result = await sync_all(async_session)
    result["local_merges_settled"] = len([r for r in local if r.get("outcome")])
    result["auto_merge_retry"] = retried
    result["stale_claims_flagged"] = stale
    logger.info("Dev PR sync: %s", {k: v for k, v in result.items() if k != "reports"})
    return result


async def run_skills_bench(ctx: dict) -> dict:
    """Every 15 min: the skills benchmark (services/skills/bench.py).

    Grades finished benchmark runs, applies the admission test and the decision
    rule, and queues at most one new run within the weekly caps -- never in the
    night-shift hours, never ahead of other dev work. For each tenant that
    registered the benchmark project.
    """
    async with async_session() as session:
        tenants = sorted(
            {
                t
                for (t,) in (
                    await session.execute(
                        select(Project.tenant_id).where(
                            Project.name == settings.skills_bench_project,
                            Project.is_active.is_(True),
                        )
                    )
                ).all()
            }
        )
    out: dict = {}
    for tenant_id in tenants:
        try:
            out[tenant_id] = await skills_bench.tick(async_session, tenant_id)
        except Exception:
            logger.warning("Skills bench failed for %s", tenant_id, exc_info=True)
            out[tenant_id] = {"error": True}
    return out


async def poll_pr_feedback(ctx: dict) -> dict:
    """Every 5 min: the PR feedback loop (Phase 4b; off unless driver_pr_feedback_enabled).

    Reads each watched PR with gh (read only) once its poll interval passed
    and hands new failing checks, review comments and conflicts back to the
    task through continue_task. See ``life_graph/services/dev/pr_watch.py``.
    """
    from life_graph.services.dev.pr_watch import poll

    async with pr_turn(wait_seconds=120) as mine:
        result = await poll(async_session) if mine else {"enabled": True, "skipped": "busy"}
    if result.get("enabled"):
        logger.info("PR feedback poll: %s", result)
    return result


async def run_nightly_dev_suggestions(ctx: dict) -> dict:
    """21:00 UTC (02:30 IST): queue dev tasks for opted-in projects' findings.

    The tasks run in the API process's queue runner, one at a time, so the
    morning brings PR approvals rather than an overloaded GPU at night.
    """
    from life_graph.services.dev.suggestions import run_nightly

    return await run_nightly(async_session)


async def learn_project_task(
    ctx: dict, tenant_id: str, project_id: str, authors: list[str] | None = None
) -> dict:
    """Mine a project's git history/config/code and sync findings as preferences.

    ``POST /kernel/projects/{id}/learn`` used to run this inline and block
    the response for the whole analysis — several minutes for a real repo's
    git history (life-graph itself: ~3 min). It now enqueues this job and
    returns immediately; the caller reads the outcome from the ``job_runs``
    row this creates (``GET /admin/jobs?tenant_id=...``, ``job_name`` ==
    "project_learn").
    """
    from life_graph.runtime import get_preference_store, get_project_registry
    from life_graph.services.dev.project_learning import learn_project

    set_tenant_context(tenant_id, "system")
    job_id = uuid.uuid4()
    async with async_session() as session:
        session.add(
            JobRun(
                id=job_id,
                tenant_id=tenant_id,
                job_name="project_learn",
                status="running",
                started_at=datetime.now(UTC),
                result={"project_id": project_id},
            )
        )
        await session.commit()

    try:
        registry = get_project_registry()
        project = await registry.get_by_id(tenant_id, project_id)
        if not project or not project.get("is_active"):
            raise ValueError(f"project {project_id} not found or inactive")

        result_data = await learn_project(
            get_preference_store(), tenant_id, project, authors=authors
        )

        async with async_session() as session:
            await session.execute(
                update(JobRun)
                .where(JobRun.id == job_id)
                .values(status="success", completed_at=datetime.now(UTC), result=result_data)
            )
            await session.commit()

        logger.info("Learned project %s (tenant %s): %s", project_id, tenant_id, result_data)
        return result_data

    except Exception as e:
        async with async_session() as session:
            await session.execute(
                update(JobRun)
                .where(JobRun.id == job_id)
                .values(status="failed", completed_at=datetime.now(UTC), error=str(e))
            )
            await session.commit()

        logger.exception("Project learn failed for %s (tenant %s)", project_id, tenant_id)
        raise


# ── Connectors: calendar / email sync (docs/specs/connectors.md) ─────────


async def sync_connectors(ctx: dict) -> dict:
    """Every 5 min: sync each enabled connector account whose interval has elapsed.

    Accounts marked ``reauth_needed`` are skipped until the user reconnects;
    failures back off per account (``connectors/runtime.py``).
    """
    from life_graph.config import settings

    if not settings.connectors_enabled:
        return {"status": "disabled"}
    from life_graph.connectors.assist import prepare_meetings
    from life_graph.connectors.runtime import get_runtime

    results = await get_runtime().sync_due()
    try:
        prepped = await prepare_meetings()
    except Exception:
        logger.exception("Meeting prep failed")
        prepped = 0
    return {"synced": len(results), "prepped": prepped, "results": results}


async def purge_connector_items(ctx: dict) -> dict:
    """Nightly: connector retention (old mail, past/far-future events, disabled accounts)."""
    from life_graph.connectors.runtime import get_runtime

    return {"purged": await get_runtime().purge()}

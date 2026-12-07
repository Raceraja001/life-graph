"""Build, store and deliver the morning report."""

from __future__ import annotations

import logging
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from life_graph.config import settings
from life_graph.services import sandbox_images
from life_graph.services.dev import model_health
from life_graph.services.dev.automation.clock import local_parts
from life_graph.services.dev.automation.settings import parse_hhmm, tenant_zone
from life_graph.services.dev.automation.store import SqlStore
from life_graph.services.dev.automation.wiring import EventNotifier
from life_graph.services.memory import write_guard
from life_graph.services.morning_report import collect, external, stale_prs, store
from life_graph.services.morning_report.compose import compose
from life_graph.storage.database import async_session
from life_graph.workers.runtime_health import _alert_tenants

if TYPE_CHECKING:
    from pathlib import Path

    from life_graph.services.sandbox_images import Runner

logger = logging.getLogger(__name__)

WINDOW = timedelta(hours=24)
TITLE = "Morning report"
#: Where a tap on the push opens (the cockpit's home shows the report card).
OPEN_URL = "/"


async def _safe(what: str, coro: Any, default: Any) -> Any:
    try:
        return await coro
    except Exception:  # noqa: BLE001 — one unreadable part never stops the report
        logger.warning("morning report: could not read %s", what, exc_info=True)
        return default


async def build(
    tenant_id: str,
    *,
    now: datetime | None = None,
    trigger: str = "scheduled",
    runner: Runner | None = None,
    repo: Path | None = None,
) -> dict[str, Any]:
    """The report for the 24 hours before *now* (not stored, not sent)."""
    now = now or datetime.now(UTC)
    since = now - WINDOW
    run = runner or sandbox_images.cli_runner
    auto = SqlStore(async_session)
    doc = await auto.get_settings(tenant_id)
    zone = tenant_zone(doc.timezone)
    async with async_session() as session:
        counts, failed_tasks, tasks = await _safe(
            "the night shift",
            collect.night_shift_facts(session, tenant_id, since),
            (
                dict.fromkeys(
                    ("merged", "waiting", "failed", "dismissed", "no_changes", "queued"), 0
                ),
                [],
                {},
            ),
        )
        checks = await _safe(
            "scheduled jobs",
            collect.health_check_facts(session, tenant_id, doc, tasks, since),
            [],
        )
        keep = await _safe(
            "the keep sample",
            collect.keep_sample_facts(session, tenant_id, now),
            {"due": False, "unanswered": 0},
        )
        write_caps = await _safe(
            "write caps", write_guard.held_facts(session, tenant_id, since), []
        )
        paths = await _safe("projects", collect.project_paths(session, tenant_id), [])
        skills = await _safe(
            "skills", collect.skills_facts(session, tenant_id, since), {"changes": [], "acks": []}
        )
        quality = await _safe("quality trends", collect.quality_facts(session, tenant_id), [])
        local_coding = (
            await _safe("local coding", collect.local_coding_facts(session, tenant_id, since), None)
            if settings.driver_local_coding_enabled
            else None
        )
    states = await _safe("breakers", auto.list_breakers(tenant_id), [])
    # A model that is down has its own line: it is fixed, not reset.
    breakers = collect.breaker_facts(
        [b for b in states if not b.key.startswith(model_health.KEY_PREFIX)], since
    )
    models_down = model_health.report_facts(states)
    releases = await _safe(
        "releases", collect.release_facts(run, repo or sandbox_images.repo_dir(), since), []
    )
    images = await _safe("sandbox images", sandbox_images.health_view(), {"status": "unknown"})
    days = int(settings.morning_report_stale_pr_days)
    agent_prs = (
        await _safe(
            "agent PRs",
            stale_prs.stale_pr_facts(run, paths, now, days),
            {"days": days, "prs": []},
        )
        if days > 0
        else {"days": 0, "prs": []}
    )
    try:
        outside = external.external_check_facts(now)
    except Exception:  # noqa: BLE001 — one unreadable part never stops the report
        logger.warning("morning report: could not read external checks", exc_info=True)
        outside = []
    facts = {
        "night_shift": counts,
        "failed_tasks": failed_tasks,
        "questions": collect.question_facts(tasks),
        "breakers": breakers,
        "models_down": models_down,
        "write_caps": write_caps,
        "health_checks": checks,
        "releases": releases,
        "images": {
            "status": images.get("status", "unknown"),
            "missing": list(images.get("missing") or []),
            "total": int(images.get("total") or 0),
        },
        "keep_sample": keep,
        "external_checks": outside,
        "agent_prs": agent_prs,
        "skills": skills,
        "quality": quality,
        "local_coding": local_coding,
    }
    words = compose(facts)
    return {
        "date": local_parts(now, zone).date,
        "trigger": trigger,
        "window": {"from": since.isoformat(), "to": now.isoformat()},
        "timezone": str(zone),
        **words,
        "night_shift": counts,
        "breakers": breakers,
        "models_down": models_down,
        "write_caps": write_caps,
        "health_checks": [{k: v for k, v in c.items() if k != "bad"} for c in checks],
        "releases": releases,
        "images": facts["images"],
        "keep_sample": keep,
        "external_checks": outside,
        "agent_prs": agent_prs,
        "skills": skills,
        "quality": quality,
        "local_coding": local_coding,
        "delivered": False,
    }


async def deliver(tenant_id: str, report: dict[str, Any]) -> None:
    """As an automation notice: a notification, Web Push and Telegram (when paired)."""
    body = "\n".join([*report["lines"], *(f"Needs you: {n}" for n in report["needs_you"])])
    await EventNotifier().publish(
        tenant_id,
        kind="morning_report",
        title=f"{TITLE}: {report['summary']}"[:500],
        body=body,
        data={"report_id": report["id"], "date": report["date"], "url": OPEN_URL},
    )


async def run(
    tenant_id: str, *, trigger: str = "manual", send: bool = True, now: datetime | None = None
) -> dict[str, Any]:
    """Build, store and (when *send*) deliver one report now."""
    now = now or datetime.now(UTC)
    report = await build(tenant_id, now=now, trigger=trigger)
    async with async_session() as session:
        saved = await store.save(session, tenant_id, report, now)
        await session.commit()
    if send:
        await _deliver_and_mark(tenant_id, saved)
    return saved


async def _deliver_and_mark(tenant_id: str, saved: dict[str, Any]) -> None:
    try:
        await deliver(tenant_id, saved)
    except Exception:  # noqa: BLE001 — stored either way
        logger.warning("morning report: delivery failed", exc_info=True)
        return
    async with async_session() as session:
        await store.mark_delivered(session, tenant_id, saved["id"])
        await session.commit()
    saved["delivered"] = True


async def tenants(now: datetime) -> list[str]:
    configured = [t.strip() for t in settings.morning_report_tenants.split(",") if t.strip()]
    if configured:
        return configured
    async with async_session() as session:
        return await _alert_tenants(session, now)


async def tick(now: datetime | None = None) -> dict[str, Any]:
    """Make today's scheduled report for each tenant whose local time has come."""
    if not settings.morning_report_enabled:
        return {"status": "off"}
    at = parse_hhmm(settings.morning_report_time)
    if at is None:
        logger.warning("morning_report_time %r is not HH:MM", settings.morning_report_time)
        return {"status": "bad_time"}
    now = now or datetime.now(UTC)
    auto = SqlStore(async_session)
    out: dict[str, Any] = {}
    for tenant_id in await tenants(now):
        try:
            doc = await auto.get_settings(tenant_id)
            today = local_parts(now, tenant_zone(doc.timezone))
            if today.minutes < at:
                out[tenant_id] = "not yet"
                continue
            async with async_session() as session:
                await store.lock(session, tenant_id)
                if await store.has_scheduled(session, tenant_id, today.date):
                    out[tenant_id] = "done"
                    continue
                report = await build(tenant_id, now=now, trigger="scheduled")
                saved = await store.save(session, tenant_id, report, now)
                await session.commit()
            await _deliver_and_mark(tenant_id, saved)
            out[tenant_id] = "sent" if saved.get("delivered") else "stored"
        except Exception as exc:  # noqa: BLE001 — one tenant never stops the rest
            logger.exception("morning report failed for %s", tenant_id)
            out[tenant_id] = f"error: {str(exc)[:200]}"
    return out

"""The morning report (services/morning_report): latest, history, run now.

Prefix: /kernel/reports. The worker makes one a day at morning_report_time
owner-local; ``POST /kernel/reports/morning/run`` makes one now (stored as
``trigger = manual``; today's scheduled report still comes).
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Query

from life_graph.api.responses import success_response
from life_graph.core.tenant import get_current_tenant_id
from life_graph.services.morning_report import service, store
from life_graph.storage.database import async_session

router = APIRouter(prefix="/kernel/reports", tags=["kernel"])


@router.get("/morning", summary="The latest morning report, or a short history of them")
async def morning_reports(
    latest: bool = Query(False, description="Only the newest report: data.report (or null)"),
    limit: int = Query(14, ge=1, le=store.HISTORY_MAX),
) -> dict[str, Any]:
    """``?latest=1`` → ``{"report": Report | null}``; otherwise ``{"items":
    [Report]}``, newest first. A report has ``date`` (owner-local), ``summary``,
    ``lines``, ``needs_you`` (text), ``needs_you_items`` (the same, each with
    ``{kind, id?, label}``: where a tap goes, see morning_report/compose.py) and
    the facts behind them: ``night_shift``, ``breakers``, ``health_checks``,
    ``releases``, ``images``, ``keep_sample``, ``external_checks``."""
    tenant_id = get_current_tenant_id()
    async with async_session() as session:
        items = await store.history(session, tenant_id, 1 if latest else limit)
    if latest:
        return success_response(data={"report": items[0] if items else None})
    return success_response(data={"items": items})


@router.get("/morning/{report_id}", summary="One stored morning report")
async def morning_report(report_id: str) -> dict[str, Any]:
    async with async_session() as session:
        report = await store.get(session, get_current_tenant_id(), report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="No such morning report")
    return success_response(data={"report": report})


@router.post("/morning/run", summary="Build, store and send a morning report now")
async def run_morning_report(
    send: bool = Query(True, description="Also deliver it (notification, push, Telegram)"),
) -> dict[str, Any]:
    report = await service.run(get_current_tenant_id(), trigger="manual", send=send)
    return success_response(data={"report": report})

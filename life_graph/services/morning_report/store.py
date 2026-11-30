"""Stored morning reports: one ``job_runs`` row each (``job_name = morning_report``).

No new table: ``job_runs`` already records background job executions per
tenant, with a JSONB ``result``. The report is that result.
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING, Any

from sqlalchemy import select, text

from life_graph.models.tenancy import JobRun

if TYPE_CHECKING:
    from datetime import datetime

    from sqlalchemy.ext.asyncio import AsyncSession

JOB_NAME = "morning_report"
HISTORY_MAX = 60


def _dump(row: JobRun) -> dict[str, Any]:
    return {**(row.result or {}), "id": str(row.id), "created_at": row.created_at.isoformat()}


async def lock(session: AsyncSession, tenant_id: str) -> None:
    """One report at a time per tenant (transaction-scoped advisory lock)."""
    await session.execute(
        text("SELECT pg_advisory_xact_lock(hashtext(:k))"), {"k": f"morning-report:{tenant_id}"}
    )


async def has_scheduled(session: AsyncSession, tenant_id: str, date: str) -> bool:
    """Whether today's scheduled report was already made (a manual one doesn't count)."""
    row = (
        await session.execute(
            select(JobRun.id)
            .where(
                JobRun.tenant_id == tenant_id,
                JobRun.job_name == JOB_NAME,
                JobRun.result["date"].astext == date,
                JobRun.result["trigger"].astext == "scheduled",
            )
            .limit(1)
        )
    ).scalar_one_or_none()
    return row is not None


async def save(
    session: AsyncSession, tenant_id: str, report: dict[str, Any], now: datetime
) -> dict[str, Any]:
    row = JobRun(
        id=uuid.uuid4(),
        tenant_id=tenant_id,
        job_name=JOB_NAME,
        status="success",
        started_at=now,
        completed_at=now,
        result=report,
        created_at=now,
    )
    session.add(row)
    await session.flush()
    return _dump(row)


async def mark_delivered(session: AsyncSession, tenant_id: str, report_id: str) -> None:
    row = await session.get(JobRun, uuid.UUID(report_id))
    if row is not None and row.tenant_id == tenant_id:
        row.result = {**(row.result or {}), "delivered": True}


async def history(session: AsyncSession, tenant_id: str, limit: int = 14) -> list[dict[str, Any]]:
    rows = (
        (
            await session.execute(
                select(JobRun)
                .where(JobRun.tenant_id == tenant_id, JobRun.job_name == JOB_NAME)
                .order_by(JobRun.created_at.desc())
                .limit(max(1, min(limit, HISTORY_MAX)))
            )
        )
        .scalars()
        .all()
    )
    return [_dump(r) for r in rows]


async def get(session: AsyncSession, tenant_id: str, report_id: str) -> dict[str, Any] | None:
    try:
        pk = uuid.UUID(report_id)
    except ValueError:
        return None
    row = await session.get(JobRun, pk)
    if row is None or row.tenant_id != tenant_id or row.job_name != JOB_NAME:
        return None
    return _dump(row)

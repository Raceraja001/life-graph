"""Answer the owner's question about their agents, from the live records only.

race-app docs/specs/PET_BOT.md. Reads tasks, failed checks and pending
decisions; writes nothing, holds no tools, and keeps neither the question nor
the answer. The ready-made questions never reach a model; a typed one goes to
the local model only (``chat_local_only``), and its answer is checked against
the facts before it is shown (ask_model.checked).
"""

from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.config import settings
from life_graph.models.db import Approval, Project, VerificationRun
from life_graph.services.dev import ask_answers, ask_check, ask_facts, ask_model, tasks
from life_graph.services.dev.failure_causes import failed_verifiers

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

#: Enough for a week at the daily cap of 50 hands-free changes.
TASKS_READ = 400
#: The owner waits in front of the chat; past this it says so (AC-7).
MODEL_SECONDS = 28.0
TOO_LONG = "That took too long. Try again, or use one of the ready-made questions."
MODEL_OFF = "The local model isn't answering right now. The ready-made questions still work."


async def _approvals(session: AsyncSession, tenant_id: str) -> list[dict[str, Any]]:
    rows = await session.scalars(
        select(Approval)
        .where(Approval.tenant_id == tenant_id, Approval.status == "pending")
        .order_by(Approval.created_at.desc())
        .limit(100)
    )
    return [
        {
            "id": a.id,
            "title": a.title,
            "label": "Approval",
            "since": a.created_at,
            "note": ((a.payload or {}).get("autonomy") or {}).get("policy_note"),
        }
        for a in rows
    ]


async def _failed_checks(
    session: AsyncSession, tenant_id: str, views: list[dict[str, Any]]
) -> dict[str, list[str]]:
    """The checks each failed task's last attempt did not pass."""
    ids = [
        uuid.UUID(v["id"])
        for v in views
        if v.get("status") == "failed" or ask_facts.failure_reason(v)
    ]
    if not ids:
        return {}
    rows = await session.scalars(
        select(VerificationRun)
        .where(VerificationRun.tenant_id == tenant_id, VerificationRun.task_id.in_(ids))
        .order_by(VerificationRun.created_at)
    )
    last = {str(r.task_id): r for r in rows}
    return {
        k: failed_verifiers([{"results": r.results}])
        or [str(x.get("verifier")) for x in r.results or [] if not x.get("passed")]
        for k, r in last.items()
    }


async def gather(
    session: AsyncSession, tenant_id: str, app: dict[str, Any] | None, now: datetime
) -> list[ask_facts.Fact]:
    """Every fact there is, newest first: the counts are taken from this whole list."""
    views = await tasks.list_dev_tasks(session, tenant_id, limit=TASKS_READ)
    checks = await _failed_checks(session, tenant_id, views)
    approvals = await _approvals(session, tenant_id)
    seen = app or {}
    return ask_facts.newest_first(
        ask_facts.needs_facts(seen.get("inbox"), approvals, now)
        + ask_facts.app_running(seen.get("running") or [], now)
        + ask_facts.task_facts(views, checks, now)
    )


async def _typed(
    question: str, facts: list[ask_facts.Fact], history: list[dict], projects: list[str], lm: Any
) -> dict[str, Any]:
    total = ask_check.totals(facts)
    facts = ask_facts.trim(facts)
    try:
        raw = await asyncio.wait_for(
            lm.chat_local_only(
                messages=ask_model.messages(question, total, facts, history),
                temperature=0.0,
                max_tokens=400,
                response_format=ask_model.SCHEMA,
            ),
            timeout=MODEL_SECONDS,
        )
    except TimeoutError:
        return {"status": "too_long", "answer": TOO_LONG, "items": [], "more": 0}
    if not (raw or "").strip():
        return {"status": "model_off", "answer": MODEL_OFF, "items": [], "more": 0}
    return ask_model.checked(raw, total, facts, projects)


async def ask(
    session: AsyncSession,
    tenant_id: str,
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
    app: dict[str, Any] | None = None,
    lm: Any = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """The answer, the records it is about, and when they were read."""
    now = now or datetime.now(UTC)
    if ask_answers.asks_for_action(question):
        out = {"status": "answers_only", "answer": ask_answers.ANSWERS_ONLY, "items": [], "more": 0}
        return {**out, "read_at": now.isoformat()}
    facts = await gather(session, tenant_id, app, now)
    ready = ask_answers.ready_of(question)
    if ready:
        update = (app or {}).get("update")
        out = ask_answers.ready_answer(ready, facts, update, now, settings.user_timezone)
        return {**out, "read_at": now.isoformat()}
    names = list(await session.scalars(select(Project.name).where(Project.tenant_id == tenant_id)))
    await session.rollback()  # no connection held while the model writes
    if lm is None:
        from life_graph.runtime import get_lm_client

        lm = get_lm_client()
    out = await _typed(question, facts, history or [], names, lm)
    return {**out, "read_at": now.isoformat()}

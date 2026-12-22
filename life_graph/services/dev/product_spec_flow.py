"""Product specs: starting a run, versions, the owner's decision, and the read view.

Each version is one read-only ``product_spec`` dev task pinned to Qwen Code (the free local
engine) when that driver is enabled, else to claude_code, with its
state in ``properties.product_spec`` and the rendered spec in ``result.metadata.spec``,
where the conformance check and the plan views already look. No table of its own.

States: ``writing`` -> ``pending`` (a ``product_spec`` approval waits for the owner) ->
``approved`` | ``changes_requested`` (the next version is queued) | ``superseded`` (the
owner started another idea instead). ``writing`` on a task that ended reads as ``failed``.

Approving records the version and drafts the acceptance-test outline. It starts nothing.
"""

from __future__ import annotations

import logging
import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import func, select

from life_graph.config import settings
from life_graph.models.db import AgentTask, Approval, Project
from life_graph.services.dev import acceptance, task_events
from life_graph.services.dev import product_spec as ps
from life_graph.services.dev import tasks as dev_tasks
from life_graph.services.dev.ui_mockup_decision import reason_of
from life_graph.storage.database import async_session

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

logger = logging.getLogger(__name__)

ORIGIN = "spec_writer"
DRIVER = "claude_code"
PERSONA = "code-fixer"
QWEN_DRIVER = "qwen_code"
QWEN_PERSONA = "code-fixer-qwen"


def engine() -> tuple[str, str]:
    """The (driver, persona) a spec run uses: Qwen Code when it is enabled, else Claude Code.

    Writing a spec is read-only planning, which the local engine does well, so it needs no
    paid or logged-in engine. ``DRIVER``/``PERSONA`` stay as the Claude fallback (the site
    flow reuses ``PERSONA``).
    """
    if settings.driver_qwen_code_enabled:
        return QWEN_DRIVER, QWEN_PERSONA
    return DRIVER, PERSONA


TIMEOUT_SECONDS = 900
WRITING, PENDING, APPROVED = "writing", "pending", "approved"
CHANGES, SUPERSEDED, FAILED = "changes_requested", "superseded", "failed"
_OPEN = ("queued", "running", dev_tasks.PARKED)


class SpecStateError(Exception):
    """The request does not fit the product's current spec (HTTP 409)."""


def state_of(task: AgentTask) -> str:
    state = str(((task.properties or {}).get(ps.KIND) or {}).get("state") or WRITING)
    return FAILED if state == WRITING and task.status not in _OPEN else state


async def spec_tasks(
    session: AsyncSession, tenant_id: str, project_id: uuid.UUID
) -> list[AgentTask]:
    """Every spec version of the product, newest first."""
    rows = await session.execute(
        select(AgentTask)
        .where(
            AgentTask.tenant_id == tenant_id,
            AgentTask.project_id == project_id,
            AgentTask.task_type == ps.TASK_TYPE,
        )
        .order_by(AgentTask.created_at.desc())
    )
    return list(rows.scalars().all())


def next_ac(tasks: list[AgentTask]) -> int:
    """The first AC number no spec of this product has used."""
    used = [int(((t.properties or {}).get(ps.KIND) or {}).get("next_ac") or 1) for t in tasks]
    return max([1, *used])


async def _queue(
    session_factory: async_sessionmaker[AsyncSession],
    tenant_id: str,
    project: dict[str, Any],
    state: dict[str, Any],
    requested_by: str | None,
) -> dict[str, Any]:
    driver, persona = engine()
    return await dev_tasks.create_dev_task(
        session_factory,
        tenant_id,
        instruction=ps.build_instruction(
            project["name"], state["idea"], state.get("previous"), state.get("feedback") or ""
        ),
        project=project,
        persona_name=persona,
        task_type=ps.TASK_TYPE,
        verify_chain=["no_diff_in_plan"],
        timeout_seconds=TIMEOUT_SECONDS,
        dedupe_scope=ORIGIN,
        properties={
            "origin": ORIGIN,
            "driver_pin": driver,
            "mockup_first": False,
            "requested_by": requested_by,
            ps.KIND: {**state, "state": WRITING},
        },
    )


async def start(
    session_factory: async_sessionmaker[AsyncSession],
    tenant_id: str,
    project: dict[str, Any],
    *,
    idea: str = "",
    retry: bool = False,
    replace: bool = False,
    requested_by: str | None = None,
) -> dict[str, Any]:
    """Queue a spec run for *idea*, or run the newest failed version again (*retry*).

    *replace* drops a version still waiting for the owner (the API lets only the owner
    ask for it: dropping a spec is deciding it).
    """
    pid = uuid.UUID(str(project["id"]))
    async with session_factory() as session:
        # Two taps at once: the second waits here, then sees the first one's task.
        await session.execute(
            select(
                func.pg_advisory_xact_lock(func.hashtextextended(f"{ORIGIN}:{tenant_id}:{pid}", 0))
            )
        )
        tasks = await spec_tasks(session, tenant_id, pid)
        newest = tasks[0] if tasks else None
        current = state_of(newest) if newest else None
        if current == WRITING:
            raise SpecStateError("A spec is already being written for this product.")
        if retry:
            if newest is None or current != FAILED:
                raise SpecStateError("There is no failed spec to run again.")
            old = (newest.properties or {}).get(ps.KIND) or {}
            keep = ("idea", "version", "feedback", "previous")
            state = {k: old[k] for k in keep if k in old}
        else:
            state = {"idea": idea.strip(), "version": 1}
        if newest is not None and current == PENDING:
            if not replace:
                raise SpecStateError("A spec is waiting for the owner: decide it first.")
            await supersede(session, newest, "the owner started another idea")
        task = await _queue(session_factory, tenant_id, project, state, requested_by)
        await session.commit()
    return task


async def supersede(session: AsyncSession, task: AgentTask, why: str) -> None:
    """Close *task*'s waiting approval and mark its version superseded (uncommitted)."""
    state = dict((task.properties or {}).get(ps.KIND) or {})
    rows = await session.execute(
        select(Approval)
        .where(
            Approval.tenant_id == task.tenant_id,
            Approval.kind == ps.KIND,
            Approval.source_ref == str(task.id),
            Approval.status == "pending",
        )
        .with_for_update()
    )
    for appr in rows.scalars().all():
        appr.status = "rejected"
        appr.resolved_at = datetime.now(UTC)
        appr.resolved_by = "auto: superseded"
        appr.resolution_note = f"Superseded: {why}"
    task.properties = {**(task.properties or {}), ps.KIND: {**state, "state": SUPERSEDED}}


async def apply_decision(
    session: AsyncSession, tenant_id: str, appr: Approval, approve: bool
) -> dict[str, Any] | None:
    """The owner's decision on a ``product_spec`` approval, in its transaction.

    Only the owner reaches this (services/approvals.OWNER_ONLY_KINDS). A reject carries
    the wanted changes (REASON_REQUIRED_KINDS) and queues the next version.
    """
    try:
        pk = uuid.UUID(str((appr.payload or {}).get("task_id")))
    except ValueError:
        return None
    task = (
        await session.execute(
            select(AgentTask)
            .where(AgentTask.id == pk, AgentTask.tenant_id == tenant_id)
            .with_for_update()
        )
    ).scalar_one_or_none()
    state = dict((task.properties or {}).get(ps.KIND) or {}) if task is not None else {}
    if task is None or state.get("approval_id") != str(appr.id):
        logger.info("product_spec %s is not its task's current approval; unchanged", appr.id)
        return None
    now = datetime.now(UTC).isoformat()
    project = await session.get(Project, task.project_id) if task.project_id else None
    version = int(state.get("version") or 1)
    if approve:
        meta = (project.scan_metadata or {}) if project is not None else {}
        runner = meta.get("sandbox_js_test_runner") or (
            "bun" if meta.get("sandbox_toolchain") == "bun" else None
        )
        state.update(
            state=APPROVED,
            approved_at=now,
            approved_version=version,
            test_outline=ps.test_outline(state["content"], runner),
        )
        note = f"spec version {version} approved; nothing was started"
    else:
        feedback = reason_of(appr.resolution_note)
        state.update(state=CHANGES, changes_at=now, changes=feedback)
        note = f"changes asked for; version {version + 1} is being written"
        if project is None:
            note = "changes asked for, but the project is no longer registered"
        else:
            # Queued in its own transaction. If this one then fails to commit, the owner's
            # second tap finds that same open task (create_dev_task's duplicate check).
            await _queue(
                async_session,
                tenant_id,
                {"id": str(project.id), "name": project.name},
                {"idea": state.get("idea") or "", "version": version + 1, "feedback": feedback,
                 "previous": state["content"]},
                appr.resolved_by,
            )  # fmt: skip
    task.properties = {**(task.properties or {}), ps.KIND: state}
    task_events.emit(
        tenant_id, str(task.id), "product_spec", note,
        data={"state": state["state"], "version": version}, source="approvals",
    )  # fmt: skip
    appr.resolution_note = f"{appr.resolution_note} | {note}" if appr.resolution_note else note
    return state


def view(task: AgentTask) -> dict[str, Any]:
    """One spec version for the product page."""
    state = (task.properties or {}).get(ps.KIND) or {}
    content = state.get("content") or {}
    checked = ((task.properties or {}).get("conformance") or {}).get("criteria") or []
    report = {c.get("id"): c.get("status") for c in checked}
    status = state_of(task)
    return {
        "task_id": str(task.id),
        "title": content.get("title") or task.title,
        "kind": "product",
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "status": status,
        "task_status": task.status,
        "version": state.get("version") or 1,
        "idea": state.get("idea"),
        "feedback": state.get("feedback"),
        "approval_id": state.get("approval_id") if status == PENDING else None,
        "approved_at": state.get("approved_at"),
        "approved_version": state.get("approved_version"),
        "error": (str(task.error or "The run ended without a spec.")[:300]
                  if status == FAILED else None),
        "spec": ((task.result or {}).get("metadata") or {}).get("spec"),
        **{k: content.get(k) for k in ("problem",)},
        **{k: content.get(k) or []
           for k in ("stories", "already_exists", "out_of_scope", "questions", "rejected")},
        "criteria": [
            {**c, "status": report.get(c["id"]) or "unchecked"}
            for c in content.get("criteria") or []
        ],
        "test_outline": state.get("test_outline") or [],
    }  # fmt: skip


async def approved_criteria(
    session: AsyncSession, tenant_id: str, project_id: uuid.UUID
) -> list[acceptance.AcceptanceCriterion]:
    """The acceptance criteria of every approved spec of the product."""
    return [
        acceptance.AcceptanceCriterion(id=c["id"], text=c["text"], test=c.get("test"))
        for t in await spec_tasks(session, tenant_id, project_id)
        if state_of(t) == APPROVED
        for c in t.properties[ps.KIND]["content"]["criteria"]
    ]


async def bind_criteria(
    session: AsyncSession, tenant_id: str, project_id: str, ac_ids: list[str]
) -> tuple[str, dict[str, Any]]:
    """``(instruction block, task properties)`` that hold a dev task to *ac_ids*.

    The same binding a plan's fan-out uses, so ``acceptance_tests_pass`` judges the task.
    Raises :class:`SpecStateError` for an id no approved spec defines.
    """
    ids = list(dict.fromkeys(i.strip().upper() for i in ac_ids))
    criteria = await approved_criteria(session, tenant_id, uuid.UUID(project_id))
    unknown = [i for i in ids if i not in {c.id for c in criteria}]
    if unknown:
        raise SpecStateError(f"Not in an approved spec of this product: {', '.join(unknown)}")
    return acceptance.criteria_block(criteria, ids), {
        "acceptance_criteria": ids,
        "acceptance_tests": acceptance.bound_tests(criteria, ids),
    }

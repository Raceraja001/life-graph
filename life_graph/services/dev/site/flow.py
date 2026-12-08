"""The order of a website's steps, the owner's choice, and the read view.

``state.todo`` lists the steps still to run. Each is one dev task (steps.py), so the
runner's queue gives it restarts, plan-limit waits and cancelling; a finished step is saved
with its files before the next is queued, so nothing finished runs twice.

Status: ``working`` (a step is queued or running), ``waiting`` (another site is working),
``owner`` (three designs wait for the owner), ``paused`` (by the owner, or at the cost
cap), ``stopped`` (a step failed), ``picked``.

Choosing a design is a ``site_design`` approval only the owner can decide
(services/approvals.OWNER_ONLY_KINDS). Approve with a note starting "Design B"; reject with
what should change, for another round of three.
"""

from __future__ import annotations

import logging
import re
import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import func, select

from life_graph.config import settings
from life_graph.models.db import AgentTask, Approval, DevTaskArtifact, SiteFlow
from life_graph.services.dev import product_spec as ps
from life_graph.services.dev import product_spec_flow
from life_graph.services.dev import tasks as dev_tasks
from life_graph.services.dev.ui_mockup_decision import reason_of
from life_graph.storage.database import async_session

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

KIND = "site_design"
ORIGIN = "site_flow"
TASK_TYPE = "site_step"
WORKING, WAITING, OWNER = "working", "waiting", "owner"
PAUSED, STOPPED, PICKED = "paused", "stopped", "picked"
DESIGNS = ("a", "b", "c")
ROUND = ["directions", *(f"design:{d}" for d in DESIGNS), "critique"]
#: Below this much left under the cap, no further step starts.
MIN_STEP_USD = 1.0
_PICK = re.compile(r"^\s*(?:design\s+)?([abc])\b", re.I)
_LABELS = {
    "brief": "Writing the brief", "content": "Writing the words",
    "directions": "Inventing three directions", "design": "Designing",
    "critique": "The critic is looking", "fix": "Fixing what the critic found in",
}  # fmt: skip


class SiteStateError(Exception):
    """The request does not fit the site's state (HTTP 409)."""


def label(step: str) -> str:
    kind, _, which = step.partition(":")
    return f"{_LABELS.get(kind, kind)} {which.upper()}".strip()


def spent(flow: SiteFlow) -> float:
    return round(sum(float(s.get("cost_usd") or 0) for s in flow.state.get("steps") or []), 4)


def put(flow: SiteFlow, **changes: Any) -> None:
    """Merge into ``state`` (a new dict, so the change is saved)."""
    flow.state = {**(flow.state or {}), **changes}


async def get(
    session: AsyncSession, tenant_id: str, site_id: uuid.UUID | str, *, lock: bool = False
) -> SiteFlow | None:
    q = select(SiteFlow).where(
        SiteFlow.tenant_id == tenant_id, SiteFlow.id == uuid.UUID(str(site_id))
    )
    return (await session.execute(q.with_for_update() if lock else q)).scalar_one_or_none()


async def _one_at_a_time(session: AsyncSession, tenant_id: str) -> None:
    key = func.hashtextextended(f"{ORIGIN}:{tenant_id}", 0)
    await session.execute(select(func.pg_advisory_xact_lock(key)))


async def _busy(session: AsyncSession, flow: SiteFlow) -> bool:
    """Is another site of this tenant working? One whose task ended badly is not."""
    others = await session.execute(
        select(SiteFlow.state["task_id"].astext).where(
            SiteFlow.tenant_id == flow.tenant_id,
            SiteFlow.status == WORKING,
            SiteFlow.id != flow.id,
        )
    )
    ids = [uuid.UUID(t) for t in others.scalars() if t]
    if not ids:
        return False
    found = await session.execute(
        select(AgentTask.id).where(
            AgentTask.tenant_id == flow.tenant_id,
            AgentTask.id.in_(ids),
            AgentTask.status.in_(dev_tasks.OPEN_STATUSES),
        )
    )
    return found.first() is not None


async def queue_next(session: AsyncSession, flow: SiteFlow) -> None:
    """Queue ``todo[0]`` (uncommitted; *flow* is locked or new).

    The task is created in its own transaction. Its run first waits for this row's lock,
    so it never sees a half-made state; if this transaction is lost, that run finds it is
    not the site's current task and ends without doing anything.
    """
    todo = flow.state["todo"]
    if flow.cap_usd - spent(flow) < MIN_STEP_USD:
        flow.status = PAUSED
        put(flow, task_id=None, reason=f"It reached its cost limit of ${flow.cap_usd:.0f}.")
        return
    await _one_at_a_time(session, flow.tenant_id)
    if await _busy(session, flow):
        flow.status = WAITING
        put(flow, task_id=None, reason="Another site is being made; this one is next.")
        return
    step = todo[0]
    props: dict[str, Any] = {
        "origin": ORIGIN, "driver_pin": "claude_code", "mockup_first": False,
        "site": {"id": str(flow.id), "step": step},
    }  # fmt: skip
    if step == "brief":  # a product spec like any other, with the site's part added
        props[ps.KIND] = {
            "idea": flow.sentence, "version": 1, "state": product_spec_flow.WRITING,
        }  # fmt: skip
    task = await dev_tasks.create_dev_task(
        async_session,
        flow.tenant_id,
        instruction=f"{flow.name}: {label(step)}",
        project={"id": str(flow.project_id), "name": flow.name},
        persona_name=product_spec_flow.PERSONA,
        task_type=ps.TASK_TYPE if step == "brief" else TASK_TYPE,
        timeout_seconds=settings.site_flow_timeout_seconds,
        dedupe_scope=f"{ORIGIN}:{uuid.uuid4()}",
        properties=props,
    )
    flow.status = WORKING
    put(flow, task_id=task["id"], reason="")


async def kick(tenant_id: str) -> None:
    """Start the oldest waiting site when no other is working."""
    async with async_session() as session:
        found = await session.execute(
            select(SiteFlow)
            .where(SiteFlow.tenant_id == tenant_id, SiteFlow.status == WAITING)
            .order_by(SiteFlow.created_at)
            .limit(1)
            .with_for_update(skip_locked=True)
        )
        flow = found.scalar_one_or_none()
        if flow is not None:
            await queue_next(session, flow)
            await session.commit()


async def start(
    tenant_id: str, project: dict[str, Any], sentence: str, cap_usd: float | None = None
) -> dict[str, Any]:
    async with async_session() as session:
        flow = SiteFlow(
            id=uuid.uuid4(),
            tenant_id=tenant_id,
            project_id=uuid.UUID(str(project["id"])),
            name=project["name"],
            sentence=sentence.strip(),
            status=WORKING,
            cap_usd=cap_usd or settings.site_flow_cap_usd,
            state={"todo": ["brief", "content", *ROUND], "round": 1, "steps": []},
        )
        session.add(flow)
        await session.flush()
        await queue_next(session, flow)
        await session.commit()
        return {"id": str(flow.id), "project_id": str(flow.project_id), "status": flow.status}


async def act(tenant_id: str, site_id: uuid.UUID, action: str, cap_usd: float | None) -> str:
    """``pause``, or ``continue`` a paused, stopped or waiting site (with a new cap)."""
    cancel = None
    async with async_session() as session:
        flow = await get(session, tenant_id, site_id, lock=True)
        if flow is None:
            raise LookupError(str(site_id))
        current = await _current_task(session, flow)
        running = flow.status == WORKING and current is not None and current.status in (
            dev_tasks.OPEN_STATUSES
        )  # fmt: skip
        if action == "pause":
            if flow.status not in (WORKING, WAITING):
                raise SiteStateError("Nothing is running.")
            cancel = flow.state.get("task_id")
            flow.status = PAUSED
            put(flow, task_id=None, reason="You paused it.")
        else:
            if cap_usd is not None:
                flow.cap_usd = cap_usd
            if flow.status in (OWNER, PICKED) or running:
                raise SiteStateError("It is not paused or stopped.")
            put(flow, tries=0)
            await queue_next(session, flow)
        await session.commit()
        status = flow.status
    if cancel:
        await dev_tasks.request_cancel(async_session, tenant_id, cancel)
    if action == "pause":
        await kick(tenant_id)
    return status


async def ask_owner(session: AsyncSession, flow: SiteFlow) -> Approval:
    """Put the three designs in front of the owner (uncommitted)."""
    review = flow.state["reviews"][-1]
    lines = [
        "Approve with a note that starts with your choice, such as \"Design B\". Reject with what "
        "should change and three new designs are made. Only the owner decides this.",
    ]  # fmt: skip
    for d in flow.state["directions"]:
        work = review["works"][d["id"]]
        lines += ["", f"Design {d['id'].upper()}, {d['name']}: {d['idea']}",
                  f"The critic ({work['score']}/10): {work['verdict']}"]  # fmt: skip
    appr = Approval(
        tenant_id=flow.tenant_id,
        kind=KIND,
        title=f"Pick a design: {flow.name}",
        detail="\n".join(lines),
        source=ORIGIN,
        source_ref=f"{flow.id}:{flow.state['round']}",
        payload={
            "site_id": str(flow.id), "project_id": str(flow.project_id),
            "project_name": flow.name, "round": flow.state["round"], "owner_only": True,
        },
    )  # fmt: skip
    session.add(appr)
    await session.flush()
    flow.status = OWNER
    put(flow, task_id=None, approval_id=str(appr.id))
    return appr


async def apply_decision(
    session: AsyncSession, tenant_id: str, appr: Approval, approve: bool
) -> None:
    """The owner's choice, in the approval's transaction. Raises :class:`SiteStateError`."""
    flow = await get(session, tenant_id, (appr.payload or {})["site_id"], lock=True)
    if flow is None or flow.state.get("approval_id") != str(appr.id):
        raise SiteStateError("These designs are no longer the current ones.")
    note = reason_of(appr.resolution_note)
    now = datetime.now(UTC).isoformat()
    if not approve:
        rounds = [*(flow.state.get("feedback") or []), {"round": flow.state["round"], "text": note}]
        put(flow, approval_id=None, feedback=rounds, round=flow.state["round"] + 1, reviews=[],
            todo=list(ROUND))  # fmt: skip
        await queue_next(session, flow)
        return
    choice = _PICK.match(note)
    if choice is None:
        raise SiteStateError('Say which one: start the note with "Design A", "B" or "C".')
    flow.status = PICKED
    picked = {"design": choice[1].lower(), "round": flow.state["round"], "note": note, "at": now}
    put(flow, approval_id=None, picked=picked)
    # Choosing a design for this brief accepts the brief.
    spec = await session.get(AgentTask, uuid.UUID(flow.state["spec_task_id"]), with_for_update=True)
    if spec is not None and spec.tenant_id == tenant_id:
        state = dict((spec.properties or {}).get(ps.KIND) or {})
        state.update(
            state=product_spec_flow.APPROVED,
            approved_at=now,
            approved_version=state.get("version") or 1,
            test_outline=ps.test_outline(state["content"]),
        )
        spec.properties = {**spec.properties, ps.KIND: state}


async def pictures(session: AsyncSession, flow: SiteFlow, phase: str) -> list[tuple[str, bytes]]:
    """The stored screenshots of every phase that starts with *phase*, as files."""
    rows = await session.execute(
        select(DevTaskArtifact.phase, DevTaskArtifact.route, DevTaskArtifact.data).where(
            DevTaskArtifact.tenant_id == flow.tenant_id,
            DevTaskArtifact.task_id == str(flow.id),
            DevTaskArtifact.kind == "site_shot",
            DevTaskArtifact.phase.startswith(phase),
        )
    )
    return [(name, data) for _, name, data in rows]


async def _current_task(session: AsyncSession, flow: SiteFlow) -> AgentTask | None:
    if not flow.state.get("task_id"):
        return None
    task = await session.get(AgentTask, uuid.UUID(flow.state["task_id"]))
    return task if task is not None and task.tenant_id == flow.tenant_id else None


async def view(session: AsyncSession, flow: SiteFlow, *, full: bool = True) -> dict[str, Any]:
    """The site's page: where it is, what was made, what the critic said, what it cost."""
    s = flow.state
    task = await _current_task(session, flow)
    status, reason = flow.status, s.get("reason") or ""
    if status == WORKING and (task is None or task.status not in dev_tasks.OPEN_STATUSES):
        status, reason = STOPPED, str((task.error if task else "") or "The step ended early.")[:300]
    elif status == WORKING and task is not None and task.status == dev_tasks.PARKED:
        park = (task.properties or {}).get("park") or {}
        reason = f"Waiting, and goes on by itself: {park.get('reason') or 'a limit'}"
    todo = s.get("todo") or []
    out: dict[str, Any] = {
        "id": str(flow.id), "project_id": str(flow.project_id), "name": flow.name,
        "sentence": flow.sentence, "status": status, "reason": reason,
        "step": label(todo[0]) if todo and status not in (OWNER, PICKED) else None,
        "round": s.get("round"), "spent_usd": spent(flow), "cap_usd": flow.cap_usd,
        "approval_id": s.get("approval_id"), "picked": s.get("picked"),
        "created_at": flow.created_at.isoformat(), "updated_at": flow.updated_at.isoformat(),
    }  # fmt: skip
    if not full:
        return out
    rows = await session.execute(
        select(DevTaskArtifact.id, DevTaskArtifact.kind, DevTaskArtifact.phase,
               DevTaskArtifact.route, DevTaskArtifact.width)
        .where(DevTaskArtifact.tenant_id == flow.tenant_id,
               DevTaskArtifact.task_id == str(flow.id))
        .order_by(DevTaskArtifact.phase, DevTaskArtifact.width, DevTaskArtifact.route)
    )  # fmt: skip
    files = [{"id": str(i), "kind": k, "phase": p, "name": r, "width": w} for i, k, p, r, w in rows]
    reviews = s.get("reviews") or []
    works = reviews[-1]["works"] if reviews else {}
    designs = []
    for d in s.get("directions") or []:
        mine = [f for f in files if f["phase"] == f"r{s['round']}-{d['id']}"]
        designs.append(
            {
                **d,
                "shots": [f for f in mine if f["kind"] == "site_shot"],
                "preview_id": next((f["id"] for f in mine if f["kind"] == "site_html"), None),
                "review": works.get(d["id"]),
                "problems": (s.get("checks") or {}).get(d["id"]) or [],
            }
        )
    admired = [
        {**a, "shots": [f for f in files if f["phase"] == f"adm-{i}"]}
        for i, a in enumerate(s.get("admired") or [])
    ]
    return {
        **out,
        "brief": s.get("brief"),
        "spec_task_id": s.get("spec_task_id"),
        "content": s.get("content"),
        "placeholders": s.get("placeholders") or [],
        "admired": admired,
        "designs": designs,
        "ranking": reviews[-1]["ranking"] if reviews else [],
        "too_similar": reviews[-1]["too_similar"] if reviews else "",
        "reviews": len(reviews),
        "feedback": s.get("feedback") or [],
        "steps": [{**x, "label": label(x["step"])} for x in s.get("steps") or []],
    }

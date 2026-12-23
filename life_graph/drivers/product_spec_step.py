"""Dispatch step 6 for a ``product_spec`` task: check the answer, rewrite once, file it.

The run was read-only (``no_diff_in_plan`` passed). Its answer is parsed and checked by
plain rules (services/dev/product_spec.py); an unreadable answer or a vague criterion
gets one rewrite by the same driver. Criteria still vague after that are left out and
named on the spec. Then the version is stored and a ``product_spec`` approval filed,
which only the owner can decide (services/dev/product_spec_flow.py).
"""

from __future__ import annotations

import logging
import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.core.events import EventType
from life_graph.drivers.base import DriverResult
from life_graph.models.db import AgentTask, Approval
from life_graph.services.dev import product_spec as ps
from life_graph.services.dev import product_spec_flow as flow
from life_graph.services.dev import task_events

if TYPE_CHECKING:
    from life_graph.drivers.dispatcher import _DispatchRun

logger = logging.getLogger(__name__)


def approval_detail(content: dict[str, Any], version: int) -> str:
    """The approval's ``detail``: the spec itself, since some surfaces show nothing else."""
    lines = [
        f"Version {version}. Approve to fix these requirements; nothing is built yet. "
        "Reject with what should change and a new version is written.",
        "Open questions use their defaults unless you ask for a change.",
        "Only the owner decides this one; delegates cannot.",
        "",
        ps.render({**content, "criteria": [{**c, "test": None} for c in content["criteria"]]}),
    ]
    if content.get("rejected"):
        lines += ["", "Left out because no test could check it:"]
        lines += [f"- {r['text']} ({r['why']})" for r in content["rejected"]]
    return "\n".join(lines)


class ProductSpecMixin:
    """The spec writer's step for TaskDispatcher (see module docstring)."""

    _session_factory: Any

    async def _file_product_spec(self, run: _DispatchRun) -> None:
        draft, problems = self._read_spec(run.result.output)
        if problems:
            task_events.emit(
                run.tenant_id, run.task_id, "product_spec", "rewriting the spec once",
                data={"problems": problems[:10]}, source="dispatcher",
            )  # fmt: skip
            draft = await self._rewrite_spec(run, problems) or draft
        try:
            if draft is None:
                raise ps.SpecFormatError("the answer could not be read as a spec")
            # The verifier step left a transaction open on this session, holding a share lock on
            # the task row (verification_runs references it). _store_spec locks that row from
            # its own session, so it would wait for the lock until Postgres killed the idle
            # transaction at the 10-minute limit: every spec took 10 minutes and then failed
            # to land. Release it first.
            await self._end_transaction(run.session)  # type: ignore[attr-defined]
            filed = await self._store_spec(run, draft)
        except ps.SpecFormatError as exc:
            self._spec_failed(run, f"No spec was written: {exc}")
            return
        except Exception as exc:  # noqa: BLE001 - nothing to approve: the owner can run it again
            logger.warning("Task %s: storing the spec failed", run.task_id, exc_info=True)
            self._spec_failed(run, f"The spec could not be saved ({type(exc).__name__})")
            return
        run.result.metadata = {**(run.result.metadata or {}), "spec": filed.pop("spec")}
        task_events.emit(
            run.tenant_id, run.task_id, "product_spec", "spec ready: waiting for the owner",
            data={"approval_id": filed["approval_id"]}, source="dispatcher",
        )  # fmt: skip
        payload = {"tenant_id": run.tenant_id, "kind": ps.KIND, **filed}
        await self._emit(EventType.APPROVAL_FILED, payload)  # type: ignore[attr-defined]

    @staticmethod
    def _read_spec(output: str | None) -> tuple[dict[str, Any] | None, list[str]]:
        try:
            draft = ps.parse_answer(output)
        except ps.SpecFormatError as exc:
            return None, [f"Format: {exc}."]
        return draft, ps.problems_of(draft)

    @staticmethod
    def _spec_failed(run: _DispatchRun, error: str) -> None:
        result = run.result
        run.result = DriverResult(
            success=False,
            output=result.output,
            error=error,
            cost_usd=result.cost_usd,
            duration_ms=result.duration_ms,
            metadata=dict(result.metadata or {}),
        )

    async def _rewrite_spec(self, run: _DispatchRun, problems: list[str]) -> dict | None:
        """The same driver's one corrected answer, or None when that run was no use."""
        first, original = run.result, run.packet.instruction
        run.packet.instruction = original + ps.rewrite_suffix(first.output, problems)
        try:
            await self._end_transaction(run.session)  # type: ignore[attr-defined]
            result, _ = await self._drive(  # type: ignore[attr-defined]
                run, run.driver, run.packet, run.workdir, attempt=2, book_first=True
            )
            await self._book_spend(run, result, governor_too=True)  # type: ignore[attr-defined]
        finally:
            run.packet.instruction = original
        cost = float(first.cost_usd or 0) + float(result.cost_usd or 0)
        duration = int(first.duration_ms or 0) + int(result.duration_ms or 0)
        draft = self._read_spec(result.output)[0] if result.success else None
        run.result = result if draft is not None else first
        run.result.cost_usd, run.result.duration_ms = cost, duration
        return draft

    async def _store_spec(self, run: _DispatchRun, draft: dict[str, Any]) -> dict[str, Any]:
        """Store the version and file its approval in one transaction."""
        async with self._session_factory() as session:
            task = (
                await session.execute(
                    select(AgentTask)
                    .where(
                        AgentTask.id == uuid.UUID(str(run.task_id)),
                        AgentTask.tenant_id == run.tenant_id,
                    )
                    .with_for_update()
                )
            ).scalar_one()
            state = dict((task.properties or {}).get(ps.KIND) or {})
            tasks = await flow.spec_tasks(session, run.tenant_id, task.project_id)
            content, next_ac = ps.finalize(draft, state.get("previous"), flow.next_ac(tasks))
            if state.get("approval_id"):  # re-run after a crash between filing and finishing
                await flow.supersede(session, task, "the spec was written again")
            version = int(state.get("version") or 1)
            detail = approval_detail(content, version)
            appr = Approval(
                tenant_id=run.tenant_id,
                kind=ps.KIND,
                title=f"Approve the spec: {content['title']}",
                detail=detail,
                source=flow.ORIGIN,
                source_ref=str(run.task_id),
                payload={
                    "task_id": str(run.task_id),
                    "project_id": str(task.project_id),
                    "project_name": (task.properties or {}).get("project_name"),
                    "version": version,
                    "idea": state.get("idea"),
                    "content": content,
                    "owner_only": True,
                },
            )
            session.add(appr)
            await session.flush()
            state.update(
                state=flow.PENDING,
                content=content,
                next_ac=next_ac,
                approval_id=str(appr.id),
                written_at=datetime.now(UTC).isoformat(),
            )
            task.properties = {**(task.properties or {}), ps.KIND: state}
            await session.commit()
        return {
            "approval_id": str(appr.id),
            "title": appr.title,
            "detail": detail,
            "spec": ps.render(content),
        }

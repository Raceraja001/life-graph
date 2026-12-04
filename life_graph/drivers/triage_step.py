"""Dispatch step 4t: the readiness / bug triage gate (services/dev/triage.py).

Runs in the fresh worktree, after it is resolved at the base commit and before the driver
starts. It needs the task row (who started it, an earlier verdict, the owner's answer), so it
lives here rather than in the pure module. Outcomes:

* reproduced -> the failing test stays in the worktree, each of its tests is bound as an
  acceptance test (``acceptance_tests_pass`` is added to the chain), the instruction says so;
* ready -> the acceptance criteria are added to the instruction;
* stale / already_fixed / unreproducible / unclear -> the run stops and the task is parked
  with ``properties.question`` (no reset time: only the owner releases it);
* unverified (triage could not run) -> the run stops with ``needs_human``: a person decides.

Every verdict is a ``triage`` task event, ``properties.triage`` on the row and
``properties.triage`` on the outcome-log row.
"""

from __future__ import annotations

import asyncio
import functools
import logging
import uuid
from pathlib import Path
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.autonomy.kill_switch import autonomy_stopped
from life_graph.config import settings
from life_graph.drivers.base import DriverResult
from life_graph.models.db import AgentTask
from life_graph.services.dev import task_events, triage_context
from life_graph.services.dev import triage as tri

if TYPE_CHECKING:
    from life_graph.drivers.dispatcher import _DispatchRun

logger = logging.getLogger(__name__)

#: The outcome-log copy of a verdict leaves out the test's source and the question's options.
_LOG_KEYS = ("verdict", "reason", "kind", "model", "duration_ms", "attempts")


def log_record(record: dict[str, Any] | None) -> dict[str, Any] | None:
    """The compact verdict the outcome log keeps."""
    if not record:
        return None
    out = {k: record.get(k) for k in _LOG_KEYS if record.get(k) is not None}
    if (record.get("repro") or {}).get("path"):
        out["repro_path"] = record["repro"]["path"]
    if record.get("question"):
        out["question"] = (record["question"] or {}).get("text")
    return out


class TriageMixin:
    """The triage gate for TaskDispatcher (see module docstring)."""

    _session_factory: Any

    async def _task_properties(self, run: _DispatchRun) -> dict[str, Any] | None:
        """The task row's properties: None when there is no such row (not a dev task),
        ``{"_unreadable": True}`` when it could not be read (triage then fails closed)."""
        try:
            pk = uuid.UUID(str(run.task_id))
        except ValueError:
            return None
        try:
            async with self._session_factory() as session:
                row = (
                    await session.execute(
                        select(AgentTask.properties).where(
                            AgentTask.id == pk, AgentTask.tenant_id == run.tenant_id
                        )
                    )
                ).first()
        except Exception:  # noqa: BLE001 - unreadable row: the caller fails closed
            logger.warning("triage: could not read task %s", run.task_id, exc_info=True)
            return {"origin": "unknown", "_unreadable": True}
        if row is None:
            return None
        return dict(row[0] or {})

    async def _save_triage(
        self, run: _DispatchRun, record: dict[str, Any], question: dict[str, Any] | None = None
    ) -> None:
        """Write ``properties.triage`` (and ``question``) on the row, best-effort."""
        try:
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
                ).scalar_one_or_none()
                if task is None:
                    return
                props = dict(task.properties or {})
                props["triage"] = record
                if question is not None:
                    props["question"] = question
                task.properties = props
                await session.commit()
        except Exception:  # noqa: BLE001 - the event and the outcome log still carry it
            logger.warning("triage: could not save the verdict on %s", run.task_id, exc_info=True)

    def _triage_event(self, run: _DispatchRun, record: dict[str, Any], text: str) -> None:
        task_events.emit(
            run.tenant_id, run.task_id, "triage", text,
            data={k: v for k, v in record.items() if k != "repro"}
            | ({"repro_path": record["repro"].get("path")} if record.get("repro") else {}),
            source="dispatcher",
        )  # fmt: skip

    def _bind_repro(self, run: _DispatchRun, repro: dict[str, Any]) -> None:
        """Make the reproduction test this task's acceptance check."""
        nodes = [str(n) for n in repro.get("nodes") or [] if n]
        run.acceptance_tests = [*(run.acceptance_tests or []), *nodes]
        chain = list(run.verify_chain or [])
        if "acceptance_tests_pass" not in chain:
            chain.append("acceptance_tests_pass")
        run.verify_chain = chain
        run.packet.instruction += tri.repro_block(repro)

    def _halt(self, run: _DispatchRun, result: tri.TriageResult) -> None:
        """Stop before the driver: park with one question, or send to a person."""
        record = result.as_dict()
        run.triage = record
        run.triage_halted = True
        if result.parks and result.question is not None:
            run.result = DriverResult(
                success=False,
                error=f"Triage: {result.verdict} - {result.question['text']}",
                metadata={
                    "triage": log_record(record),
                    "park": {
                        "reason": "triage",
                        "awaits_answer": True,
                        "verdict": result.verdict,
                        "question": result.question,
                        "resume_at": None,
                    },
                },
            )
            return
        run.result = DriverResult(
            success=False,
            error=(
                f"Triage could not run ({result.reason}); unverified, needs a person. "
                "The task was not started."
            )[:2000],
            metadata={"needs_human": True, "triage": log_record(record)},
        )

    async def _triage_gate(self, run: _DispatchRun) -> bool:
        """Step 4t. True when the run must stop here (``run.result`` says why)."""
        if run.continuation_round or run.seed or run.handoff:
            return False
        props = await self._task_properties(run)
        if props is None:
            return False  # not a dev task row (an ad-hoc dispatch): never triaged
        why = tri.applies(props, run.instruction, run.task_type)
        if why is None:
            return False
        prior = dict(props.get("triage") or {})
        question = dict(props.get("question") or {})

        # The owner answered, or resumed it after a park: their call, not triage's.
        if question.get("answer") or prior.get("resumed_by_owner"):
            record = {
                **{k: prior.get(k) for k in ("kind", "reason") if prior.get(k)},
                "verdict": tri.WAIVED,
                "previous": prior.get("verdict"),
                "by": "owner",
            }
            run.triage = record
            run.packet.instruction += tri.answer_block(question)
            await self._save_triage(run, record)
            self._triage_event(run, record, "triage waived: the owner answered or resumed it")
            return False
        # A re-run of a task triage already cleared (an infra retry, a restart).
        if prior.get("verdict") == tri.REPRODUCED and (prior.get("repro") or {}).get("content"):
            repro = prior["repro"]
            target = Path(run.worktree or run.workdir) / repro["path"]
            if run.worktree is not None and not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(repro["content"], encoding="utf-8")
                run.triage = prior
                self._bind_repro(run, repro)
                self._triage_event(run, prior, f"triage reused: {repro['path']} re-seeded")
                return False
        if prior.get("verdict") == tri.READY and prior.get("criteria"):
            run.triage = prior
            run.packet.instruction += tri.criteria_block(list(prior["criteria"]))
            return False

        bug = why == "bug" or tri.is_bug_task(run.instruction, props)
        refused = await self._triage_refusal(run, props)
        if refused:
            result = tri.TriageResult(
                verdict=tri.UNVERIFIED, reason=refused, kind="bug" if bug else "change"
            )
        else:
            # The project's sandbox settings (dispatcher.SANDBOX_SETTINGS are all sandbox_*
            # for the test runner), from the registry, never from the worktree.
            ctx = run.packet.project_context or {}
            test_ctx = {k: v for k, v in ctx.items() if str(k).startswith("sandbox_")}
            # No transaction stays open across a model call and a test run.
            await self._end_transaction(run.session)  # type: ignore[attr-defined]
            root = Path(run.worktree)
            # The code the task is about, and the guard's lookup for code a
            # question asks for (services/dev/triage_context.py, 2026-12-04).
            context = await asyncio.to_thread(
                triage_context.task_context, root, run.instruction, run.packet.instruction
            )
            result = await tri.triage(
                instruction=run.packet.instruction,
                workdir=root,
                bug=bug,
                test_ctx=test_ctx,
                model=settings.driver_triage_model,
                timeout=float(settings.driver_triage_timeout_seconds),
                load_timeout=float(settings.driver_triage_load_timeout_seconds),
                context=context,
                lookup=functools.partial(triage_context.lookup, root, run.instruction),
            )
        record = {**result.as_dict(), "why": why}
        run.triage = record
        await self._save_triage(run, record, result.question if result.parks else None)
        self._triage_event(run, record, f"triage {result.summary()}")
        logger.info("Task %s triage (%s): %s", run.task_id, why, result.summary())
        if result.verdict == tri.REPRODUCED and result.repro:
            self._bind_repro(run, result.repro)
            return False
        if result.verdict == tri.READY:
            run.packet.instruction += tri.criteria_block(result.criteria)
            return False
        self._halt(run, result)
        return True

    async def _stop_after_triage(self, run: _DispatchRun, *, commit: bool) -> DriverResult:
        """The dispatch's return when the gate stopped it (``run.result`` says why)."""
        if commit:
            await run.session.commit()
        assert run.result is not None
        return run.result

    async def _triage_refusal(self, run: _DispatchRun, props: dict[str, Any]) -> str | None:
        """Why triage cannot run at all (fail-closed), or None."""
        if props.get("_unreadable"):
            return "the task row could not be read"
        try:
            if await autonomy_stopped(run.tenant_id):
                return "autonomy is paused (kill switch)"
        except Exception:  # noqa: BLE001 - unknown pause state: do not run
            return "the kill switch state could not be read"
        if run.worktree is None:
            return "no isolated worktree at the base commit"
        # Budget: triage runs only after the dispatch's own Governor gate allowed the run
        # (Step 3b), on a local model (no dollars: refused otherwise), with a time limit
        # per call, a token cap and at most MAX_ATTEMPTS calls.
        return None

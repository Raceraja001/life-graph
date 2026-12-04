"""The owner's autonomy rounds inside a dispatch: review stages, fix-round
gating, the risk report, and what the PR approval carries for the owner's
conditions. A mixin: ``TaskDispatcher`` inherits these and provides
``_bounce_task``, ``_observe_files_changed``, ``_worktree_diff``, ``_emit``,
the approval filers and ``_session_factory``.

docs/specs/agent-drivers.md, "Autonomy policy" (2026-11-27, owner decision D2):

* a round is **bounded** (services/dev/autonomy_policy.py ``MAX_FIX_ROUNDS``),
  **gated** on the kill switch, the Governor budget and the per-task cost cap
  (:meth:`AutonomyRoundsMixin._round_allowed`), **recorded** as the next
  verification attempt (``_bounce_task`` re-runs the verifier chain), and
  **never approves** anything: the single approval path is untouched;
* a review stage can only object; an objection goes back to the author while
  review-fix rounds last, then to a person, exactly like today's dissent. A
  stage that asks for a person without naming a defect (``needs_person``)
  starts no fix round: a person decides.

The two-model review panel (services/dev/review_panel.py, amendment
2026-11-28) hooks in after the risk report: off by default; in shadow mode it
only records; in enforce mode anything but a unanimous approval holds the
task for a person (``hold_auto``), and it never approves.
"""

from __future__ import annotations

import logging
import uuid
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.autonomy.kill_switch import autonomy_stopped
from life_graph.config import settings
from life_graph.core.budget import BudgetCategory
from life_graph.core.events import EventType
from life_graph.drivers.base import DriverResult
from life_graph.drivers.verify_chain import runs_on_local_model
from life_graph.models.db import AgentTask
from life_graph.services.dev import outcome_log, review_panel, task_events
from life_graph.services.dev.autonomy_policy import NEUTRAL, EffectivePolicy, load_effective
from life_graph.services.dev.quality import standards as quality_standards
from life_graph.services.dev.review_stages import latest_per_stage, reviewer_for, stage_record
from life_graph.services.dev.risk_report import build_report, summary
from life_graph.services.dev.verifiers import VerifierResult
from life_graph.services.governor import governor

if TYPE_CHECKING:
    from life_graph.drivers.dispatcher import _DispatchRun

logger = logging.getLogger(__name__)

# Task properties written by this mixin (cleared when a new dispatch starts).
REVIEW_STAGES_KEY = "review_stages"
RISK_REPORT_KEY = "risk_report"


def _with_standards(focus: str | None, run: _DispatchRun) -> str | None:
    """A review stage's focus plus the project's STANDARDS.md (services/dev/quality/standards.py)."""
    block = quality_standards.review_block(getattr(run, "standards", ""))
    if not block:
        return focus
    return f"{focus or 'general correctness'}\n\n{block}"


def _panel_instruction(run: _DispatchRun) -> str:
    """The task as the review panel reads it, with the project's standards."""
    block = quality_standards.review_block(getattr(run, "standards", ""))
    return f"{run.instruction}\n\n{block}" if block else run.instruction


class AutonomyRoundsMixin:
    """Review stages, fix-round gating and the risk report for a dispatch."""

    async def _load_autonomy_policy(self, run: _DispatchRun) -> EffectivePolicy:
        """The owner's policy for this task, in its own session.

        Any failure reads as the neutral policy: no rounds, no stages -- the
        behaviour from before the policy existed. (Auto-approval does not
        rely on this copy: ``auto_gate`` reads the policy again and refuses
        when it cannot.)
        """
        try:
            async with self._session_factory() as session:
                return await load_effective(session, run.tenant_id, run.project_uuid)
        except Exception:
            logger.debug("No autonomy policy for task %s", run.task_id, exc_info=True)
            return NEUTRAL

    async def _round_allowed(
        self, run: _DispatchRun, *, subscription: bool = False
    ) -> tuple[bool, str | None]:
        """Whether one more automatic round may run, and if not, why.

        Fail-closed: the kill switch (paused, or unreadable), the per-task cost
        cap and the Governor all have to say yes. *subscription* (the round
        runs on a subscription account, risk D4) skips the Governor's dollar
        check: the account hook gates that run on plan-window share instead.
        """
        if await autonomy_stopped(run.tenant_id):
            return False, "autonomy is paused (kill switch)"
        if run.spent_usd >= run.cost_cap_usd:
            return False, f"per-task cost cap reached (${run.spent_usd:.2f})"
        if subscription:
            return True, None
        try:
            decision = await governor.authorize(
                run.tenant_id,
                BudgetCategory.DRIVER,
                estimated_usd=run.driver.cost_per_task(),
                interactive=run.interactive
                or runs_on_local_model(run.driver.name, run.packet.persona_model),
            )
        except Exception as exc:
            return False, f"budget could not be checked ({type(exc).__name__})"
        if not decision.allowed:
            return False, f"budget: {decision.reason}"
        return True, None

    async def _persist_task_props(self, run: _DispatchRun, updates: dict[str, Any]) -> bool:
        """Merge *updates* into the task row's properties, in its own session.

        Best-effort like ``_persist_checkpoint``: a throwaway task id (no row)
        or a failed write never breaks the dispatch. True when it was written.
        """
        try:
            pk = uuid.UUID(str(run.task_id))
            async with self._session_factory() as session:
                task = (
                    await session.execute(
                        select(AgentTask).where(
                            AgentTask.id == pk, AgentTask.tenant_id == run.tenant_id
                        )
                    )
                ).scalar_one_or_none()
                if task is None:
                    return False
                props = dict(task.properties or {})
                for key, value in updates.items():
                    if value is None:
                        props.pop(key, None)
                    else:
                        props[key] = value
                task.properties = props
                await session.commit()
                return True
        except Exception:
            logger.debug(
                "Could not store %s for task %s", list(updates), run.task_id, exc_info=True
            )
            return False

    # ── Review stages ─────────────────────────────────────────

    async def _run_review_stages(self, run: _DispatchRun) -> None:
        """Run the owner's review stages in order (Step 6, checks passed).

        Per stage: review the real diff; no objection → next stage; objection
        → a review-fix round if one is left and allowed (the author gets the
        objection as a failed check, the verifier chain re-runs, then *that*
        stage reviews again), else a person decides, as with today's dissent.
        A ``human`` stage stops the chain: the task lands for a person and is
        never auto-approved. A stage that could not run is recorded
        ``unavailable`` and the chain goes on (it refuses auto-approval).
        """
        policy = run.policy
        rounds_left = policy.review_fix_rounds
        rounds_used = 0
        stages = list(policy.review_stages)
        for index, stage in enumerate(stages):
            if stage.reviewer == "human":
                run.review_results.append(stage_record(index, stage, "human"))
                run.review_results.extend(
                    stage_record(i, s, "skipped", note="after a human stage")
                    for i, s in enumerate(stages[index + 1 :], start=index + 1)
                )
                run.autonomy["human_stage"] = True
                break
            reviewer = reviewer_for(stage)
            fix_round = 0
            while True:
                diff_text = await self._worktree_diff(run.workdir)
                verdict = await reviewer.review(
                    run.task_type,
                    run.instruction,
                    diff_text,
                    focus=_with_standards(stage.focus, run),
                )
                if getattr(verdict, "status", None) == "needs_person":
                    # Attention asked, no defect named: a person decides, no fix
                    # round (the auto-gate refuses on this stage's record).
                    run.review_results.append(
                        stage_record(
                            index, stage, "needs_person", concern=verdict.concern,
                            fix_round=fix_round,
                        )
                    )  # fmt: skip
                    break
                if not verdict.ran:
                    run.review_results.append(
                        stage_record(
                            index, stage, "unavailable", note=verdict.concern, fix_round=fix_round
                        )
                    )
                    break
                if verdict.approved:
                    run.review_results.append(
                        stage_record(index, stage, "no_objection", fix_round=fix_round)
                    )
                    break
                run.review_results.append(
                    stage_record(
                        index, stage, "objection", concern=verdict.concern, fix_round=fix_round
                    )
                )
                await self._persist_review_results(run)
                why: str | None = "no review-fix rounds left"
                allowed = False
                if rounds_left > 0:
                    allowed, why = await self._round_allowed(run)
                if not allowed:
                    await self._stage_dissent(run, stage.name, verdict.concern, why)
                    return
                rounds_left -= 1
                rounds_used += 1
                fix_round += 1
                run.autonomy["review_fix"] = {
                    "rounds": rounds_used,
                    "allowed": policy.review_fix_rounds,
                }
                task_events.emit(
                    run.tenant_id, run.task_id, "round",
                    f"review-fix round {rounds_used} of {policy.review_fix_rounds} "
                    f"(stage {stage.name})",
                    data={"kind": "review_fix", "round": rounds_used,
                          "of": policy.review_fix_rounds, "stage": stage.name,
                          "attempt": run.next_attempt}, source="dispatcher",
                )  # fmt: skip
                objection = VerifierResult(
                    f"review:{stage.name}",
                    False,
                    {
                        "concern": verdict.concern or "the reviewer objected",
                        "focus": stage.focus or "general correctness",
                        "hint": "Address this concern in the files as they are now.",
                    },
                )
                attempt = run.next_attempt
                run.next_attempt += 1
                fixed = await self._bounce_task(
                    tenant_id=run.tenant_id,
                    task_id=run.task_id,
                    driver=run.driver,
                    packet=run.packet,
                    workdir=run.workdir,
                    failure_report=[objection],
                    session=run.session,
                    verify_chain=run.verify_chain,
                    acceptance_tests=run.acceptance_tests,
                    run=run,
                    attempt=attempt,
                )
                if fixed is not None and (fixed.metadata or {}).get("worktree_tampered"):
                    run.result = fixed  # vetoed and queued by the tamper check
                    await self._persist_review_results(run)
                    return
                if fixed is None:
                    await self._review_fix_failed(run, stage.name)
                    return
                run.result = fixed
                await self._observe_files_changed(run)
        await self._persist_review_results(run)

    async def _persist_review_results(self, run: _DispatchRun) -> None:
        run.autonomy["review_stages"] = latest_per_stage(run.review_results)
        await self._persist_task_props(run, {REVIEW_STAGES_KEY: list(run.review_results)})

    async def _stage_dissent(
        self, run: _DispatchRun, stage_name: str, concern: str | None, why: str | None
    ) -> None:
        """A stage objected and no fix round is left: a person decides (as today)."""
        driver = run.driver
        text = f"review stage '{stage_name}': {concern or 'unspecified concern'}"
        if why and why != "no review-fix rounds left":
            text += f" (no fix round: {why})"
        await self._emit(
            EventType.SECOND_OPINION_DISSENT,
            {"task_id": run.task_id, "driver": driver.name, "concern": text, "stage": stage_name},
        )
        await self._create_dissent_approval_entry(
            run.tenant_id, run.task_id, driver.name, text, run.session
        )
        result = run.result
        run.result = DriverResult(
            success=False,
            output=result.output,
            error=f"Review stage dissent: {text}",
            cost_usd=result.cost_usd,
            duration_ms=result.duration_ms,
            metadata={
                "needs_human": True,
                "second_opinion_concern": concern,
                "review_stage": stage_name,
            },
        )
        await self._file_objection_approval(
            run, f"review stage '{stage_name}'", "objected", concern
        )
        await self._persist_review_results(run)

    async def _review_fix_failed(self, run: _DispatchRun, stage_name: str) -> None:
        """A review-fix round's driver run or re-verification failed: needs a person."""
        from dataclasses import asdict

        failures = [r for r in run.verifier_results if not r.passed]
        reason = (
            "its driver run failed"
            if run.bounce_outcome == "driver_failed"
            else "verification failed afterwards"
        )
        await self._create_approval_entry(
            run.tenant_id,
            run.task_id,
            run.driver.name,
            failures or list(run.verifier_results),
            run.session,
        )
        result = run.result
        run.result = DriverResult(
            success=False,
            output=result.output,
            error=f"Review-fix round for stage '{stage_name}' failed ({reason}) — needs human review",
            cost_usd=result.cost_usd,
            duration_ms=result.duration_ms,
            metadata={
                "needs_human": True,
                "review_stage": stage_name,
                "verification_failures": [asdict(r) for r in failures],
            },
        )
        await self._persist_review_results(run)

    # ── Risk report + what the approval carries ───────────────

    async def _record_risk_report(self, run: _DispatchRun) -> None:
        """Build and store the change's risk report (Step 6b, before landing).

        Informational unless the owner's ``risk_tolerance`` asks for it. A diff
        that came back empty while files changed is recorded as incomplete,
        which such a condition refuses (never "clean").
        """
        diff_text: str | None = None
        report: dict[str, Any] | None = None
        try:
            diff_text = await self._worktree_diff(run.workdir)
            ctx = run.packet.project_context or {}
            report = build_report(
                diff_text,
                instruction=run.instruction,
                protected_globs=[str(p) for p in ctx.get("protected_paths") or []],
                complete=bool(diff_text) or not run.files_changed,
            )
        except Exception:
            logger.warning("Risk report failed for task %s", run.task_id, exc_info=True)
        else:
            run.autonomy["risk"] = summary(report)
            await self._persist_task_props(run, {RISK_REPORT_KEY: report})
        await self._review_panel(run, diff_text, report)

    # ── Review panel (two local models, risky diffs) ──────────

    async def _review_panel(
        self, run: _DispatchRun, diff_text: str | None, report: dict[str, Any] | None
    ) -> None:
        """Step 6b': the two-model review panel on a risky diff (review_panel.py);
        in shadow mode also on every local-driver code diff.

        ``driver_review_panel_mode``: ``off`` does nothing; ``shadow`` starts
        the panel in the background and returns at once -- it records its
        verdict and gates nothing; ``enforce`` waits for it (each member has
        its timeout) and sends the task to a person -- no auto-open, no
        auto-merge -- on anything but a unanimous approval. An approval never
        approves anything. Never raises.
        """
        mode = settings.driver_review_panel_mode
        if mode not in ("shadow", "enforce"):
            return
        try:
            ctx = run.packet.project_context or {}
            risky = review_panel.risky_reasons(
                report,
                diff_text,
                protected_globs=[str(p) for p in ctx.get("protected_paths") or []],
            )
            if (
                not risky
                and mode == "shadow"
                and review_panel.local_code_diff(getattr(run.driver, "name", None), diff_text)
            ):
                # Shadow reviews every local-driver code diff (review council
                # 2026-11-29): the agreement data needs ordinary changes too.
                risky = ["local-driver code diff"]
            if not risky:
                await self._store_panel(run, review_panel.record(mode, None, skipped="not risky"))
                return
            if await autonomy_stopped(run.tenant_id):
                if mode == "shadow":
                    paused = review_panel.record(mode, None, risky=risky, skipped="kill switch")
                    await self._store_panel(run, paused)
                    return
                stopped = review_panel.aggregate(
                    [
                        review_panel.MemberVerdict(m, review_panel.NOT_REVIEWED, "kill switch")
                        for m in review_panel.panel_models()
                    ]
                )
                await self._panel_done(run, mode, risky, stopped)
                return
            if mode == "shadow":
                if review_panel.in_flight() >= review_panel.MAX_SHADOW_IN_FLIGHT:
                    busy = review_panel.record(mode, None, risky=risky, skipped="panel busy")
                    await self._store_panel(run, busy)
                    return
                review_panel.spawn(
                    self._shadow_panel(run, _panel_instruction(run), diff_text, risky)
                )
                return
            verdict = await review_panel.run_panel(_panel_instruction(run), diff_text)
            await self._panel_done(run, mode, risky, verdict)
        except Exception:
            logger.warning("Review panel failed for task %s", run.task_id, exc_info=True)
            if mode == "enforce":
                failed = review_panel.PanelVerdict(review_panel.NOT_REVIEWED, "the panel failed")
                await self._panel_done(run, mode, ["panel error"], failed)

    async def _shadow_panel(
        self, run: _DispatchRun, instruction: str, diff_text: str | None, risky: list[str]
    ) -> None:
        """The background half of shadow mode: review, then record. Never raises."""
        try:
            verdict = await review_panel.run_panel(instruction, diff_text)
            await self._panel_done(run, "shadow", risky, verdict)
        except Exception:
            logger.warning("Shadow review panel failed for task %s", run.task_id, exc_info=True)

    async def _panel_done(
        self, run: _DispatchRun, mode: str, risky: list[str], verdict: review_panel.PanelVerdict
    ) -> None:
        """Record the verdict; in ``enforce``, hold the task for a person unless all approved."""
        gated = mode == "enforce" and verdict.needs_person
        rec = review_panel.record(mode, verdict, risky=risky, gated=gated)
        if mode == "enforce":
            # Only enforce touches the run: a shadow verdict may arrive after
            # the approval was filed, and must not change it either way.
            run.autonomy["review_panel"] = {
                "verdict": verdict.verdict,
                "members": [{"model": m.model, "verdict": m.verdict} for m in verdict.members],
            }
            if gated:
                run.hold_auto = True
        await self._store_panel(run, rec)
        task_events.emit(
            run.tenant_id, run.task_id, "review_panel",
            f"review panel ({mode}): {verdict.verdict}"
            + (" -- a person decides" if gated else ""),
            data={"mode": mode, "verdict": verdict.verdict, "gated": gated,
                  "members": [m.as_dict() for m in verdict.members], "risky": risky},
            source="review_panel",
        )  # fmt: skip

    async def _store_panel(self, run: _DispatchRun, rec: dict[str, Any]) -> None:
        run.panel_record = rec
        await self._persist_task_props(run, {review_panel.PANEL_KEY: rec})
        if run.outcome_logged:
            # A shadow panel that finished after the dispatch's outcome row
            # was written: put its verdict on that row too.
            await outcome_log.attach_panel(self._session_factory, run.tenant_id, run.task_id, rec)

    @staticmethod
    def _autonomy_payload(run: _DispatchRun) -> dict[str, Any] | None:
        """The ``autonomy`` block of the PR approval payload (None when empty)."""
        return dict(run.autonomy) or None

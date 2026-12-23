"""The clash fix inside the dispatcher: bring the newest base into a task's open PR.

docs/specs/pr-conflict-fix.md. A mixin: ``TaskDispatcher`` inherits
:meth:`ConflictRunMixin.conflict_dispatch` and provides every step it reuses.
services/dev/conflict_fix.py decides when it runs and records what came of it.

Unlike ``continue_task`` it needs no kept session or worktree, so it works for
every driver. The worktree is cut at the newest base with the task's branch
merged on top, uncommitted (drivers/branch_merge.py): the normal checks and the
second opinion then judge the task's change on today's code. The agent edits
only the clashing files and never runs git. A failure lands nothing.
"""

from __future__ import annotations

import logging
import shutil
import tempfile
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.core.events import EventType
from life_graph.drivers import branch_merge
from life_graph.drivers.base import DriverResult
from life_graph.drivers.branch_merge import MergeError, MergePrep
from life_graph.drivers.dispatch_stats import _coerce_project_uuid
from life_graph.drivers.workdir import remove_worktree, resolve_workdir, worktree_intact
from life_graph.models.db import AgentTask, Approval, PrWatch
from life_graph.services.dev import hands_free, task_events
from life_graph.services.dev.autonomy_policy import with_policy_note
from life_graph.services.dev.change_policy import review_if_unreviewed
from life_graph.services.dev.github_pr import _git as github_git
from life_graph.services.dev.quality import standards as quality_standards

if TYPE_CHECKING:
    from life_graph.drivers.dispatcher import _DispatchRun

logger = logging.getLogger(__name__)

MAX_EXCERPT_CHARS = 12_000
MAX_DIFF_CHARS = 20_000


def _excerpts(worktree: Path, prep: MergePrep) -> str:
    """The clashing blocks, with their line numbers (small models find them faster)."""
    parts: list[str] = []
    for clash in prep.clashes:
        path = worktree / clash.path
        if clash.kind != "lines" or not path.is_file():
            continue
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        start = None
        for i, line in enumerate(lines):
            if line.startswith("<<<<<<< "):
                start = i
            elif line.startswith(">>>>>>> ") and start is not None:
                block = "\n".join(lines[start : i + 1])
                parts.append(f"{clash.path}, lines {start + 1} to {i + 1}:\n{block}")
                start = None
    text = "\n\n".join(parts)
    return text if len(text) <= MAX_EXCERPT_CHARS else text[:MAX_EXCERPT_CHARS] + "\n[cut]"


def brief(worktree: Path, prep: MergePrep, instruction: str) -> str:
    """What the agent is asked: resolve these clashes, keep what both sides meant."""
    lines = [
        "Two changes were made at the same time and touch the same lines. One is already in the "
        "project. The other is the task quoted at the end; it is finished and is in this working "
        "tree too. Git could not combine them in the files below. Combine them: edit these files "
        "now, with your editing tools. An answer that only describes the change does nothing.",
        "",
        "Files to fix (edit ONLY these files):",
    ]
    for clash in prep.clashes:
        if clash.kind == "lines":
            lines.append(f"- {clash.path}")
        elif clash.deleted_by == "base":
            lines.append(
                f"- {clash.path}: the project has since removed this file, and the task changed "
                "it. If it is no longer needed, make it empty (it is then deleted); if the task "
                "still needs it, leave it."
            )
        else:
            lines.append(
                f"- {clash.path}: the task removed this file, and the project has since changed "
                "it. If it is no longer needed, make it empty (it is then deleted); if it must "
                "stay, leave it."
            )
    if any(c.kind == "lines" for c in prep.clashes):
        lines += [
            "",
            "In a clashing block, the lines between <<<<<<< and ||||||| are the project's newest "
            "code, the lines between ||||||| and ======= are the code before both changes, and "
            "the lines between ======= and >>>>>>> are the task's change.",
        ]
    lines += [
        "",
        "Rules:",
        "- Keep what BOTH changes meant. Where both added something, keep both.",
        "- Where both changed the same code, write code that does both.",
        "- Where one side renamed something, use the new name everywhere in these files.",
        "- Keep every test of both sides.",
        "- Remove every line starting with <<<<<<<, |||||||, ======= or >>>>>>>.",
        "- Read the file first, then replace each block from its <<<<<<< line up to and including "
        "its >>>>>>> line.",
        "- Change nothing else. Do not run git. Do not redo the task. When it is done, stop.",
    ]
    excerpt = _excerpts(worktree, prep)
    if excerpt:
        lines += ["", "--- THE CLASHES ---", excerpt]
    lines += ["", "--- THE TASK (already done, only so you know what it meant) ---", instruction]
    return "\n".join(lines)


def _failed(run: _DispatchRun, reason: str, outcome: str = "failed") -> None:
    """Replace the run's result: nothing lands, and *reason* goes to the owner."""
    result = run.result or DriverResult(success=False)
    run.unverifiable = []
    run.result = DriverResult(
        success=False,
        output=result.output,
        error=f"Clash not fixed: {reason}",
        cost_usd=result.cost_usd,
        duration_ms=result.duration_ms,
        metadata={**(result.metadata or {}), "conflict": {"outcome": outcome, "reason": reason}},
    )


def _outcome(exc: MergeError) -> str:
    return "person" if isinstance(exc, branch_merge.UnpushedWorkError) else "failed"


def _why(run: _DispatchRun) -> str:
    """The plain reason a run that got past the agent was refused."""
    md = (run.result.metadata if run.result else None) or {}
    concern = md.get("second_opinion_concern") or md.get("second_opinion_reason")
    if concern:
        return f"the reviewer objected: {str(concern)[:200]}"
    checks = [str(f.get("verifier")) for f in md.get("verification_failures") or []]
    if checks:
        return f"these checks failed on the newest code: {', '.join(checks[:6])}"
    return str((run.result.error if run.result else None) or "the run failed")[:250]


# Goes at pushing one fix without the owner; after that its approval just waits.
ALONE_TRIES = 2


def _being_applied(appr: Approval) -> bool:
    """Somebody's approve of this is running (services/approvals.py marks a dead one)."""
    return ((appr.payload or {}).get("execution") or {}).get("state") == "started"


class ConflictRunMixin:
    """:meth:`conflict_dispatch` -- the dispatcher half of the clash fix."""

    async def conflict_dispatch(
        self,
        *,
        tenant_id: str,
        task_id: str,
        instruction: str,
        task_type: str,
        project_id: Any,
        persona_name: str | None,
        session: Any,
        request: dict[str, Any],
        verify_chain: list[str] | None = None,
        acceptance_tests: list[str] | None = None,
        timeout_seconds: int | None = None,
    ) -> DriverResult:
        """Merge the newest base into the task's branch and have the clash resolved.

        *request* is ``properties.conflict_request`` (services/dev/conflict_fix.py).
        ``metadata.conflict`` of the result says how it ended: ``fixed``,
        ``failed`` (may be tried again) or ``person`` (not for an agent).
        """
        # The dispatcher imports this module: its names are read at call time.
        from life_graph.drivers.dispatcher import (
            DEFAULT_COST_CAP_USD,
            _DispatchRun,
            tenant_scratch_root,
        )

        run: _DispatchRun = _DispatchRun(
            tenant_id=tenant_id,
            task_id=task_id,
            instruction=instruction,
            task_type=task_type,
            persona_name=persona_name,
            session=session,
            cost_cap_usd=DEFAULT_COST_CAP_USD,
            interactive=False,  # nobody pressed a button: budget and shares apply
            spec_first=False,
            acceptance_tests=acceptance_tests,
            timeout_seconds=timeout_seconds,
            # AC-3.4: nothing is pushed here. In a hands-free project land_alone does
            # it, once the task's row says what this run made.
            # _land_clash_fix holds every fix; until then this says if a check asked to.
            hold_auto=not hands_free.on(project_id),
        )
        # Its own kind of continuation: same branch, same PR, one approval path.
        run.continuation_round = int(request.get("round") or 1)
        prior = (request.get("prior") or {}).get("result") or {}
        run.earlier_account = str(prior.get("output") or "")
        # The watch tells the owner once; no review notice per failed check.
        self._quiet_tasks = frozenset({task_id})
        scratch: Path | None = None
        try:
            run.project_uuid = _coerce_project_uuid(project_id)
            await self._check_wip_limits(
                tenant_id, run.project_uuid, session, exclude_task_id=task_id
            )
            await self._prepare_packet(
                run, private=False, caller_verify_chain=verify_chain, isolate_workdir=False
            )
            scratch = Path(
                tempfile.mkdtemp(
                    prefix=f"lg_dispatch_{task_id[:8]}_", dir=tenant_scratch_root(tenant_id)
                )
            )
            try:
                await self._merge_newest_base(run, request, scratch)
            except MergeError as exc:
                _failed(run, str(exc), _outcome(exc))
                return run.result
            prep = run.conflict
            if prep.needs_person:
                _failed(run, "; ".join(prep.needs_person[:3]), "person")
                return run.result
            task_events.emit(
                tenant_id, task_id, "round",
                f"clash in {len(prep.files)} file(s)" if prep.files else "merged without a clash",
                data={"kind": "conflict_fix", "files": prep.files[:20], "base": prep.base},
                source="dispatcher",
            )  # fmt: skip
            if not await self._resolve_clash(run):
                return run.result
            await self._check_and_land(run, request)
            await self._finish_dispatch(run)
            return run.result
        finally:
            await self._log_outcome(run)
            if run.worktree is not None:
                await remove_worktree(run.packet, run.worktree, repo_path=run.worktree_origin)
            if scratch is not None:
                shutil.rmtree(scratch, ignore_errors=True)

    @staticmethod
    def _carry_account(run: _DispatchRun, result: DriverResult) -> None:
        """Add the task's own account of its change to what the agent said.

        The checks judge the whole change (``change_explained`` wants every changed
        function named), and this agent only describes the clash it resolved.
        """
        if run.earlier_account and result.success:
            result.output = f"{result.output or ''}\n\n{run.earlier_account}".strip()

    async def _merge_newest_base(
        self, run: _DispatchRun, request: dict[str, Any], scratch: Path
    ) -> None:
        """A fresh worktree at the newest base with the task's branch merged in."""
        ctx = run.packet.project_context
        origin = ctx.get("path")
        base_branch = str(request.get("base_branch") or ctx.get("base_branch") or "")
        if not origin or not Path(origin).is_dir() or not base_branch:
            raise MergeError("the project's folder or base branch is not known")
        await self._end_transaction(run.session)
        head = str(request.get("head") or "")
        run.branch_tip = await branch_merge.branch_tip(origin, str(request["branch"]), head)
        base = await branch_merge.fetch_base(origin, base_branch, github_git)
        ctx["start_commit"], ctx["isolation"] = base, True
        run.workdir, run.worktree = await resolve_workdir(run.packet, scratch)
        if run.worktree is None:
            raise MergeError("no separate working copy could be made")
        run.worktree_origin = origin
        ctx["path"], ctx["isolation"] = str(run.workdir), False
        # Read before the merge: the base branch's own standards.
        run.standards = quality_standards.read(run.workdir)
        run.conflict = await branch_merge.prepare(run.worktree, head)
        # The free formatter may only touch what the agent may.
        ctx["autofix_only"] = sorted({*run.conflict.files, *run.conflict.task_tests})
        run.base_commit = base

    async def _resolve_clash(self, run: _DispatchRun) -> bool:
        """The agent's part, when there is one; False when the run ends here."""
        prep = run.conflict
        if prep.clean:
            # AC-2.2: git combined them after all. Only the checks run.
            run.driver = _GitMerge()
            run.result = DriverResult(success=True, output="Merged without a clash.")
            self._carry_account(run, run.result)
            await self._check_files_changed(run)
            return True
        run.packet.instruction = brief(run.worktree, prep, run.instruction)
        block = quality_standards.instruction_block(run.standards)
        if block:
            run.packet.instruction += f"\n\n{block}"
        run.driver = await self._select_driver(
            run.task_type, run.persona_name, run.tenant_id, run.session,
            persona=run.persona, project_id=run.project_uuid,
        )  # fmt: skip
        await self._apply_start_floor(run)
        denied = await self._budget_gate(run)
        if denied is not None:
            run.result = denied
            _failed(run, str(denied.error), "waiting")
            return False
        await self._emit(
            EventType.DRIVER_DISPATCHED,
            {"task_id": run.task_id, "driver": run.driver.name, "task_type": run.task_type,
             "tenant_id": run.tenant_id, "conflict_fix": True},
        )  # fmt: skip
        await self._end_transaction(run.session)
        await self._run_driver(run, prepared=True)
        await self._check_worktree_link(run)
        if not run.result.success:
            _failed(run, _why(run))
            return False
        self._carry_account(run, run.result)
        return True

    async def _check_and_land(self, run: _DispatchRun, request: dict[str, Any]) -> None:
        """Judge what is in the worktree, run every check, then land it as a merge."""
        prep, tree = run.conflict, run.worktree
        try:
            refused = await branch_merge.problem(tree, prep)
            if refused:
                _failed(run, refused)
                return
            await self._check_files_changed(run)
            if run.result.success and run.verify_chain:
                await self._verify_result(run)
            if run.unverifiable:
                names = ", ".join(r.verifier for r in run.unverifiable)
                _failed(run, f"these checks could not run: {names}")
                return
            if not run.result.success:
                _failed(run, _why(run))
                return
            if not worktree_intact(tree, run.worktree_origin):
                _failed(run, "the working copy was tampered with")
                return
            # Again: a bounce re-ran the agent after the first look.
            refused = await branch_merge.problem(tree, prep)
            if refused:
                _failed(run, refused)
                return
            await self._land_clash_fix(run, request)
        except MergeError as exc:
            _failed(run, str(exc), _outcome(exc))

    async def _land_clash_fix(self, run: _DispatchRun, request: dict[str, Any]) -> None:
        from life_graph.drivers.dispatcher import ui_needs_person

        prep, branch = run.conflict, str(request["branch"])
        diff = await branch_merge.fix_diff(run.worktree, prep)
        await self._record_risk_report(run)
        # The pull request was one that may merge by itself, and no review step of
        # this run asked for a person.
        alone = (
            bool(request.get("auto_merge"))
            and not run.hold_auto
            and not ui_needs_person(run.verify_chain, run.verifier_results)
        )
        run.hold_auto = True
        base_branch = str(request.get("base_branch") or "the base branch")
        commit = await branch_merge.land(
            run.worktree, prep, branch, f"Merge {base_branch} into {branch}", run.branch_tip
        )
        run.landed_branch = branch
        kept = request.get("kept_worktree")
        run.result.metadata = {
            **(run.result.metadata or {}),
            "landed_branch": branch,
            "conflict": {
                "outcome": "fixed",
                "files": prep.files,
                "base": prep.base,
                "head": commit,
                "kept_moved": bool(kept)
                and await branch_merge.advance_kept(Path(kept), prep, commit),
            },
        }
        if run.tracker:
            run.tracker.record_stage("landed", metadata={"branch": branch})
            await self._persist_checkpoint(run)
        await self._file_landed_approval(
            run,
            branch,
            {
                "kind": "conflict_fix",
                "round": run.continuation_round,
                "base_commit": prep.base,
                "pr_url": request.get("pr_url"),
                "pr_number": request.get("pr_number"),
                "files": prep.files,
                "deleted": [c.path for c in prep.clashes if c.kind == "deleted"],
                "diff": diff[:MAX_DIFF_CHARS],
                "truncated": len(diff) > MAX_DIFF_CHARS,
                "alone": alone,
            },
        )

    async def land_alone(self, session: Any, tenant_id: str, task_id: str) -> bool:
        """Push and merge a clash fix without the owner (docs/specs/hands-free-projects.md).

        Runs after conflict_rows.finish, so a crash here leaves a finished task with an
        "Update PR" approval that can still be tapped, never a second fix on top of a
        pushed one. True when the update was pushed.
        """
        task = await session.get(AgentTask, uuid.UUID(task_id))
        if task is None or task.tenant_id != tenant_id or not hands_free.on(task.project_id):
            return False
        if ((task.properties or {}).get("conflict_fix") or {}).get("outcome") != "fixed":
            return False
        appr = (
            await session.execute(
                select(Approval)
                .where(
                    Approval.tenant_id == tenant_id,
                    Approval.source_ref == task_id,
                    Approval.kind == "driver_pr",
                    Approval.status == "pending",
                )
                .order_by(Approval.created_at.desc())
                .limit(1)
            )
        ).scalar_one_or_none()
        payload = dict((appr.payload if appr is not None else None) or {})
        fix = payload.get("continuation") or {}
        if fix.get("kind") != "conflict_fix" or not fix.get("alone"):
            return False
        # Counted first: retry_alone tries again after a crash, but not for ever.
        tries = int(fix.get("alone_tries") or 0) + 1
        payload["continuation"] = {**fix, "alone_tries": tries}
        appr.payload = payload
        await session.commit()
        reviewed = await review_if_unreviewed(payload, again=True)
        # That took a while: the owner may have decided, or stopped the watch.
        await session.refresh(appr, with_for_update=True)
        if appr.status != "pending" or _being_applied(appr):
            await session.rollback()
            return False
        watch = await session.scalar(
            select(PrWatch.state).where(PrWatch.tenant_id == tenant_id, PrWatch.task_id == task.id)
        )
        if watch == "stopped":
            why = "needs review: you stopped watching this pull request"
            appr.payload = with_policy_note(payload, why)
        elif reviewed is None and "second_opinion" not in (payload.get("change") or {}):
            appr.payload = with_policy_note(
                payload, "needs review: the second reviewer could not run"
            )
        else:
            # The claim a person's approve takes (services/approvals.py): from its commit
            # on, a tap is told "being applied" instead of being overwritten here.
            now = datetime.now(UTC).isoformat()
            claim = {"state": "started", "attempt_id": uuid.uuid4().hex, "attempt": tries,
                     "started_at": now, "by": "auto: land_alone"}  # fmt: skip
            appr.payload = {**(reviewed or payload), "auto_merge": True, "execution": claim}
            await session.commit()
            await self._auto_open_pr(
                appr, str(payload.get("driver") or ""), task.project_id, session
            )
            done = {k: v for k, v in appr.payload.items() if k != "execution"}
            if appr.status != "pending":
                done["execution"] = {
                    **claim, "state": "done", "finished_at": datetime.now(UTC).isoformat(),
                }  # fmt: skip
            appr.payload = done
        opened = appr.status != "pending"
        await session.commit()
        if not opened:
            await self._tell_waiting(appr)
        return opened

    async def _tell_waiting(self, appr: Approval) -> None:
        await self._emit(
            EventType.APPROVAL_FILED,
            {"tenant_id": appr.tenant_id, "kind": "driver_pr", "approval_id": str(appr.id),
             "title": appr.title, "detail": appr.detail},
        )  # fmt: skip

    async def retry_alone(self, session_factory: Any) -> int:
        """Finish what an interrupted :meth:`land_alone` left undecided; how many it tried."""
        before = datetime.now(UTC) - timedelta(minutes=30)
        async with session_factory() as session:
            rows = (
                await session.execute(
                    select(Approval).where(
                        Approval.kind == "driver_pr",
                        Approval.status == "pending",
                        Approval.updated_at < before,
                        Approval.payload["continuation"]["alone"].astext == "true",
                    )
                )
            ).scalars()
            found = rows.all()
            tried = 0
            for appr in found:
                if (appr.payload.get("autonomy") or {}).get("policy_note") or _being_applied(appr):
                    continue
                if int(appr.payload["continuation"].get("alone_tries") or 0) >= ALONE_TRIES:
                    why = f"it could not be pushed in {ALONE_TRIES} tries"
                    appr.payload = with_policy_note(appr.payload, why)
                    await session.commit()
                    await self._tell_waiting(appr)
                    continue
                tried += 1
                async with session_factory() as own:
                    await self.land_alone(own, appr.tenant_id, appr.source_ref)
        return tried


class _GitMerge:
    """Stands in for the driver when git merged both sides and no agent ran."""

    name = "git-merge"

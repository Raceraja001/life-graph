"""Task Dispatcher — selects driver, enforces limits, manages one-bounce.

Selection logic:
1. Persona pin (if persona specifies a driver)
2. Cheapest capable trusted driver (success rate >= 0.6)
3. Fallback to 'local'

Limits:
- WIP: 2 per project, 5 per tenant
- Cost cap: $2 per task default

One-bounce rule:
- Failed verification → re-dispatch once with failure report
- Second failure → needs_human in approval queue

Owner-enabled fix rounds (docs/specs/agent-drivers.md, "Autonomy policy",
2026-11-27): with ``verify_fix_rounds`` > 0 a still-failing bounce gets up to
that many more rounds, and with review stages a stage's objection may go back
to the author for up to ``review_fix_rounds`` rounds -- each budget- and
kill-switch-gated and recorded as a verification attempt. Default 0 = the
one-bounce rule above, unchanged. Rounds never approve anything.
"""

from __future__ import annotations

import asyncio
import hashlib
import logging
import re
import tempfile
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any

from life_graph.config import settings
from life_graph.core.budget import BudgetCategory
from life_graph.core.events import EventBus, EventType
from life_graph.drivers import escalation
from life_graph.drivers.base import READ_ONLY_TASK_TYPES, ContextPacket, DriverResult
from life_graph.drivers.conflict_run import ConflictRunMixin
from life_graph.drivers.context import ContextPacketBuilder
from life_graph.drivers.continue_run import ContinueRunMixin
from life_graph.drivers.dispatch_approvals import (  # noqa: F401  (re-exported)
    AUTO_PR_MERGE_RATE,
    ApprovalFilingMixin,
    end_transaction,
)
from life_graph.drivers.dispatch_stats import (  # noqa: F401  (re-exported)
    MAX_WIP_PER_PROJECT,
    MAX_WIP_PER_TENANT,
    DriverStatsMixin,
    _coerce_project_uuid,
)
from life_graph.drivers.errors import (  # noqa: F401  (DispatchError: re-exported)
    ClaudePausedError,
    DispatchError,
)
from life_graph.drivers.execution_guard import (
    ExecutionCheckpointTracker,
    verify_independent_completion,
)
from life_graph.drivers.ladder_steps import LadderMixin, _review_entry
from life_graph.drivers.mockup_step import MockupMixin
from life_graph.drivers.plan_spec import (  # noqa: F401  (re-exported)
    _PLAN_ONLY_PREFIX,
    _PLAN_READ_TOOLS,
    _SPEC_FIRST_PREFIX,
    _extract_spec,
    _parse_tasks,
    plan_only_prefix,
)
from life_graph.drivers.product_spec_step import ProductSpecMixin
from life_graph.drivers.registry import driver_registry, selection_key
from life_graph.drivers.review_stages import AutonomyRoundsMixin
from life_graph.drivers.run_health import RunHealthMixin
from life_graph.drivers.seed_branches import (
    apply_handoffs,
    commit_seed,
    seed_report,
    unresolved_markers,
)
from life_graph.drivers.steering import SteeringMixin
from life_graph.drivers.triage_step import TriageMixin
from life_graph.drivers.verify_chain import (  # noqa: F401  (re-exported)
    DEFAULT_VERIFY_CHAIN,
    _resolve_verify_chain,
    _with_required_checks,
    runs_on_local_model,
    with_kind_checks,
)
from life_graph.drivers.workdir import (
    diff_against_head,
    escaping_symlinks,
    preserve_verified_work,
    remove_worktree,
    resolve_workdir,
    worktree_intact,
)
from life_graph.models.db import AgentTask, Approval, VerificationRun
from life_graph.services.design import house_rules
from life_graph.services.dev import (
    hands_free,
    kept_diff,
    task_events,
    team_rungs,
    test_target,
    ui_inrun,
    ui_target,
    unseen_web,
)
from life_graph.services.dev.autonomy_policy import NEUTRAL, EffectivePolicy
from life_graph.services.dev.change_policy import policy_from_project
from life_graph.services.dev.quality import standards as quality_standards
from life_graph.services.dev.second_opinion import ReviewVerdict
from life_graph.services.dev.verifiers import (  # noqa: F401  (failure_text: re-exported)
    BOUNCE_TASK_MARKER,
    VerifierResult,
    failed_checks,
    failure_text,
    mechanical_autofix,
    verifier_chain,
)
from life_graph.services.governor import governor

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

    from life_graph.drivers.branch_merge import MergePrep

logger = logging.getLogger(__name__)

# A coding task that left no file changed did not do the task (Step 4c) -- the
# two types the dispatcher has always enforced that on.
_CHANGE_REQUIRED_TASK_TYPES = ("code", "code_change")
# The wider set execution_guard.verify_independent_completion treats as code.
# The diff's file list is read for all of them so the independent-completion
# gate has evidence to weigh; "plan" and "general" are deliberately absent, so
# no task type that legitimately changes nothing gets a `git add -A` pass.
_CODE_TASK_TYPES = ("code", "code_change", "bugfix", "refactor", "feature")

# "No changes needed" (2026-11-28): a code run that finished normally, changed
# nothing, and *says* there was nothing to change -- a nightly health check that
# found the tree clean -- ends as its own outcome instead of failing Step 4c.
# Plain rules, no model call (CHARTER invariant 1). Fail-closed: the statement
# must be explicit and about need ("no changes are needed", "nothing to fix",
# "already fixed"), never "all done" / "tests pass" (task ade60cc6 claimed
# success with an empty diff); and a question, an edit claim or a refusal in
# the same output disqualifies it.
NO_CHANGES_OUTCOME = "no_changes"
_NO_CHANGE_STATEMENT = re.compile(
    r"\bno\s+(?:further\s+|code\s+|source\s+|file\s+)?(?:changes?|fix(?:es)?|edits?)"
    r"\s+(?:(?:is|are|was|were)\s+)?(?:needed|required|necessary|warranted)\b"
    r"|\bnothing\s+(?:(?:in|here|that)\s+\S+\s+)?(?:to|needs?\s+to\s+be|needed\s+to\s+be)"
    r"\s+(?:fix(?:ed)?|change(?:d)?|do(?:ne)?|update(?:d)?)\b"
    r"|\bnothing\s+(?:needs|needed|required)\s+(?:fixing|changing|changes?)\b"
    r"|\balready\s+(?:been\s+)?(?:fixed|resolved|implemented|in\s+place|up\s+to\s+date)\b",
    re.IGNORECASE,
)
_EDIT_CLAIM = re.compile(
    r"\b(?:I|I've|I\s+have|we|we've)\s+(?:also\s+|now\s+|just\s+)?"
    r"(?:added|changed|updated|modified|edited|created|wrote|implemented|refactored|renamed|"
    r"deleted|removed|fixed|patched|applied)\b"
    r"|^\s*(?:[-*\u2022]\s+|\d+[.)]\s+)?(?:Added|Changed|Updated|Modified|Edited|Created|Wrote|"
    r"Implemented|Refactored|Renamed|Deleted|Removed|Fixed|Patched)\b",
    re.MULTILINE,
)
_REFUSAL = re.compile(
    r"\b(?:can(?:no|')t|cannot|unable\s+to|won't|will\s+not|not\s+(?:allowed|permitted)|"
    r"permission|denied|blocked)\b",
    re.IGNORECASE,
)


def states_no_change_needed(output: str | None) -> bool:
    """Whether a run's final message says, explicitly, that nothing needed changing.

    True only for an explicit statement of no need (see ``_NO_CHANGE_STATEMENT``)
    with no question, no claim of having edited something and no refusal in the
    same text -- each of those means the run did not conclude "nothing to do".
    """
    text = (output or "").strip()
    if not text or not _NO_CHANGE_STATEMENT.search(text):
        return False
    lines = text.splitlines()
    if any(ln.rstrip().endswith("?") or re.search(r"\?\s+\S", ln) for ln in lines):
        return False
    return not (_EDIT_CLAIM.search(text) or _REFUSAL.search(text))


def is_no_changes(result: DriverResult | None) -> bool:
    """Whether *result* is the "no changes needed" outcome (Step 4c)."""
    return bool(
        result is not None
        and not result.success
        and not result.error
        and (result.metadata or {}).get("outcome") == NO_CHANGES_OUTCOME
    )


# `diff --git a/<pre> b/<post>`, with git's optional quoting of paths that
# contain whitespace. Non-greedy so the ` b/` separator wins over a path that
# happens to contain " b/" itself.
_DIFF_GIT_HEADER = re.compile(r'^diff --git "?a/(?P<pre>.+?)"? "?b/(?P<post>.+?)"?$')

# ── Constants ────────────────────────────────────────────────

DEFAULT_COST_CAP_USD = 2.0
MIN_TRUST_THRESHOLD = 0.6


async def _head_sha(workdir: Any) -> str | None:
    try:
        proc = await asyncio.create_subprocess_exec(
            "git", "rev-parse", "HEAD", cwd=str(workdir),
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL,
        )  # fmt: skip
        out, _ = await proc.communicate()
        return out.decode().strip() or None if proc.returncode == 0 else None
    except Exception:
        return None


def ui_needs_person(verify_chain: Any, verifier_results: Any = None) -> bool:
    """Whether this change touched UI that ``ui_geometry`` checked, while
    ``driver_ui_auto_merge`` is off: then it never auto-merges, whatever the
    project's ``auto_merge`` says. The verifier is new (2026-12-01; its first
    dogfood run failed three tasks on its own bugs), so until it has a track
    record a person reads every UI diff. With results, a check that skipped
    (no UI file) does not count; without them (a resumed landing) the chain
    having the check does -- with_kind_checks adds it only for UI diffs."""
    if settings.driver_ui_auto_merge:
        return False
    if verifier_results:
        return any(
            r.verifier == "ui_geometry" and not (r.evidence or {}).get("skipped")
            for r in verifier_results
        )
    return "ui_geometry" in (verify_chain or [])


async def _discard_worktree(worktree: Path | None, origin: str) -> None:
    """Remove a kept worktree that will not be landed (best-effort)."""
    if worktree is None or not Path(worktree).exists():
        return
    packet = ContextPacket(
        task_id=uuid.uuid4(), tenant_id="-", task_type="code", instruction="-",
        project_context={"path": origin},
    )  # fmt: skip
    await remove_worktree(packet, Path(worktree), repo_path=origin)


def _driver_timeout(driver: Any, run: Any) -> int:
    """The driver's own per-call limit, or the task's (bounded) override."""
    own = int(getattr(driver, "dispatch_timeout", 300))
    override = getattr(run, "timeout_seconds", None) if run is not None else None
    if not override:
        return own
    return max(30, min(int(override), int(settings.dev_task_max_timeout_seconds)))


@dataclass(frozen=True)
class _NamedDriver:
    """Stands in for a driver no longer registered, on a resume (name only)."""

    name: str


# A persona whose driver is "auto" lets the dispatcher choose per project.
AUTO_DRIVER = "auto"
# Below this merge rate (once established) a driver is skipped for a project.
POOR_MERGE_RATE = 0.5


def tenant_scratch_root(tenant_id: str) -> str:
    """A private (0700) parent for one tenant's dispatch scratch dirs and worktrees.

    One customer's agent work never shares a directory with another's, and
    a scratch dir's path says whose it is. The tenant id is reduced to safe
    characters; it is already validated, this only keeps it a single name.
    """
    safe = re.sub(r"[^A-Za-z0-9_-]", "_", tenant_id or "unknown")[:64]
    root = Path(tempfile.gettempdir()) / "lg-tenants" / safe
    root.mkdir(parents=True, exist_ok=True)
    root.chmod(0o700)
    return str(root)


# Registry settings the verifier chain reads (never from the worktree, which
# the agent controls). One list, so the first attempt and the bounce agree.
SANDBOX_SETTINGS: tuple[str, ...] = (
    "sandbox_setup",
    # Extra hosts (and "path") setup may fetch from (services/dev/setup_guard.py).
    "sandbox_setup_allow",
    "sandbox_test_command",
    "sandbox_test_timeout",
    "sandbox_toolchain",
    "sandbox_js_test_runner",
    "sandbox_start_command",
    "sandbox_app_port",
    "sandbox_e2e_command",
    "sandbox_e2e_timeout",
    # Thresholds for the proof checks (services/dev/proof_checks.py).
    "diff_coverage_min",
    "mutation_min_kill",
    # How ui_geometry starts the app and which pages it renders (services/dev/ui_recipe.py).
    "ui_recipe",
    # Modes, limits and exclusions of the quality gates (services/dev/quality/config.py).
    "quality_gates",
)


_CODE_CONTEXT_TIMEOUT_SECONDS = 30


def _crashed(error: BaseException) -> bool:
    """Whether *error* deserves a traceback: waiting for Claude's login is no crash."""
    return not isinstance(error, ClaudePausedError)


async def _code_context(workdir: Path, instruction: str) -> str:
    """Callers/callees of the symbols *instruction* names. "" on any failure.

    Built from the task's own worktree (fresh, never stale), off the event
    loop since parsing a few hundred files is CPU and disk work. Best-effort:
    a context that can't be built must never fail a dispatch.
    """
    if not settings.driver_code_context_enabled:
        return ""
    try:
        from life_graph.services.dev.code_graph import build_graph, context_for

        graph = await asyncio.wait_for(
            asyncio.to_thread(build_graph, workdir), timeout=_CODE_CONTEXT_TIMEOUT_SECONDS
        )
        return context_for(graph, instruction)
    except Exception:
        logger.warning("Could not build code context for %s", workdir, exc_info=True)
        return ""


async def _test_target_context(workdir: Path, instruction: str, budget: int) -> str:
    """For a "write tests for X" task: X's real source and signature, the
    project's fixture names and one sibling test file (services/dev/test_target.py).
    "" for any other task, or on any failure; never more than *budget* chars."""
    if not settings.driver_test_context_enabled or budget <= 0:
        return ""
    try:
        if not test_target.is_test_task(instruction):
            return ""
        return await asyncio.wait_for(
            asyncio.to_thread(test_target.build_context, workdir, instruction, budget),
            timeout=_CODE_CONTEXT_TIMEOUT_SECONDS,
        )
    except Exception:
        logger.warning("Could not build test-target context for %s", workdir, exc_info=True)
        return ""


def _house_rules_block(project_context: dict | None, instruction: str) -> str:
    """The house-rules block for a UI task of a project that follows them, else ""."""
    rules = house_rules.for_project((project_context or {}).get("house_rules"))
    if rules is None or not ui_target.is_ui_task(instruction):
        return ""
    return house_rules.instruction_block(rules)


async def _ui_target_context(
    workdir: Path, instruction: str, design_system: object, budget: int
) -> str:
    """For a UI task: the project's token names, the components the target
    uses and one sibling page (services/dev/ui_target.py). "" for any other
    task, a project without a design_system, or on any failure."""
    if not settings.driver_ui_context_enabled or budget <= 0 or not design_system:
        return ""
    try:
        if not ui_target.is_ui_task(instruction):
            return ""
        return await asyncio.wait_for(
            asyncio.to_thread(ui_target.build_context, workdir, instruction, design_system, budget),
            timeout=_CODE_CONTEXT_TIMEOUT_SECONDS,
        )
    except Exception:
        logger.warning("Could not build UI-target context for %s", workdir, exc_info=True)
        return ""


def _test_context_budget(packet: ContextPacket) -> int:
    """Characters the test-target block may add: the instruction may use at most
    half of the packet's budget (chars ~ 4 x tokens), leaving the rest for the
    project, procedures and preferences sections."""
    return max(0, packet.max_tokens * 4 // 2 - len(packet.instruction or ""))


def _changed_paths(diff_text: str) -> list[str]:
    """The repository-relative paths named by a unified diff's ``diff --git`` headers.

    The post-image path (``b/...``) is the one that exists after the change,
    so a rename reads as its new name. git writes both sides even for a pure
    deletion, so the pre-image is only a fallback for a header shaped
    unexpectedly.
    """
    paths: list[str] = []
    for line in (diff_text or "").splitlines():
        if not line.startswith("diff --git "):
            continue
        m = _DIFF_GIT_HEADER.match(line)
        if m is None:
            continue
        path = m.group("post") or m.group("pre")
        if path and path not in paths:
            paths.append(path)
    return paths


@dataclass
class _DispatchRun:
    """What one dispatch_task call carries from step to step.

    The inputs are fixed at the start; each step fills in or replaces the
    rest. A step that turns the outcome into a failure replaces ``result``
    with a fresh DriverResult, and every later step reads that one.
    """

    tenant_id: str
    task_id: str
    instruction: str
    task_type: str
    persona_name: str | None
    session: Any
    cost_cap_usd: float
    interactive: bool
    spec_first: bool
    acceptance_tests: list[str] | None
    # A per-task ceiling for each driver call (Stage 4); None = the driver's own.
    timeout_seconds: int | None = None
    project_uuid: Any = None
    packet: ContextPacket | None = None
    persona: Any = None
    driver: Any = None
    verify_chain: list[str] | None = None
    workdir: Path | None = None
    worktree: Any = None
    worktree_origin: str | None = None
    result: DriverResult | None = None
    unverifiable: list[VerifierResult] = field(default_factory=list)
    spec_text: str | None = None
    tracker: ExecutionCheckpointTracker | None = None
    # The paths this run actually changed, as read from the worktree's own
    # diff -- None while nothing has been observed yet, which is NOT the
    # same fact as "it changed nothing" (see _observe_files_changed).
    files_changed: list[str] | None = None
    # The verifier verdicts that judged the result currently in `result` --
    # replaced by the bounce's own re-verification, so the independent
    # completion gate never weighs a superseded attempt's checks.
    verifier_results: list[VerifierResult] = field(default_factory=list)
    # The owner's autonomy policy for this task (services/dev/autonomy_policy.py):
    # NEUTRAL unless a policy row exists, which is today's behaviour exactly.
    policy: EffectivePolicy = NEUTRAL
    # The verification attempt the next re-dispatch records (1 = first pass,
    # 2 = the bounce, 3+ = owner-enabled fix rounds).
    next_attempt: int = 2
    # What this dispatch's driver calls cost so far (the per-task cap for rounds).
    spent_usd: float = 0.0
    # How the last re-dispatch ended: passed | verify_failed | driver_failed | tampered.
    bounce_outcome: str | None = None
    # Every review-stage result, in order (properties.review_stages).
    review_results: list[dict] = field(default_factory=list)
    # What the approval payload carries for the owner's conditions ("autonomy").
    autonomy: dict = field(default_factory=dict)
    # Run health (drivers/run_health.py, Phase 3b part 2): the latest CLI
    # session {driver, session_id, account_id}, the accounts this task already
    # ran on (one attempt per account), and the nudges used.
    session_ref: dict | None = None
    accounts_tried: set = field(default_factory=set)
    nudges: int = 0
    # continue_task: which continuation this is (0 = a fresh dispatch), the
    # commit the task's branch started from, and the branch it landed on.
    continuation_round: int = 0
    base_commit: str | None = None
    landed_branch: str | None = None
    # Phase 4b (teams, arena): "branch" = land on the task's branch and stop
    # there (no approval, no PR: a team worker's hand-off); the hand-offs to
    # apply to the fresh worktree first ({"handoffs": [...], "commit": bool});
    # what applying them did; a driver and/or account this task is pinned to
    # (an arena racer); and hold_auto = never auto-open or auto-merge.
    handoff: str | None = None
    seed: dict | None = None
    seed_results: list = field(default_factory=list)
    seed_error: str | None = None
    seed_conflicts: list[str] = field(default_factory=list)
    driver_pin: str | None = None
    account_pin: str | None = None
    hold_auto: bool = False
    # A skills-benchmark run (services/skills/bench.py): {"run_id", "arm", "digest",
    # "task_key", "base_commit"}. Starts from base_commit, is graded, never lands,
    # files no review notice and gets no second opinion.
    skill_bench: dict | None = None
    # Escalation ladder, starting floor, outcome log (2026-11-28,
    # drivers/escalation.py, services/dev/outcome_log.py): when the dispatch
    # began; where it started and why; whether a pin forbids climbing; each
    # climb (or refused climb); whether the ladder/floor put it on the top
    # rung; the persona's own model (a driver-only rung restores it); the
    # default second-opinion verdict; and whether the outcome row was written.
    started_at: float = field(default_factory=time.monotonic)
    start_driver: str | None = None
    start_model: str | None = None
    start_reason: str = "selection"
    floor_trigger: str | None = None
    failed_before: bool = False
    pinned: bool = False
    pin_allows_escalation: bool = True
    escalations: list[dict] = field(default_factory=list)
    reached_top: bool = False
    persona_model: str | None = None
    second_opinion: dict | None = None
    outcome_logged: bool = False
    # The review panel's stored record (review_stages._store_panel), for the outcome row.
    panel_record: dict[str, Any] | None = None
    # A team worker's retry (services/dev/team_rungs.apply_team_rung): the attempt
    # it replaces, from which rung to which, and why (properties.team_retry).
    team_retry: dict[str, Any] | None = None
    # Steering messages (2026-11-28, drivers/steering.py): the steering turns
    # this dispatch ran, and the messages its start carried (marked delivered
    # once the driver was called) and where they went.
    steer_turns: int = 0
    start_messages: list[str] = field(default_factory=list)
    start_messages_via: str = "instruction"
    # The triage gate (drivers/triage_step.py): its verdict record, and whether
    # it stopped the run before the driver (parked with a question, or unverified).
    triage: dict[str, Any] | None = None
    triage_halted: bool = False
    # Mockup-first (drivers/mockup_step.py): parked on the owner's mockup approval, and the
    # approved mockup's phone landmarks for ui_geometry to compare the result with.
    mockup_halted: bool = False
    mockup_landmarks: list[dict[str, Any]] | None = None
    # The project's STANDARDS.md as the base branch has it (services/dev/quality/standards.py):
    # sent with the task and given to the review stages and panel.
    standards: str = ""
    # The approved preview page put back as the build's reference (preview path):
    # removed before the change is verified and lands.
    mockup_reference: str | None = None
    # Stage 1 of local coding (ladder_steps._stage1_floor) and the waits for
    # the resident model to swap back in (services/llm/resident_swap.py).
    local_scope: dict[str, Any] | None = None
    swap_waits: list[dict[str, Any]] = field(default_factory=list)
    swap_token: Any = None
    # The clash fix (drivers/conflict_run.py): the merge this run resolves.
    conflict: MergePrep | None = None
    branch_tip: str = ""  # where the task's branch stood when the clash fix began
    # What the task's agent said about its change then: the checks read it again.
    earlier_account: str = ""


class TaskDispatcher(
    DriverStatsMixin,
    ApprovalFilingMixin,
    AutonomyRoundsMixin,
    RunHealthMixin,
    ContinueRunMixin,
    ConflictRunMixin,
    LadderMixin,
    SteeringMixin,
    TriageMixin,
    MockupMixin,
    ProductSpecMixin,
):
    """Selects driver, enforces limits, runs verification, manages one-bounce.

    The dispatcher is the central orchestrator for sending tasks to
    agent drivers. It builds context packets, selects the best driver,
    dispatches with timeout, verifies results, and records stats.
    """

    def __init__(
        self,
        session_factory: callable,
        event_bus: EventBus | None = None,
        reviewer=None,
    ) -> None:
        self._session_factory = session_factory
        self._event_bus = event_bus
        self._context_builder = ContextPacketBuilder()
        self._reviewer = reviewer or self._build_default_reviewer()

    @staticmethod
    def _build_default_reviewer():
        """Build the second-opinion reviewer from settings (off by default).

        Backed by PR-Agent (services/dev/pr_agent_review.py), which reads the
        actual diff rather than the driver's narrative account of it —
        same settings surface (driver_second_opinion_enabled/_model) the
        older thin LLM-skim reviewer used, same gate position.
        """
        from life_graph.config import settings
        from life_graph.services.dev.pr_agent_review import PRAgentReviewer

        return PRAgentReviewer(
            model=settings.driver_second_opinion_model or settings.agent_llm_model,
            enabled=settings.driver_second_opinion_enabled,
            bin_path=settings.driver_pr_agent_bin,
        )

    async def dispatch_task(
        self,
        tenant_id: str,
        task_id: str,
        instruction: str,
        task_type: str = "general",
        project_id: str | None = None,
        session: AsyncSession | None = None,
        persona_name: str | None = None,
        private: bool = False,
        cost_cap_usd: float = DEFAULT_COST_CAP_USD,
        verify_chain: list[str] | None = None,
        interactive: bool = False,
        isolate_workdir: bool = False,
        spec_first: bool = False,
        acceptance_tests: list[str] | None = None,
        timeout_seconds: int | None = None,
        handoff: str | None = None,
        seed: dict | None = None,
        driver_pin: str | None = None,
        account_pin: str | None = None,
        hold_auto: bool = False,
        skill_bench: dict | None = None,
    ) -> DriverResult:
        """Dispatch a task through the full driver pipeline.

        Steps (each a method below, in this order):
        1. Check WIP limits
        2. Build the context packet, scoped to the persona   (_prepare_packet)
        3. Select driver, then the Governor budget gate       (_budget_gate)
        4. Dispatch in the resolved workdir                   (_run_driver)
           4t. first, the readiness / bug triage gate: reproduce or
               write criteria, else park with one question     (_triage_gate)
           4m. a larger UI change: a themed mockup, parked for
               the owner's approval; once approved, built from (_mockup_gate)
           4s. the owner's steering messages, one more turn   (_steer)
           4b. worktree .git link intact                      (_check_worktree_link)
           4c. a code task changed some file, or said nothing
               needed changing ("no changes needed")           (_check_files_changed)
        5. Run verifier chain, auto-fix once                  (_verify_result)
        6. Unverifiable, bounce once, plan spec, or second opinion
           6b. Land the verified work on a branch             (_land_verified_work)
        7. Record stats + emit events                         (_finish_dispatch)

        Each step reads and updates one _DispatchRun; a step that turns the
        outcome into a failure replaces ``run.result`` and later steps see it.

        Args:
            tenant_id: Tenant scope.
            task_id: The task being dispatched.
            instruction: Natural language task description.
            task_type: Category of work (code, research, etc.).
            project_id: Optional project context.
            session: Optional session (creates one if None).
            persona_name: Optional persona pin for driver selection.
            private: If True, strip memories/preferences.
            cost_cap_usd: Maximum cost allowed for this dispatch.
            verify_chain: List of verifier names to run.
            handoff: ``"branch"`` lands the verified work on the task's branch
                and files no approval (a team worker, Phase 4b).
            seed: hand-offs to apply to the fresh worktree before the run
                (``{"handoffs": [...], "commit": bool}``, drivers/seed_branches.py).
            driver_pin / account_pin: run on exactly this driver / agent
                account (an arena racer); an unavailable pinned driver fails
                the dispatch instead of falling back.
            hold_auto: never auto-open or auto-merge the result (arena).
            skill_bench: a skills-benchmark run (services/skills/bench.py): start
                from its base commit, grade, never land.

        Returns:
            DriverResult with the outcome.

        Raises:
            DispatchError: If WIP limits are exceeded or no driver available.
        """
        owns_session = session is None
        if owns_session:
            session = self._session_factory()

        run = _DispatchRun(
            tenant_id=tenant_id,
            task_id=task_id,
            instruction=instruction,
            task_type=task_type,
            persona_name=persona_name,
            session=session,
            cost_cap_usd=cost_cap_usd,
            interactive=interactive,
            spec_first=spec_first,
            acceptance_tests=acceptance_tests,
            timeout_seconds=timeout_seconds,
            handoff=handoff,
            seed=seed,
            driver_pin=driver_pin,
            account_pin=account_pin,
            hold_auto=hold_auto,
            skill_bench=skill_bench,
        )

        try:
            # Normalize the project id ONCE, before both consumers (WIP check
            # and packet build) — callers may pass a non-UUID pseudo-project.
            run.project_uuid = _coerce_project_uuid(project_id)

            # Step 1: Check WIP limits
            await self._check_wip_limits(
                tenant_id, run.project_uuid, session, exclude_task_id=task_id
            )

            # Step 2a': the owner's messages sent while it was queued ride in
            # the instruction (steering messages, no extra turn).
            run.instruction += await self._take_start_messages(run)

            # Step 2: Build context packet (+ persona scope, verifier chain)
            await self._prepare_packet(
                run,
                private=private,
                caller_verify_chain=verify_chain,
                isolate_workdir=isolate_workdir,
            )

            # Step 3: Select driver (an arena racer is pinned to one).
            if run.account_pin:
                run.packet.account_id = str(run.account_pin)
            run.driver = (
                await self._pinned_task_driver(run.driver_pin)
                if run.driver_pin
                else await self._select_driver(
                    task_type,
                    persona_name,
                    tenant_id,
                    session,
                    persona=run.persona,
                    project_id=run.project_uuid,
                )
            )
            # Step 3 (teams): a worker pinned to a rung runs that rung's model.
            await team_rungs.apply_team_rung(run)
            # Step 3a: the deterministic starting floor (persona pins win).
            await self._apply_start_floor(run)
            task_events.emit(
                tenant_id, task_id, "driver", f"driver {run.driver.name}",
                data={"driver": run.driver.name, "persona": persona_name,
                      "start_reason": run.start_reason}, source="dispatcher",
            )  # fmt: skip

            # Step 3b: Governor budget gate — refuse before spending, not after.
            denied = await self._budget_gate(run)
            if denied is not None:
                run.result = denied
                return denied

            # Emit dispatch event
            await self._emit(
                EventType.DRIVER_DISPATCHED,
                {
                    "task_id": task_id,
                    "driver": run.driver.name,
                    "task_type": task_type,
                    "tenant_id": tenant_id,
                },
            )

            # Step 4: Dispatch with workdir, then the two post-run guards.
            # No transaction stays open across the agent run (_end_transaction).
            await self._end_transaction(session)
            await self._run_driver(run)
            if run.triage_halted or run.mockup_halted:
                # Step 4t stopped it before the driver ran: parked with one
                # question, or unverified (triage could not run). Nothing to
                # verify or land; `finally` logs the outcome and drops the worktree.
                return await self._stop_after_triage(run, commit=owns_session)
            await self._settle_start_messages(run)
            # Step 4s: the owner's steering messages, one more turn each
            # boundary (bounded, gated), before any check sees the worktree.
            await self._steer(run)
            await self._check_worktree_link(run)
            await self._check_files_changed(run)
            # Step 4c': an integration task left no conflict marker behind.
            self._check_seed_conflicts(run)
            # Step 4d: still rate limited with no account left -> park (owner opt-in).
            self._decide_park(run)
            # Step 4e: an egress infra failure -> one delayed retry, same driver.
            await self._decide_infra_retry(run)

            # Steps 5-6: Run verifier chain and act on its verdict
            if run.verify_chain and run.result.success:
                await self._verify_result(run)

            # Step 6b: Land the verified work before cleanup can discard it.
            await self._land_verified_work(run)

            # Step 7: Record stats + emit result
            await self._finish_dispatch(run)

            if owns_session:
                await session.commit()

            return run.result

        except Exception as e:
            if owns_session:
                await session.rollback()
            logger.error("Dispatch failed for task %s: %s", task_id, e, exc_info=_crashed(e))
            await self._log_outcome(run, error=e)
            raise
        finally:
            # Every other terminal path (a budget denial) is logged here; a
            # finished dispatch already was, by _finish_dispatch.
            await self._log_outcome(run)
            # A change that did not land is kept for /diff before its worktree goes.
            await self._keep_unlanded_diff(run)
            # Kept for continue_task when that is on (driver_continue_enabled)
            # and the run left a session to resume; removed otherwise.
            if run.worktree is not None and not await self._retain_for_continuation(run):
                # Run the removal from the ORIGIN repo: packet.project_context
                # ["path"] now points at the worktree itself (see Step 4), and
                # git refuses to delete a worktree from inside it.
                await remove_worktree(run.packet, run.worktree, repo_path=run.worktree_origin)
            if owns_session:
                await session.close()

    async def resume_landing(
        self,
        *,
        tenant_id: str,
        task_id: str,
        instruction: str,
        task_type: str,
        project_id: Any,
        persona_name: str | None,
        session: Any,
        saved: dict[str, Any],
    ) -> DriverResult | None:
        """Finish a dispatch that had passed verification before a crash.

        No agent runs. Two cases, from the persisted resume point
        (``verifier_completed`` metadata, and ``landed`` if it got that far):

        - **already landed** on ``lg/task-*``: file the PR approval if the crash
          came before it (one approval per task: an existing one is kept);
        - **verified, not landed**: land the kept worktree, but only when it is
          still intact and its diff is byte-for-byte what was verified (the
          SHA-256 recorded then), then file the approval as usual.

        Returns None when neither is possible (worktree gone or changed, no
        resume data); the caller then re-runs the task from the start, or, for
        already-landed work, just closes it out.
        """
        branch = saved.get("landed_branch")
        origin = saved.get("worktree_origin")
        worktree = Path(saved["worktree"]) if saved.get("worktree") else None
        if not origin or not (branch or worktree):
            return None
        if branch and await self._has_pr_approval(tenant_id, task_id, session):
            return DriverResult(
                success=True,
                output=str(saved.get("output") or ""),
                metadata={"landed_branch": branch, "resumed": "already_landed"},
            )
        if not branch:
            if worktree is None or not worktree.is_dir() or not worktree_intact(worktree, origin):
                logger.info("Task %s: kept worktree gone or not intact; re-running", task_id)
                await _discard_worktree(worktree, origin)
                return None
            diff = await diff_against_head(worktree)
            same_diff = hashlib.sha256(diff.encode()).hexdigest() == saved.get("diff_sha256")
            # HEAD pinned too: a moved HEAD could carry extra commits under a
            # matching diff.
            same_head = not saved.get("head") or await _head_sha(worktree) == saved["head"]
            if not (same_diff and same_head):
                logger.warning(
                    "Task %s: worktree changed since it was verified; re-running", task_id
                )
                await _discard_worktree(worktree, origin)
                return None

        run = _DispatchRun(
            tenant_id=tenant_id,
            task_id=task_id,
            instruction=instruction,
            task_type=task_type,
            persona_name=persona_name,
            session=session,
            cost_cap_usd=DEFAULT_COST_CAP_USD,
            interactive=True,
            spec_first=False,
            acceptance_tests=None,
        )
        try:
            run.project_uuid = _coerce_project_uuid(project_id)
            # The project's CURRENT policy (auto_open_pr, auto_merge, protected
            # paths) decides the approval, not a copy from before the crash.
            await self._prepare_packet(
                run,
                private=False,
                caller_verify_chain=saved.get("verify_chain") or None,
                isolate_workdir=False,
            )
            run.driver = driver_registry.get(saved.get("driver") or "") or _NamedDriver(
                saved.get("driver") or "unknown"
            )
            run.verify_chain = list(saved.get("verify_chain") or run.verify_chain or [])
            run.files_changed = list(saved.get("files_changed") or []) or None
            run.result = DriverResult(
                success=True,
                output=str(saved.get("output") or ""),
                metadata={"resumed": "land_only"},
            )
            run.tracker = ExecutionCheckpointTracker(task_id=task_id, tenant_id=tenant_id)
            run.tracker.record_stage(
                "verifier_completed", metadata={"verdict": "passed", "resumed": True}
            )
            if branch:
                run.tracker.record_stage("landed", metadata={"branch": branch, "resumed": True})
                run.result.metadata["landed_branch"] = branch
                ctx = run.packet.project_context
                await self._create_pr_approval(
                    tenant_id=tenant_id,
                    task_id=task_id,
                    driver_name=run.driver.name,
                    instruction=instruction,
                    result=run.result,
                    branch=branch,
                    repo_path=origin,
                    checks=run.verify_chain,
                    project_id=run.project_uuid,
                    session=session,
                    verified=True,
                    unverifiable_checks=[],
                    auto_open_pr=bool(ctx.get("auto_open_pr")),
                    auto_merge=bool(ctx.get("auto_merge"))
                    and not ui_needs_person(run.verify_chain),
                    base_branch=ctx.get("base_branch") or None,
                    change_policy=policy_from_project(ctx),
                )
            else:
                run.worktree, run.worktree_origin, run.workdir = worktree, origin, worktree
                await self._land_verified_work(run)
                if "landed_branch" not in (run.result.metadata or {}):
                    return None
            await self._finish_dispatch(run)
            logger.info("Task %s resumed after restart without re-running the agent", task_id)
            return run.result
        finally:
            if worktree is not None and worktree.is_dir() and run.packet is not None:
                await remove_worktree(run.packet, worktree, repo_path=origin)

    async def _has_pr_approval(self, tenant_id: str, task_id: str, session: Any) -> bool:
        """Whether a driver_pr approval was already filed for this task."""
        from sqlalchemy import select

        from life_graph.models.db import Approval

        row = (
            await session.execute(
                select(Approval.id)
                .where(
                    Approval.tenant_id == tenant_id,
                    Approval.source_ref == str(task_id),
                    Approval.kind == "driver_pr",
                )
                .limit(1)
            )
        ).first()
        return row is not None

    async def _keep_unlanded_diff(self, run: _DispatchRun) -> None:
        """Keep the final diff of a task whose change did not land (it failed,
        or stopped for review) as the task's artifact, so GET .../diff still
        serves it after the worktree is removed (services/dev/kept_diff.py).
        Best-effort: never raises."""
        if run.worktree is None or run.landed_branch:
            return
        try:
            if not Path(run.worktree).is_dir():
                return
            diff = await self._worktree_diff(run.worktree)
            if diff.strip():
                await kept_diff.keep(
                    run.tenant_id,
                    run.task_id,
                    diff,
                    base_commit=run.base_commit or await _head_sha(run.worktree),
                )
        except Exception:  # noqa: BLE001 — a review aid
            logger.warning("Task %s: could not keep its final diff", run.task_id, exc_info=True)

    @staticmethod
    async def _worktree_diff(workdir: Any) -> str:
        """The worktree's diff (read through this module, so it can be patched)."""
        return await diff_against_head(workdir)

    # ── dispatch_task steps, in pipeline order ──────────────────────────

    @staticmethod
    async def _end_transaction(session: Any) -> None:
        """Commit the dispatch session's open transaction before a slow step.

        The session's first read (the WIP check) begins a transaction that
        used to stay open for the whole dispatch: the agent run, the verifier
        chain, the bounce, the second-opinion review and the git landing --
        10+ minutes holding a snapshot, its locks, and any row written so far
        (a verification run). Postgres never killed it only because the
        dispatcher's own statements kept resetting the idle timer.

        Committing here ends that transaction; the next statement on the same
        session begins a fresh one. What was written before this point is
        durable from here on, as the checkpoints (``_persist_checkpoint``,
        own session) already are. ORM objects survive it: the app's session
        factories use ``expire_on_commit=False``. A session that is not in a
        transaction (or a test's mock) is left alone.
        """
        await end_transaction(session)

    async def _persist_checkpoint(self, run: _DispatchRun) -> None:
        """Flush the run's stage trail into the task row's properties.

        The trail only ever helps a *restarted* process, which can read
        nothing out of this one's memory -- so every stage writes it to
        ``agent_tasks.properties['checkpoints']``, where
        :func:`~life_graph.services.dev.tasks.fail_interrupted` reads it to
        decide whether an abandoned run has to be re-dispatched in a clean
        worktree, only landed, or left alone because it already landed.

        Best-effort, in its own session: a dispatch with no task row behind
        it (the test endpoint's throwaway ids) or a failed write must never
        break the pipeline.
        """
        if run.tracker is None:
            return
        try:
            from sqlalchemy import select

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
                    return
                props = dict(task.properties or {})
                props["checkpoints"] = run.tracker.to_dict()
                last_stage = run.tracker.checkpoints[-1].stage if run.tracker.checkpoints else None
                if last_stage == "prepared":
                    # A new dispatch: an earlier run's review results and risk
                    # report do not describe this one (drivers/review_stages.py).
                    props.pop("review_stages", None)
                    props.pop("risk_report", None)
                task.properties = props
                await session.commit()
            last = run.tracker.checkpoints[-1] if run.tracker.checkpoints else None
            if last is not None:
                meta = {k: v for k, v in (last.metadata or {}).items() if k != "resume"}
                task_events.emit(
                    run.tenant_id, run.task_id, "stage", last.stage,
                    data={"ok": last.ok, "attempt": last.attempt, **meta}, source="dispatcher",
                )  # fmt: skip
        except Exception:
            logger.warning(
                "Could not persist dispatch checkpoints for task %s", run.task_id, exc_info=True
            )

    async def _prepare_packet(
        self,
        run: _DispatchRun,
        *,
        private: bool,
        caller_verify_chain: list[str] | None,
        isolate_workdir: bool,
    ) -> None:
        """Step 2: the context packet, scoped to the persona, and the checks."""
        packet = await self._context_builder.build_packet(
            tenant_id=run.tenant_id,
            task_type=run.task_type,
            instruction=run.instruction,
            project_id=run.project_uuid,
            session=run.session,
            private=private,
        )
        # Override the task_id from the caller
        packet.task_id = uuid.UUID(run.task_id) if isinstance(run.task_id, str) else run.task_id
        # Nobody asked for this run right now: the subscription budget (D4)
        # applies to its account (read only when agent accounts are on).
        packet.unattended = not run.interactive
        run.packet = packet

        if run.task_type == "plan":
            # Parallel plans on: the plan also declares each task's files.
            packet.instruction = (
                plan_only_prefix(
                    max(
                        settings.driver_team_max_parallel,
                        settings.driver_team_nonlocal_max_parallel,
                    )
                    > 1
                )
                + packet.instruction
            )
        elif run.spec_first:
            packet.instruction = _SPEC_FIRST_PREFIX + packet.instruction

        # Step 2b: Resolve the pinned persona ONCE (reused for driver
        # selection below) and scope the packet to it. Without this the
        # driver would run with the FULL tool registry — including the
        # host shell (`run_command`) — for an unattended dispatch.
        persona = await self._load_persona(run.tenant_id, run.persona_name, run.session)
        run.persona = persona
        if persona is not None:
            packet.persona_system_prompt = getattr(persona, "system_prompt", None)
            allowed = getattr(persona, "allowed_tools", None)
            packet.allowed_tools = list(allowed) if allowed is not None else None
            packet.persona_model = getattr(persona, "model", None) or None
        if run.task_type in READ_ONLY_TASK_TYPES:
            # Prompting alone didn't hold (see _PLAN_ONLY_PREFIX); take
            # the write tools away too. An unscoped or write-only persona
            # still gets file_read, since a plan needs to read the code.
            read = [t for t in (packet.allowed_tools or []) if t in _PLAN_READ_TOOLS]
            packet.allowed_tools = read or ["file_read"]

        # A persona declares the checks its own work must clear —
        # dependency-updater asks for tests_pass because its whole job is
        # "run the project's tests before landing". Nothing read that
        # column, so it landed on the generic default instead and its
        # tests never ran. An explicit caller argument still wins
        # (precedence: caller argument > persona.verifier_chain > default).
        verify_chain = _resolve_verify_chain(caller_verify_chain, persona)
        # A read-only run has no change for the project's checks to judge; one that
        # could not run there (token_contrast) failed a finished spec (a7fd7292).
        if run.task_type not in READ_ONLY_TASK_TYPES:
            verify_chain = _with_required_checks(
                verify_chain, packet.project_context, run.project_uuid
            )
        # A task fanned out from a plan carries the tests bound to the
        # acceptance criteria it cites -- check those specifically, on
        # top of whatever chain the persona/project asked for.
        if run.acceptance_tests and "acceptance_tests_pass" not in verify_chain:
            verify_chain = [*verify_chain, "acceptance_tests_pass"]
        run.verify_chain = verify_chain

        # Step 2b': the owner's rounds and review stages for this project.
        run.policy = await self._load_autonomy_policy(run)

        # Step 2c: opt-in workdir isolation — only when the caller asked
        # for it AND a real project path resolved. A no-op flag on a
        # personaless/projectless dispatch (today's exact behavior).
        if isolate_workdir and packet.project_context.get("path"):
            packet.project_context["isolation"] = True
        if run.skill_bench:
            # A benchmark run starts from the suite's commit and never lands
            # (services/skills/bench.py; _land_verified_work returns early too).
            packet.project_context["start_commit"] = str(run.skill_bench.get("base_commit") or "")
            packet.project_context["auto_open_pr"] = False
            packet.project_context["auto_merge"] = False

        # Step 2d: the durable checkpoint trail. Each later step records the
        # stage it completed, so a worker that dies mid-dispatch can be told
        # (by recover_interrupted_dispatch) whether to re-dispatch in a clean
        # worktree, land only, or skip work that already landed.
        run.tracker = ExecutionCheckpointTracker(task_id=run.task_id, tenant_id=run.tenant_id)
        run.tracker.record_stage(
            "prepared",
            metadata={
                "task_id": run.task_id,
                "driver": getattr(run, "driver_name", run.persona_name),
            },
        )
        await self._persist_checkpoint(run)

    async def _budget_gate(self, run: _DispatchRun) -> DriverResult | None:
        """Step 3b: the Governor's verdict; a DriverResult when it says no.

        Autonomous dispatches are throttled/denied when the monthly budget
        is exhausted; interactive (user-initiated) tasks are never blocked.
        The cap governs paid API spend only: a run whose every model is
        local (Ollama) cannot spend, so it is never denied. A Claude run
        while Claude's login is refused raises ClaudePausedError first.
        """
        driver = run.driver
        await self._claude_gate(run, driver)
        # A run on a subscription account is billed to the plan, not dollars
        # (risk D4): its unattended runs are gated on window share by the
        # account hook, so the Governor's dollar cap does not apply. The
        # decision is a task event either way. None = accounts off (as before).
        preview = await self._budget_preview(run)
        if preview is not None and (
            preview.get("state") == "over_budget"
            or (preview.get("state") == "selected" and preview.get("kind") == "subscription")
        ):
            if run.tracker:
                run.tracker.record_stage(
                    "budget_checked",
                    metadata={"cost_cap_usd": run.cost_cap_usd, "billing": "subscription"},
                )
                await self._persist_checkpoint(run)
            return None
        decision = await governor.authorize(
            run.tenant_id,
            BudgetCategory.DRIVER,
            estimated_usd=driver.cost_per_task(),
            interactive=run.interactive
            or runs_on_local_model(driver.name, run.packet.persona_model),
        )
        if decision.allowed:
            if run.tracker:
                run.tracker.record_stage(
                    "budget_checked", metadata={"cost_cap_usd": run.cost_cap_usd}
                )
                await self._persist_checkpoint(run)
            return None
        logger.warning(
            "Task %s denied by Governor: %s (spent $%.2f / $%.2f)",
            run.task_id,
            decision.reason,
            decision.spent_usd,
            decision.cap_usd,
        )
        await self._emit(
            EventType.DRIVER_DISPATCHED,
            {
                "task_id": run.task_id,
                "driver": driver.name,
                "task_type": run.task_type,
                "tenant_id": run.tenant_id,
                "budget_denied": True,
            },
        )
        return DriverResult(
            success=False,
            error=f"budget: {decision.reason}",
            metadata={"budget_throttled": True, "reason": decision.reason},
        )

    async def _run_driver(
        self,
        run: _DispatchRun,
        resume: tuple[str, str, Any] | None = None,
        *,
        prepared: bool = False,
    ) -> None:
        """Step 4: resolve the workdir, run the driver, book what it spent.

        *resume* (session, prompt, account) continues a kept session in the
        already-resolved ``run.workdir`` instead (continue_task). *prepared*:
        a fresh session in the worktree the caller made (the clash fix).
        """
        packet, driver, task_id = run.packet, run.driver, run.task_id
        if resume is None and not prepared:
            await self._resolve_run_workdir(run)
            if run.seed_error:
                # A dependency's change could not be applied: nothing is run.
                run.result = DriverResult(
                    success=False,
                    error=run.seed_error,
                    metadata={
                        "exit_status": "seed_failed",
                        "seed": [r.as_dict() for r in run.seed_results],
                    },
                )
                return
            # Step 4t: is the task real and ready? (drivers/triage_step.py)
            if await self._triage_gate(run):
                return
            # Step 4m: a larger UI change starts from a mockup the owner approves.
            if await self._mockup_gate(run):
                return
        # Rate-limit rotation and stall retries happen inside (run_health.py).
        result, attempt = await self._drive(
            run, driver, packet, run.workdir, attempt=1, book_first=True, resume=resume
        )
        run.result = result
        if run.tracker:
            run.tracker.record_stage(
                "driver_executed",
                metadata={
                    "success": getattr(run.result, "success", False) if run.result else False
                },
            )
            await self._persist_checkpoint(run)
        await self._emit_steps(run.tenant_id, task_id, driver.name, attempt, result)
        # Captured here, before later steps replace `run.result` with fresh
        # DriverResult instances (verification failure, dissent, ...)
        # that don't carry the original metadata forward — merged back
        # in at Step 7 regardless of how the task ultimately resolved.
        run.spec_text = _extract_spec(result.output) if run.spec_first else None

        # Book the actual spend into the Governor's ledger (a subscription
        # account's run books none: risk D4).
        await self._book_spend(run, result, governor_too=True)
        # Stage 1: a local run that failed outright climbs to Claude once.
        if resume is None and await self._retry_failed_local(run):
            result = run.result

        # Secondary per-task guard (the Governor is the primary budget gate).
        if result.cost_usd > run.cost_cap_usd:
            logger.warning(
                "Task %s exceeded per-task cost cap: $%.2f > $%.2f",
                task_id,
                result.cost_usd,
                run.cost_cap_usd,
            )

    async def _resolve_run_workdir(self, run: _DispatchRun) -> None:
        """Step 4 (first half): the scratch dir or isolated worktree for the run."""
        packet, task_id = run.packet, run.task_id
        scratch = Path(
            tempfile.mkdtemp(
                prefix=f"lg_dispatch_{task_id[:8]}_", dir=tenant_scratch_root(run.tenant_id)
            )
        )
        run.workdir, run.worktree = await resolve_workdir(packet, scratch)
        if run.worktree is not None:
            run.worktree_origin = packet.project_context.get("path")
            # Describe the packet's project location as the ALREADY-resolved
            # workdir, so a driver that also calls resolve_workdir internally
            # (e.g. ClaudeCodeDriver) is idempotent — it sees isolation=False
            # and a "path" that's already the resolved worktree, so it returns
            # that same directory directly instead of creating a SECOND, nested
            # worktree the verifier chain would never see.
            #
            # Guarded on worktree is not None on purpose: when isolation was
            # never requested (or failed), project_context stays untouched, so
            # a caller that had an empty {} context keeps one — LocalDriver's
            # prompt gates a whole section on `if packet.project_context:`.
            packet.project_context["path"] = str(run.workdir)
            packet.project_context["isolation"] = False
            # Step 4a: where the symbols the instruction names are defined
            # and who calls them, from this worktree's own code.
            code_context = await _code_context(run.workdir, run.instruction)
            if code_context:
                packet.instruction += (
                    "\n\n--- CODE CONTEXT (where the symbols named above are "
                    "defined and used in this project) ---\n"
                    f"{code_context}\n"
                    "Check these callers before changing a signature or return shape."
                )
            # Step 4a (tests tasks): the real code under test, the fixtures that
            # exist and a sibling test to copy (2026-11-29: most failed nightly
            # tests called functions the model never read).
            test_context = await _test_target_context(
                run.workdir, run.instruction, _test_context_budget(packet)
            )
            if test_context:
                packet.instruction += (
                    "\n\n--- TEST TARGET (the real code to test, from this worktree; "
                    "use these exact names, signatures and fixtures) ---\n"
                    f"{test_context}"
                )
            # Step 4a (UI tasks): the project's design system, tokens, the
            # components the target uses and a sibling page, in what is left of
            # the same budget (race-app 2026-12-01 study B).
            ui_context = await _ui_target_context(
                run.workdir,
                run.instruction,
                packet.project_context.get("design_system"),
                _test_context_budget(packet),
            )
            if ui_context:
                packet.instruction += (
                    "\n\n--- UI TARGET (this project's design system, from this worktree; "
                    "use its components and token names, match the sibling page) ---\n"
                    f"{ui_context}"
                )
            # Step 4a (UI tasks): the owner's house rules, for every driver, in the
            # version the registry names (services/design/house_rules.py).
            rules_block = _house_rules_block(packet.project_context, run.instruction)
            if rules_block:
                packet.instruction += f"\n\n{rules_block}"
            # Step 4a (every task, every driver): the project's STANDARDS.md, read before
            # the driver touches the worktree, so it is the base branch's version.
            run.standards = quality_standards.read(run.workdir)
            standards_block = quality_standards.instruction_block(run.standards)
            if standards_block:
                packet.instruction += f"\n\n{standards_block}"
            # Step 4a (UI tasks, claude_code in the task runtime): the in-run `ui-check`
            # (services/dev/ui_inrun.py), which the driver mounts on the same condition.
            if (
                ui_inrun.recipe_for(run.driver.name, run.instruction, packet.project_context)
                is not None
            ):
                packet.instruction += f"\n\n--- UI CHECK ---\n{ui_inrun.NOTE}"
        if run.seed:
            await self._seed_worktree(run)

    async def _check_worktree_link(self, run: _DispatchRun) -> None:
        """Step 4b: the driver must not have swapped the worktree's .git link.

        Verifier and landing git commands run on the host inside this
        directory; a planted .git dir would carry its own config (filters,
        fsmonitor) and make them execute agent-chosen programs.
        """
        result = run.result
        # Links leaving the worktree are tampering too: host-side readers
        # (verifiers, PR description, landing) would follow them to host files.
        intact = (
            run.worktree is None
            or not run.worktree_origin
            or worktree_intact(run.worktree, run.worktree_origin)
        )
        # git_aware: links committed at HEAD and unchanged are the project's,
        # not the agent's. Only asked of an intact worktree, so the git
        # commands it runs read the origin's config, never a planted one.
        # In a thread: a big worktree is a long walk plus two git calls, and on
        # the event loop that stalled lease heartbeats and the API.
        escaping = (
            await asyncio.to_thread(escaping_symlinks, run.worktree, git_aware=True)
            if result.success and run.worktree is not None and intact
            else []
        )
        if not (
            result.success
            and run.worktree is not None
            and run.worktree_origin
            and (not intact or escaping)
        ):
            if run.tracker:
                run.tracker.record_stage(
                    "worktree_verified", metadata={"workdir": str(run.workdir)}
                )
                await self._persist_checkpoint(run)
            return
        what = (
            f"symlinks leaving the worktree: {', '.join(escaping[:5])}"
            if escaping
            else "worktree .git no longer links to the origin repository"
        )
        logger.error("Task %s: worktree tampered with (%s)", run.task_id, what)
        if run.tracker:
            run.tracker.record_stage(
                "worktree_verified",
                ok=False,
                metadata={"workdir": str(run.workdir), "tampered": True, "why": what},
            )
            await self._persist_checkpoint(run)
        tamper = VerifierResult("worktree_intact", False, {"error": what})
        await self._create_approval_entry(
            run.tenant_id, run.task_id, run.driver.name, [tamper], run.session
        )
        run.result = DriverResult(
            success=False,
            output=result.output,
            error=f"Worktree tampered with by the driver ({what}) — not verified or landed",
            cost_usd=result.cost_usd,
            duration_ms=result.duration_ms,
            metadata={"needs_human": True, "worktree_tampered": True},
        )

    async def _observe_files_changed(self, run: _DispatchRun) -> None:
        """Read the paths this run changed from the worktree's own diff.

        The one source of that fact that is not the driver's own account of
        it, so it is what the independent-completion gate weighs. Left at
        ``None`` where there is nothing to read -- a non-code task type, or a
        dispatch with no worktree behind it -- because "not observed" and
        "observed nothing" are different facts and only the second one is
        evidence that the run did nothing.
        """
        if run.result.success and run.worktree is not None and run.task_type in _CODE_TASK_TYPES:
            # One `git add -A`/diff pass, read for both the Step 4c guard
            # below and the Step 6c gate.
            run.files_changed = _changed_paths(await diff_against_head(run.worktree))

    async def _check_files_changed(self, run: _DispatchRun) -> None:
        """Step 4c: a coding task that left no file changed did not do the task.

        Every diff-scoped verifier passes vacuously on an empty diff, so this
        used to finish as "completed": task ade60cc6 (2026-10-18) added one
        import, ruff's autofix removed it as unused, and nothing else was
        ever written.
        """
        await self._observe_files_changed(run)
        # Run health (owner opt-in, max_nudges): an edit run that only described
        # a plan or asked a question gets "carry it out now" before failing here.
        # A run that says there was nothing to change is not nudged.
        change_required = run.task_type in _CHANGE_REQUIRED_TASK_TYPES
        concluded = run.result is not None and states_no_change_needed(run.result.output)
        await self._nudge_until_changed(run, change_required and not concluded)
        result = run.result
        if run.tracker:
            run.tracker.record_stage("files_checked")
            await self._persist_checkpoint(run)
        if not (
            result.success
            and run.task_type in _CHANGE_REQUIRED_TASK_TYPES
            and run.worktree is not None
            and not run.files_changed
        ):
            return
        if states_no_change_needed(result.output):
            # Finished normally (success = the CLI exited cleanly: no crash,
            # timeout, auth/rate-limit failure or refusal) and said there was
            # nothing to change. Not a success -- nothing is verified, landed
            # or approved, so the verifier chain and Step 6b are skipped as for
            # a failure -- and not a failure: no error, its own outcome, the
            # agent's message kept as the summary (services/dev/tasks.py maps
            # it to status "completed", stage "no_changes").
            logger.info("Task %s: no changes needed (the run said so)", run.task_id)
            run.result = DriverResult(
                success=False,
                output=result.output,
                error=None,
                cost_usd=result.cost_usd,
                duration_ms=result.duration_ms,
                metadata={
                    **(result.metadata or {}),
                    "outcome": NO_CHANGES_OUTCOME,
                    "stop_reason": "no_change_needed",
                },
            )
            return
        logger.warning("Task %s: the run changed no files", run.task_id)
        run.result = DriverResult(
            success=False,
            output=result.output,
            error="The run changed no files, so there is nothing to verify or land",
            cost_usd=result.cost_usd,
            duration_ms=result.duration_ms,
            metadata={**(result.metadata or {}), "stop_reason": "no_change"},
        )

    async def _verify_result(self, run: _DispatchRun) -> None:
        """Steps 5-6: run the verifier chain, then act on what it found."""
        # The approved mockup preview was only the build's reference: never verified.
        self._drop_mockup_reference(run)
        task_context = {
            "output": run.result.output,
            "task_type": run.task_type,
            "instruction": run.instruction,
            "scope_instruction": run.instruction,
            **{k: run.packet.project_context.get(k) for k in SANDBOX_SETTINGS},
            "acceptance_tests": run.acceptance_tests or [],
            "autofix_only": run.packet.project_context.get("autofix_only"),
            # Where ui_geometry files the task's screenshots (services/dev/ui_artifacts.py).
            "tenant_id": run.tenant_id,
            "task_id": run.task_id,
            # The approved mockup's phone landmarks (drivers/mockup_step.py), compared by ui_geometry.
            "ui_mockup_landmarks": run.mockup_landmarks,
        }
        # A tests-only change must prove its tests (verify_chain.TESTS_PROOF_CHECKS).
        # A UI change in a project with a ui_recipe must render cleanly (ui_geometry).
        run.verify_chain = with_kind_checks(
            run.verify_chain, run.workdir, run.packet.project_context
        )
        # The checks run the project's build/tests: minutes, no transaction.
        await self._end_transaction(run.session)
        v_results = await verifier_chain.run_chain(run.verify_chain, run.workdir, task_context)

        # Step 5b: a mechanical auto-fix pass -- ruff --fix/--format,
        # no driver call -- before the one-bounce rule spends a real
        # (frontier) call re-dispatching a failure a formatter would
        # have resolved for free. Skipped when there's nothing to
        # gain: a clean result, or one that's only inconclusive
        # (ruff can't make a missing tool appear).
        if failed_checks(v_results):
            autofix = await mechanical_autofix(run.workdir, task_context)
            if autofix.get("fixed") and autofix.get("candidates"):
                logger.info(
                    "Task %s: mechanical auto-fix ran on %s, re-verifying",
                    run.task_id,
                    autofix["candidates"],
                )
                v_results = await verifier_chain.run_chain(
                    run.verify_chain, run.workdir, task_context
                )

        # Recorded once, after any auto-fix retry: the pre-fix
        # failure was transient and mechanical, not a decision worth
        # keeping a row for — attempt 2 stays reserved for the
        # post-BOUNCE (re-dispatched) re-check.
        await self._record_verification(run.tenant_id, run.task_id, 1, v_results, run.session)

        run.verifier_results = list(v_results)
        # A check that ran and failed outranks one that could not run: the
        # change is known bad, so it bounces (then needs review as failed)
        # instead of going to the owner as UNVERIFIED work to approve. Task
        # df3c3072 (2026-12-01): tests_pass failed, names_resolve could not
        # run, and the unavailable gate won.
        run.unverifiable = verifier_chain.inconclusive(v_results)
        if failed_checks(v_results):
            run.unverifiable = []
            await self._bounce_or_escalate(run, v_results)
        elif run.unverifiable:
            await self._escalate_unverifiable(run, v_results)
        elif not verifier_chain.all_passed(v_results):
            await self._bounce_or_escalate(run, v_results)
        elif run.task_type == "plan":
            await self._file_plan_spec(run)
        elif run.task_type == "product_spec":
            await self._file_product_spec(run)
        else:
            await self._second_opinion_review(run)

        # Step 6c: the driver's own claim of success is not evidence. Re-check
        # it against what someone other than the driver observed -- the file
        # list from the worktree's diff and the verifier chain's verdicts --
        # before Step 6b is allowed to land it as verified work. Runs last so
        # the specific failure the steps above diagnosed (dissent, bounce,
        # unverifiable) is the one the caller sees; this only ever catches a
        # run still claiming success.
        if run.result and run.result.success:
            files_changed = run.files_changed
            if files_changed is None:
                files_changed = getattr(run.result, "files_changed", None)
            verified, reason = verify_independent_completion(
                driver_claimed_success=run.result.success,
                task_type=run.task_type,
                # The verdicts that judged whatever is in run.result now: a
                # bounce replaced both the result and these.
                verifier_results=run.verifier_results,
                files_changed=files_changed,
                # Nothing to read a diff from, so an unknown file list must
                # not be reported as an empty one. The verifier half of the
                # gate still applies.
                require_file_changes_for_code=files_changed is not None,
            )
            if not verified:
                logger.warning("Task %s independent verification failed: %s", run.task_id, reason)
                # Mark unverified so it cannot land as success.
                run.result.success = False
                run.result.error = reason
                run.result.metadata = {
                    **(run.result.metadata or {}),
                    "needs_human": True,
                    "independent_verification_failed": reason,
                }

        if run.tracker:
            # The verdict, not just "the verifier ran", and only after Step 6c
            # had its say: recovery reads the last ok checkpoint, and work that
            # failed, was inconclusive or was vetoed by the independent check
            # must not read as verified after a restart.
            if run.unverifiable:
                verdict = "unverifiable"
            elif run.result is not None and run.result.success:
                verdict = "passed"
            else:
                verdict = "failed"
            metadata: dict[str, Any] = {"verdict": verdict}
            if verdict == "passed" and run.worktree is not None and run.worktree_origin:
                # Enough to land this exact work after a crash without a second
                # agent run (resume_landing): where it is, and a fingerprint
                # proving it is unchanged since it was verified.
                diff = await diff_against_head(run.workdir)
                metadata["resume"] = {
                    "head": await _head_sha(run.workdir),
                    "worktree": str(run.worktree),
                    "worktree_origin": str(run.worktree_origin),
                    "diff_sha256": hashlib.sha256(diff.encode()).hexdigest(),
                    "driver": getattr(run.driver, "name", None),
                    "verify_chain": list(run.verify_chain or []),
                    "output": (run.result.output or "")[:4000],
                    "files_changed": list(run.files_changed or []),
                }
            run.tracker.record_stage(
                "verifier_completed", ok=verdict == "passed", metadata=metadata
            )
            await self._persist_checkpoint(run)

    async def _escalate_unverifiable(
        self, run: _DispatchRun, v_results: list[VerifierResult]
    ) -> None:
        """Step 6, a check could not run: escalate without a bounce.

        An inconclusive check means the gate never ran — the tool it needs
        is not installed for this project. Re-dispatching the agent cannot
        install it, so bouncing would burn a second frontier call to reach
        the same state. Say plainly that the work was not verified rather
        than that it failed.
        """
        result = run.result
        names = ", ".join(r.verifier for r in run.unverifiable)
        logger.warning(
            "Task %s could not be verified (%s) — escalating without bounce",
            run.task_id,
            names,
        )
        if not run.skill_bench:  # a benchmark run files no review notice
            await self._create_approval_entry(
                tenant_id=run.tenant_id,
                task_id=run.task_id,
                driver_name=run.driver.name,
                v_results=v_results,
                session=run.session,
            )
        run.result = DriverResult(
            success=False,
            output=result.output,
            error=f"Could not verify — checks did not run: {names}",
            cost_usd=result.cost_usd,
            duration_ms=result.duration_ms,
            metadata={
                "needs_human": True,
                "unverifiable": [asdict(r) for r in run.unverifiable],
            },
        )

    async def _bounce_or_escalate(self, run: _DispatchRun, v_results: list[VerifierResult]) -> None:
        """Step 6, a check failed: the one-bounce rule, then needs_human.

        With the owner's ``verify_fix_rounds`` > 0, a bounce whose re-check
        still fails gets up to that many more rounds, each with the latest
        failing output, each gated on the kill switch, the budget and the
        per-task cost cap (:meth:`_round_allowed`) and recorded as the next
        verification attempt. A round whose driver run itself failed ends the
        rounds (they fix checks; they are not retries). 0 rounds = exactly
        the one bounce, as before.
        """
        await self._emit(
            EventType.VERIFICATION_FAILED,
            {
                "task_id": run.task_id,
                "driver": run.driver.name,
                "failures": [asdict(r) for r in v_results if not r.passed],
            },
        )

        if run.conflict is not None and run.conflict.clean:
            # No agent made this merge, so there is none to send it back to (AC-2.2).
            run.result = DriverResult(
                success=False,
                error="The checks failed on the newest code",
                metadata={"verification_failures": [asdict(r) for r in v_results if not r.passed]},
            )
            return

        extra = run.policy.verify_fix_rounds
        rounds_run = 0
        stop_reason: str | None = None
        failures = v_results
        while True:
            attempt = run.next_attempt
            run.next_attempt += 1
            # The escalation ladder: this bounce/round runs one rung up when
            # one is allowed, else on the same driver as before.
            await self._climb(run, attempt, failures)
            # Bounce: re-dispatch with failure context
            bounce_result = await self._bounce_task(
                tenant_id=run.tenant_id,
                task_id=run.task_id,
                driver=run.driver,
                packet=run.packet,
                workdir=run.workdir,
                failure_report=failures,
                session=run.session,
                verify_chain=run.verify_chain,
                acceptance_tests=run.acceptance_tests,
                run=run,
                attempt=attempt,
            )
            if bounce_result is not None or rounds_run >= extra:
                break
            if run.bounce_outcome != "verify_failed":
                stop_reason = "the fix round's driver run failed"
                break
            allowed, why = await self._round_allowed(run)
            if not allowed:
                stop_reason = why
                break
            rounds_run += 1
            failures = list(run.verifier_results)
            task_events.emit(
                run.tenant_id, run.task_id, "round",
                f"verify-fix round {rounds_run} of {extra}",
                data={"kind": "verify_fix", "round": rounds_run, "of": extra,
                      "attempt": run.next_attempt}, source="dispatcher",
            )  # fmt: skip
        if extra:
            run.autonomy["verify_fix"] = {
                "rounds": rounds_run,
                "allowed": extra,
                "stopped": stop_reason,
            }

        if bounce_result is not None:
            run.result = bounce_result
            if bounce_result.metadata.get("worktree_tampered"):
                # Already vetoed and queued for a human by the tamper check.
                return
            # The bounce re-ran the driver in this same worktree, so Step 4c's
            # file list describes the attempt before it (_bounce_task already
            # replaced run.verifier_results with its own re-verification).
            await self._observe_files_changed(run)
            return
        # The last failure → needs_human. With no extra rounds this is the
        # first attempt's report, exactly as before.
        report = v_results if rounds_run == 0 else (run.verifier_results or v_results)
        result = run.result
        metadata: dict[str, Any] = {
            "needs_human": True,
            "verification_failures": [asdict(r) for r in report if not r.passed],
        }
        error = "Verification failed after bounce — needs human review"
        if rounds_run:
            metadata["verify_fix_rounds"] = rounds_run
            error = (
                f"Verification failed after the bounce and {rounds_run} verify-fix "
                f"round(s) — needs human review"
            )
        run.result = DriverResult(
            success=False,
            output=result.output,
            error=error,
            cost_usd=result.cost_usd,
            duration_ms=result.duration_ms,
            metadata=metadata,
        )
        if not run.skill_bench:  # a benchmark run files no review notice
            await self._create_approval_entry(
                run.tenant_id, run.task_id, run.driver.name, report, run.session,
                attempts=1 + rounds_run,
            )  # fmt: skip

    async def _file_plan_spec(self, run: _DispatchRun) -> None:
        """Step 6, a plan passed: file its spec for human review.

        A plan dispatch passed no_diff_in_plan (genuinely no file changes),
        so the normal second-opinion-review-then-land path has nothing to
        review or land here.
        """
        await self._emit(
            EventType.VERIFICATION_PASSED,
            {"task_id": run.task_id, "driver": run.driver.name},
        )
        result = run.result
        plan_spec = _extract_spec(result.output)
        if plan_spec:
            await self._create_plan_approval(
                tenant_id=run.tenant_id,
                task_id=run.task_id,
                driver_name=run.driver.name,
                instruction=run.instruction,
                spec_text=plan_spec,
                project_id=run.project_uuid,
                persona_name=run.persona_name,
                session=run.session,
                auto_approve=bool(run.packet.project_context.get("auto_approve_plans")),
            )
            result.metadata = {**(result.metadata or {}), "spec": plan_spec}
        else:
            run.result = DriverResult(
                success=False,
                output=result.output,
                error="Plan dispatch produced no '## Spec' section to review",
                cost_usd=result.cost_usd,
                duration_ms=result.duration_ms,
                metadata={"needs_human": True},
            )

    async def _second_opinion_review(self, run: _DispatchRun) -> None:
        """Step 6, checks passed: a dissenting review before landing.

        Reads the real diff, not the driver's narrative output -- staging
        here is harmless, preserve_verified_work re-stages (a no-op) and
        commits regardless of the verdict.
        """
        driver = run.driver
        await self._emit(
            EventType.VERIFICATION_PASSED,
            {"task_id": run.task_id, "driver": driver.name},
        )
        await self._end_transaction(run.session)  # an LLM review follows
        if run.skill_bench:
            run.second_opinion = _review_entry(
                "second_opinion", ReviewVerdict.skipped("skills benchmark run: never lands")
            )
            return
        if run.handoff == "branch":
            # A team worker: its branch only feeds the plan's integration task,
            # which gets the full review (second opinion / stages / panel) on the
            # combined diff. Reviewing each worker would double the cost, and a
            # worker's "not reviewed" would cancel the whole team for nothing.
            run.second_opinion = _review_entry(
                "second_opinion", ReviewVerdict.skipped("team worker: reviewed at integration")
            )
            if run.result is not None:
                run.result.metadata = {
                    **(run.result.metadata or {}),
                    "second_opinion_status": "skipped",
                    "second_opinion_reason": "team worker: reviewed at integration",
                }
            return
        if run.policy.review_stages:
            # The owner's ordered stages replace the single default review.
            await self._run_review_stages(run)
            return
        diff_text = await diff_against_head(run.workdir)
        verdict = await self._reviewer.review(run.task_type, run.instruction, diff_text)
        run.second_opinion = _review_entry("second_opinion", verdict)
        status = run.second_opinion["verdict"]
        # Carried to the PR/merge approval payload ("autonomy"), where the owner's
        # "a reviewer looked without objecting" condition reads it
        # (services/dev/autonomy_policy._reviewed).
        run.autonomy["second_opinion"] = dict(run.second_opinion)
        if status in ("approved", "skipped"):
            # services/dev/second_opinion.ReviewVerdict.may_auto_land: only an
            # approval, or a review that is off / had nothing to read, lands.
            if run.result is not None:
                # Recorded so the task API can show it (approved/skipped too).
                run.result.metadata = {
                    **(run.result.metadata or {}),
                    "second_opinion_status": status,
                }
            return
        result = run.result
        if status == "needs_person":
            # The reviewer asked for a person's attention without naming a
            # defect (PR-Agent's needs_review): not a dissent, not a bounce.
            reason = verdict.concern or "the reviewer asked for a person"
            await self._create_dissent_approval_entry(
                run.tenant_id,
                run.task_id,
                driver.name,
                f"Second opinion asks a person to review: {reason}",
                run.session,
            )
            run.result = DriverResult(
                success=False,
                output=result.output,
                error=f"Second opinion asks a person to review: {reason}",
                cost_usd=result.cost_usd,
                duration_ms=result.duration_ms,
                metadata={
                    "needs_human": True,
                    "second_opinion_status": "needs_person",
                    "second_opinion_reason": verdict.concern,
                },
            )
            await self._file_objection_approval(run, "second opinion", "needs_person", reason)
            return
        if status == "not_reviewed":
            # Fail-closed (decision step 1): a review that was due and produced
            # no verdict is not an approval. A person decides; it is not a
            # dissent, so no SECOND_OPINION_DISSENT event.
            reason = verdict.concern or "no verdict"
            await self._create_dissent_approval_entry(
                run.tenant_id,
                run.task_id,
                driver.name,
                f"Second opinion did not run: {reason}",
                run.session,
            )
            run.result = DriverResult(
                success=False,
                output=result.output,
                error=f"Second opinion did not run: {reason}",
                cost_usd=result.cost_usd,
                duration_ms=result.duration_ms,
                metadata={
                    "needs_human": True,
                    "second_opinion_status": "not_reviewed",
                    "second_opinion_reason": verdict.concern,
                },
            )
            return
        await self._emit(
            EventType.SECOND_OPINION_DISSENT,
            {
                "task_id": run.task_id,
                "driver": driver.name,
                "concern": verdict.concern,
            },
        )
        await self._create_dissent_approval_entry(
            run.tenant_id,
            run.task_id,
            driver.name,
            verdict.concern,
            run.session,
        )
        run.result = DriverResult(
            success=False,
            output=result.output,
            error=(f"Second-opinion dissent: {verdict.concern or 'unspecified concern'}"),
            cost_usd=result.cost_usd,
            duration_ms=result.duration_ms,
            metadata={
                "needs_human": True,
                "second_opinion_status": "objected",
                "second_opinion_concern": verdict.concern,
            },
        )
        await self._file_objection_approval(run, "second opinion", "objected", verdict.concern)

    async def _land_verified_work(self, run: _DispatchRun) -> None:
        """Step 6b: commit the verified work to a branch before cleanup.

        The worktree is created with --detach and removed unconditionally
        in dispatch_task's finally, so a verified change was deleted along
        with it: the pipeline fixed the bug, proved it with the verifier
        chain, then reported success having landed nothing. Committing
        onto a branch keeps it reachable after removal, without merging,
        pushing, or touching the default branch -- a reviewable branch is
        what the approval step needs to act on.

        An inconclusive verifier result is not a pass, but it is also not
        evidence of anything wrong -- the change was simply never checked
        (e.g. the project doesn't have the tool yet). Discarding it here
        means the only way to know the diff was ever correct is this run's
        logs; land it like verified work so a human can still review and
        merge it by hand, but never auto-open or auto-merge it -- that
        trust bar is reserved for work that was actually checked.
        """
        # The approved mockup preview was only the build's reference: never landed
        # (a bounce re-ran the driver after Step 5, which may have written it again).
        self._drop_mockup_reference(run)
        if run.skill_bench:
            # Graded from the verification runs and the kept diff; nothing lands.
            task_events.emit(
                run.tenant_id, run.task_id, "bench", "skills benchmark run: not landed",
                data={"arm": run.skill_bench.get("arm")}, source="dispatcher",
            )  # fmt: skip
            return
        if not (
            (run.result.success or run.unverifiable)
            and run.worktree is not None
            and run.worktree_origin
            and settings.driver_land_verified_work
            # Re-checked: a bounce re-ran the driver after Step 4b.
            and worktree_intact(run.worktree, run.worktree_origin)
        ):
            return
        await self._end_transaction(run.session)  # git commit + branch follow
        # The commit the branch starts from (a continuation keeps the first one).
        if not run.base_commit:
            run.base_commit = await _head_sha(run.worktree)
        # Read before the commit below: afterwards the worktree has no diff.
        await self._record_risk_report(run)
        landed_branch = await preserve_verified_work(
            worktree=run.worktree,
            repo_path=run.worktree_origin,
            task_id=run.task_id,
            # The instruction states the intent; the driver's output
            # is a narrative ("Changed x: ...") that read badly as a
            # commit subject and, via squash-merge, in history.
            summary=run.instruction,
        )
        if not landed_branch:
            return
        if run.tracker:
            run.tracker.record_stage("landed", metadata={"branch": landed_branch})
            await self._persist_checkpoint(run)
        run.landed_branch = landed_branch
        run.result.metadata = {**(run.result.metadata or {}), "landed_branch": landed_branch}
        if run.handoff == "branch":
            # A team worker: the branch is the hand-off; the plan's integration
            # task files the one approval (Phase 4b).
            await self._record_handoff(run, landed_branch)
            return
        await self._file_landed_approval(
            run,
            landed_branch,
            {"round": run.continuation_round, "base_commit": run.base_commit}
            if run.continuation_round
            else None,
        )

    @staticmethod
    async def _was_held(run: _DispatchRun) -> bool:
        """Whether a continued task is one a person was to decide about."""
        from sqlalchemy import select

        task = await run.session.get(AgentTask, uuid.UUID(run.task_id))
        if task is None or task.tenant_id != run.tenant_id:
            return True
        if (task.properties or {}).get("arena_id"):
            return True
        payload = await run.session.scalar(
            select(Approval.payload)
            .where(
                Approval.tenant_id == run.tenant_id,
                Approval.source_ref == run.task_id,
                Approval.kind == "driver_pr",
            )
            .order_by(Approval.created_at.desc())
            .limit(1)
        )
        return payload is not None and not (payload or {}).get("auto_merge")

    @staticmethod
    async def _screen_to_look_at(run: _DispatchRun, branch: str, free: bool) -> bool:
        """A UI change waits for a person; in a hands-free project not when it only
        adds modules no screen uses yet (services/dev/unseen_web.py)."""
        if not ui_needs_person(run.verify_chain, run.verifier_results):
            return False
        base = run.packet.project_context.get("base_branch")
        return not (
            free
            and await unseen_web.only_adds_unused(run.worktree_origin, base, branch)
        )

    async def _file_landed_approval(
        self, run: _DispatchRun, landed_branch: str, continuation: dict | None
    ) -> None:
        """File the ``driver_pr`` approval for a branch this run landed."""
        ctx = run.packet.project_context
        # Not after a restart: whether this one was to be held (an arena racer, a
        # team worker, a review stage) is not in what was saved.
        resumed = (run.result.metadata or {}).get("resumed")
        free = hands_free.on(run.project_uuid) and not resumed
        if free and run.continuation_round and run.conflict is None:
            free = not await self._was_held(run)
        await self._create_pr_approval(
            tenant_id=run.tenant_id,
            task_id=run.task_id,
            driver_name=run.driver.name,
            instruction=run.instruction,
            result=run.result,
            branch=landed_branch,
            repo_path=run.worktree_origin,
            checks=run.verify_chain,
            project_id=run.project_uuid,
            session=run.session,
            verified=not run.unverifiable,
            unverifiable_checks=[r.verifier for r in run.unverifiable],
            auto_open_pr=(bool(ctx.get("auto_open_pr")) or free) and not run.hold_auto,
            auto_merge=(bool(ctx.get("auto_merge")) or free)
            and not run.hold_auto
            and not await self._screen_to_look_at(run, landed_branch, free),
            base_branch=ctx.get("base_branch") or None,
            change_policy=policy_from_project(ctx),
            autonomy=self._autonomy_payload(run),
            continuation=continuation,
        )

    # ── Phase 4b: seeds, hand-off, pinned driver ─────────────────

    async def _seed_worktree(self, run: _DispatchRun) -> None:
        """Apply the hand-offs this task starts from to its fresh worktree.

        A worker (``seed.commit``) starts from its dependencies' changes,
        committed, so its own branch adds only its delta; any of them that
        does not apply cleanly fails the worker (``seed_error``). The
        integration task keeps them uncommitted and conflicts as markers for
        the agent; the report is appended to the instruction either way.
        """
        seed = run.seed or {}
        handoffs = [h for h in seed.get("handoffs") or [] if isinstance(h, dict)]
        if not handoffs:
            return
        if run.worktree is None:
            run.seed_error = "No isolated worktree to apply the plan's earlier changes to"
            return
        results = await apply_handoffs(Path(run.worktree), handoffs)
        run.seed_results = results
        run.seed_conflicts = sorted(
            {f for r in results if r.status == "conflicts" for f in r.files}
        )
        report = seed_report(results)
        task_events.emit(
            run.tenant_id, run.task_id, "seed", f"applied {len(results)} hand-off(s)",
            data={"results": [r.as_dict() for r in results], "commit": bool(seed.get("commit"))},
            source="dispatcher",
        )  # fmt: skip
        if seed.get("commit"):
            bad = [r for r in results if r.status not in ("applied", "empty")]
            if bad:
                run.seed_error = (
                    "Could not start from the changes this task depends on:\n" + report
                )[:2000]
                return
            await commit_seed(
                Path(run.worktree), f"Seed: changes of {', '.join(r.branch for r in results)}"
            )
            run.packet.instruction += (
                "\n\n--- STARTING POINT ---\nThis worktree already contains (committed) the "
                f"changes of the plan tasks this one depends on:\n{report}"
            )
            return
        failed = [r for r in results if r.status == "failed"]
        run.packet.instruction += (
            "\n\n--- THE TEAM'S CHANGES, APPLIED TO THIS WORKTREE ---\n"
            f"{report}\n"
            "These changes are uncommitted in this worktree. Resolve every conflict marker, "
            "make the pieces work together, and make the plan's checks pass."
            + (
                " Changes that could not be applied must be re-done by hand from the plan."
                if failed
                else ""
            )
        )

    def _check_seed_conflicts(self, run: _DispatchRun) -> None:
        """Step 4c': an integration run must not land a file with conflict markers."""
        if not (run.seed_conflicts and run.result is not None and run.result.success):
            return
        if run.worktree is None:
            return
        left = unresolved_markers(Path(run.worktree), run.seed_conflicts)
        if not left:
            return
        result = run.result
        run.result = DriverResult(
            success=False,
            output=result.output,
            error=f"Conflict markers left unresolved in {', '.join(left[:10])}; not landed",
            cost_usd=result.cost_usd,
            duration_ms=result.duration_ms,
            metadata={**(result.metadata or {}), "stop_reason": "unresolved_conflicts"},
        )

    async def _record_handoff(self, run: _DispatchRun, branch: str) -> None:
        """A team worker's hand-off: where its own change starts and ends."""
        head = await _head_sha(run.worktree)
        handoff = {
            "task_id": run.task_id,
            "branch": branch,
            "base_commit": run.base_commit,
            "head_commit": head,
        }
        run.result.metadata = {**(run.result.metadata or {}), "handoff": handoff}
        task_events.emit(
            run.tenant_id, run.task_id, "handoff", f"handed off on {branch}",
            data=handoff, source="dispatcher",
        )  # fmt: skip

    async def _pinned_task_driver(self, name: str):
        """The driver an arena racer is pinned to; never another one."""
        driver = driver_registry.get(name)
        if driver is None or not await driver.available():
            raise DispatchError(f"Pinned driver {name!r} is not available")
        return driver

    async def _finish_dispatch(self, run: _DispatchRun) -> None:
        """Step 7: record stats and emit the result event."""
        if run.tracker:
            # ok mirrors the outcome: a crash between here and the row's final
            # status write must not turn a failed dispatch into "completed".
            succeeded = bool(run.result is not None and run.result.success)
            run.tracker.record_stage("finished", ok=succeeded, metadata={"success": succeeded})
            await self._persist_checkpoint(run)
        result = run.result
        if run.spec_text:
            result.metadata = {**(result.metadata or {}), "spec": run.spec_text}
        if not is_no_changes(result) and not (run.conflict is not None and run.conflict.clean):
            # driver_stats counts landed vs failed; "nothing needed changing"
            # is neither, so it must not lower the driver's trust score.
            await self._record_stats(
                run.tenant_id, run.driver.name, run.task_type, result, run.session
            )

        await self._emit(
            EventType.DRIVER_RESULT,
            {
                "task_id": run.task_id,
                "driver": run.driver.name,
                "success": result.success,
                "cost_usd": result.cost_usd,
                "duration_ms": result.duration_ms,
                "landed_branch": (result.metadata or {}).get("landed_branch"),
                "outcome": (result.metadata or {}).get("outcome"),
            },
        )
        await self._log_outcome(run)

    async def _select_driver(
        self,
        task_type: str,
        persona_name: str | None,
        tenant_id: str,
        session: AsyncSession,
        persona=None,
        project_id: uuid.UUID | None = None,
    ):
        """Select the best driver for a task.

        Selection logic:
        1. Persona pin (if persona specifies a driver; ``"auto"`` means none)
        2. Cheapest capable trusted driver (success rate >= 0.6), skipping any
           driver whose work on *this project* has an established poor record
           (merged/rejected/closed outcomes — see ``services/dev_outcomes``)
        3. Fallback to 'local'

        Args:
            persona: Optional pre-resolved ``AgentPersona`` row (see
                ``_load_persona``) — passed by ``dispatch_task`` so the persona
                is looked up once per dispatch rather than twice.

        Returns:
            An AgentDriver instance.

        Raises:
            DispatchError: If no driver is available.
        """
        # 1. Check persona pin
        if persona_name:
            try:
                if persona is None:
                    persona = await self._load_persona(tenant_id, persona_name, session)
                if persona is not None:
                    # agent_personas.driver is a real column (migration 021).
                    # This read only looked in `properties`, which the seeder
                    # leaves as {}, so the pin was always None and both
                    # driver-pinned personas -- uzhavu-ops and
                    # dependency-updater, the two that exist specifically to
                    # run on claude_code -- silently fell through to
                    # cheapest-capable selection instead. The properties
                    # lookup stays as a fallback for personas configured that
                    # way by hand.
                    pinned_driver = getattr(persona, "driver", None) or (
                        (persona.properties or {}).get("driver")
                    )
                    if escalation.local_coding_refused(pinned_driver, task_type):
                        # driver_local_coding_enabled is off: the pin is
                        # ignored for a code task, which selection sends on.
                        logger.info(
                            "Persona %s pins the local driver; local coding is off, "
                            "so %s task selects a driver instead",
                            persona_name,
                            task_type,
                        )
                    elif pinned_driver and pinned_driver != AUTO_DRIVER:
                        driver = driver_registry.get(pinned_driver)
                        if driver and await driver.available():
                            logger.info("Persona %s pins driver %s", persona_name, pinned_driver)
                            return driver
                        if driver and getattr(driver, "pin_required", False):
                            # The cloud driver: falling through would run its
                            # persona's model on another driver, outside the
                            # free-only, no-personal-data rules.
                            raise DispatchError(
                                f"Persona {persona_name} pins driver {pinned_driver}, "
                                "which is not available"
                            )
            except DispatchError:
                raise
            except Exception:
                logger.warning("Failed to check persona driver pin", exc_info=True)

        # 2. Cheapest capable trusted driver
        capable = [
            d
            for d in driver_registry.available_for_task(task_type)
            if not escalation.local_coding_refused(d.name, task_type)
        ]
        available = []
        for d in capable:
            try:
                if await d.available():
                    available.append(d)
            except Exception:
                continue

        if available:
            # Cheapest first; at equal cost local < subscription < api.
            available.sort(key=selection_key)

            # What the user did with a driver's work on this project outranks
            # whether that work passed the checks: a free driver whose PRs keep
            # getting rejected here is not the cheap option.
            if project_id is not None:
                from life_graph.services.dev.outcomes import track_record

                kept = []
                for d in available:
                    record = await track_record(session, tenant_id, d.name, project_id)
                    if record["established"] and record["merge_rate"] < POOR_MERGE_RATE:
                        logger.info(
                            "Skipping driver %s for project %s: %d/%d merged",
                            d.name,
                            project_id,
                            record["merged"],
                            record["total"],
                        )
                        continue
                    kept.append(d)
                available = kept

            # Check trust scores from stats
            for d in available:
                stats = await self._get_driver_stats(tenant_id, d.name, session)
                success_rate = stats.get("success_rate", 1.0)
                if success_rate >= MIN_TRUST_THRESHOLD:
                    return d

        # 3. Fallback to 'local' (or, with local coding off, the ladder)
        last = await self._last_resort(task_type)
        if last is not None:
            return last
        raise DispatchError(f"No driver available for task type '{task_type}'")

    @staticmethod
    async def _last_resort(task_type: str) -> Any:
        """The driver when nothing capable is trusted: 'local', as always.

        With local coding off (``driver_local_coding_enabled``) a code task
        takes the first available non-local rung of the ladder (claude_code).
        """
        if not escalation.local_coding_refused("local", task_type):
            local = driver_registry.get("local")
            return local if local and await local.available() else None
        for rung in escalation.configured_ladder(driver_registry):
            other = driver_registry.get(rung.driver)
            if other is None or rung.driver == "local":
                continue
            try:
                if await other.available():
                    return other
            except Exception:
                logger.debug("Driver %s availability check failed", rung.driver, exc_info=True)
        return None

    async def _bounce_task(
        self,
        tenant_id: str,
        task_id: str,
        driver,
        packet: ContextPacket,
        workdir: Path,
        failure_report: list[VerifierResult],
        session: AsyncSession,
        verify_chain: list[str],
        acceptance_tests: list[str] | None = None,
        run: _DispatchRun | None = None,
        attempt: int = 2,
    ) -> DriverResult | None:
        """Re-dispatch once with failure context appended to instruction.

        *attempt* is the verification attempt this re-dispatch records: 2 for
        the bounce, 3+ for an owner-enabled fix round (which also books its
        spend with the Governor; the bounce's booking is unchanged).

        Returns:
            DriverResult if bounce succeeded verification, None if it also failed;
            the tamper veto's failed DriverResult (``worktree_tampered``) if the
            second attempt tampered with the worktree.
        """
        failures = [failure_text(r) for r in failure_report if not r.passed]
        # The failures first, and the work so far stated as done: with the task
        # first, OpenCode re-read it, found its change already in place and
        # stopped without touching the lint error it was sent back for (task
        # 5c760cb6, 2026-10-17).
        bounce_instruction = (
            "Your previous attempt at this task is already in the working tree. It"
            " failed these checks:\n\n" + "\n".join(failures) + "\n\n"
            "Fix exactly these problems in the files as they are now; do not start"
            " over. When the fix is in, stop.\n\n"
            f"{BOUNCE_TASK_MARKER}\n{packet.instruction}"
        )

        # Update packet with bounce instruction
        bounced_packet = ContextPacket(
            task_id=packet.task_id,
            tenant_id=packet.tenant_id,
            task_type=packet.task_type,
            instruction=bounce_instruction,
            project_context=packet.project_context,
            procedures=packet.procedures,
            preferences=packet.preferences,
            memories=packet.memories,
            calibration_profile=packet.calibration_profile,
            max_tokens=packet.max_tokens,
            private=packet.private,
            # Carry the persona scoping across the bounce — dropping
            # allowed_tools here would silently hand the retry the full tool
            # registry (including the host shell).
            persona_system_prompt=packet.persona_system_prompt,
            allowed_tools=packet.allowed_tools,
            persona_model=packet.persona_model,
            unattended=packet.unattended,
        )

        await self._emit(
            EventType.TASK_BOUNCED,
            {
                "task_id": task_id,
                "driver": driver.name,
                "failures": [r.verifier for r in failure_report if not r.passed],
            },
        )

        # Re-dispatch. The attempt-1 verification row is committed first: no
        # transaction stays open across the second agent run.
        await self._end_transaction(session)
        bounce_result, steps_attempt = await self._drive(
            run, driver, bounced_packet, workdir, attempt=attempt, book_first=attempt > 2
        )
        await self._emit_steps(tenant_id, task_id, driver.name, steps_attempt, bounce_result)
        if run is not None:
            await self._book_spend(run, bounce_result, governor_too=attempt > 2)
            run.bounce_outcome = "driver_failed"
        elif attempt > 2:
            await governor.record(tenant_id, BudgetCategory.DRIVER, bounce_result.cost_usd)

        if not bounce_result.success:
            return None
        if run is not None:
            self._carry_account(run, bounce_result)

        if run is not None:
            # The second attempt gets the first one's tamper check (Step 4b)
            # before any host-side git, verifier or autofix reads the worktree:
            # a retry that planted a .git dir or an escaping link would
            # otherwise reach them unchecked (Stage 0 finding 1, 2026-11-25).
            run.result = bounce_result
            await self._check_worktree_link(run)
            if run.result.metadata.get("worktree_tampered"):
                run.bounce_outcome = "tampered"
                return run.result

        # Re-verify -- against the same acceptance tests as the first attempt,
        # or a bounce would quietly drop the check it was bounced for.
        task_context = {
            "output": bounce_result.output,
            "task_type": packet.task_type,
            "instruction": bounce_instruction,
            # The original task, not the bounce text: its failure output names
            # unrelated paths that would widen diff_within_scope.
            "scope_instruction": packet.instruction,
            **{k: packet.project_context.get(k) for k in SANDBOX_SETTINGS},
            "acceptance_tests": acceptance_tests or [],
            "autofix_only": packet.project_context.get("autofix_only"),
            "tenant_id": tenant_id,
            "task_id": task_id,
        }
        v_results = await verifier_chain.run_chain(verify_chain, workdir, task_context)
        # The same free ruff pass as before the bounce: the retry's own lint
        # (an unsorted import, task 144b5ed2) is no reason to fail it.
        if failed_checks(v_results):
            autofix = await mechanical_autofix(workdir, task_context)
            if autofix.get("fixed") and autofix.get("candidates"):
                v_results = await verifier_chain.run_chain(verify_chain, workdir, task_context)
        await self._record_verification(tenant_id, task_id, attempt, v_results, session)

        if run is not None:
            # These supersede the pre-bounce verdicts: they are the checks that
            # actually judged bounce_result.
            run.verifier_results = list(v_results)

        if verifier_chain.all_passed(v_results):
            if run is not None:
                run.bounce_outcome = "passed"
            await self._emit(
                EventType.VERIFICATION_PASSED,
                {"task_id": task_id, "driver": driver.name, "bounce": True},
            )
            return bounce_result

        if run is not None:
            run.bounce_outcome = "verify_failed"
        return None

    async def _record_verification(
        self,
        tenant_id: str,
        task_id: str,
        attempt: int,
        v_results: list[VerifierResult],
        session: AsyncSession,
    ) -> None:
        """Persist one verifier-chain run (attempt 2 is the post-bounce re-check;
        3+ are owner-enabled fix rounds, docs/specs/agent-drivers.md).

        ``verification_runs.task_id`` references ``agent_tasks``, so a run is
        recorded only for dispatches that have a task row (dashboard dev tasks);
        the test endpoint's throwaway ids have none. Best-effort, in a
        savepoint: failing to record must never fail the dispatch.
        """
        for r in v_results:
            verdict = (
                "passed" if r.passed is True else "inconclusive" if r.passed is None else "failed"
            )
            task_events.emit(
                tenant_id, task_id, "verify", f"{r.verifier}: {verdict}",
                data={"verifier": r.verifier, "verdict": verdict, "attempt": attempt},
                source="verifier",
            )  # fmt: skip
        try:
            pk = uuid.UUID(str(task_id))
            task_row = await session.get(AgentTask, pk)
            if task_row is None:
                return
            # How the result follows an approved mockup (ui_geometry's hint), kept on the
            # task for the PR approval's detail (drivers/mockup_step.py).
            match = next(
                (r.evidence.get("mockup_match") for r in v_results
                 if r.verifier == "ui_geometry" and isinstance(r.evidence, dict)
                 and r.evidence.get("mockup_match")),
                None,
            )  # fmt: skip
            if match and (task_row.properties or {}).get("ui_mockup"):
                props = dict(task_row.properties or {})
                task_row.properties = {**props, "ui_mockup": {**props["ui_mockup"], "match": match}}
            async with session.begin_nested():
                session.add(
                    VerificationRun(
                        tenant_id=tenant_id,
                        task_id=pk,
                        attempt=attempt,
                        passed=verifier_chain.all_passed(v_results),
                        results=[asdict(r) for r in v_results],
                    )
                )
        except Exception:
            logger.warning("Could not record verification run for %s", task_id, exc_info=True)

    async def _emit_steps(
        self, tenant_id: str, task_id: Any, driver_name: str, attempt: int, result: DriverResult
    ) -> None:
        """Hand one attempt's steps to the trajectory recorder.

        Popped off the result, not copied: the metadata is later merged into
        the task row, and a run's steps (hundreds, some large) belong in
        agent_run_steps, not in AgentTask.properties.
        """
        if result.metadata is not None:
            # Which driver produced this: the scorecards group by it.
            result.metadata.setdefault("driver", driver_name)
        steps = (result.metadata or {}).pop("steps", None)
        if not steps:
            return
        await self._emit(
            EventType.DRIVER_STEPS,
            {
                "tenant_id": tenant_id,
                "task_id": str(task_id),
                "driver": driver_name,
                "attempt": attempt,
                "steps": steps,
            },
        )

    async def _emit(self, event_type: EventType, payload: dict) -> None:
        """Emit an event if event_bus is available."""
        if self._event_bus:
            try:
                await self._event_bus.emit(event_type, payload, source="dispatcher")
            except Exception:
                logger.debug("Failed to emit event %s", event_type, exc_info=True)

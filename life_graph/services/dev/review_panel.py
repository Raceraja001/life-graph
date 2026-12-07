"""Two-model review panel for risky diffs: independent local reviews, veto-only.

docs/specs/agent-drivers.md, "Review panel" (amendment 2026-11-28, step 6 of
the router/council decision, race-app
``docs/research/2026-11-28-router-council/04-decision.md``).

What it is. When a landing change is *risky* (:func:`risky_reasons`: the risk
report has a warn/block finding or is incomplete, the diff touches a protected
path, or it is larger than ``driver_review_panel_min_lines``), every model in
``driver_review_panel_models`` (default ``ollama_chat/qwen2.5-coder:14b`` and
``ollama_chat/gpt-oss:20b``) reviews the real diff **in parallel and blind
to the others** -- each answers ``objection``, ``approve`` or
``not_reviewed``, with a reason. The combine is deterministic
(:func:`aggregate`): **any objection = the panel objects; otherwise any
not-reviewed = the panel did not review; only all-approve approves.** No
chairman, no majority: a single dissenter cannot be outvoted.

Who it may stop (CHARTER invariant 1). The panel's "approve" never approves
anything: it adds no trust the change does not already need. Only an objection
or a not-reviewed verdict has an effect, and only in ``enforce`` mode, where it
routes the task to a person (drivers/review_stages.py). In ``shadow`` mode
(the first step, until outcome data shows the panel helps) the verdict is only
recorded, in the background, with a timeout, and gates nothing.

Where code goes (CHARTER invariant 7). Only local model ids run
(:func:`is_local_model`: ``ollama/``, ``ollama_chat/``, ``resident/``); any other id in the
setting is refused and counts as ``not_reviewed`` for that member -- the
model is never called. Each call runs under ``only_models([model])``, so it
cannot fail over to a cloud or paid model. The prompt carries the task
instruction and the diff only: no memories, preferences or procedures.

Evidence, not scores (review council 2026-11-29). An objection counts only if
it names the concrete failure, who or what it affects, and the file and line
in the diff (the OpenHands code-review skill's bar for a material finding).
One without that evidence, or naming a file the diff does not touch, is
recorded as ``not_reviewed`` ("unsupported objection"): it is not a veto. Each
member also gives a 1-10 score; it is logged and never gates (a self-score is
uncalibrated: PR-Agent removed its own after it dropped correct fixes). Shadow
mode runs on every local-driver code diff, not only risky ones, and the
outcome log records whether the panel agreed with the owner's decision
(:func:`agreement`), so moving to ``enforce`` can be decided on data.

The idea (independent proposers, no vote) comes from the Mixture-of-Agents
study (togethercomputer/MoA, Apache-2.0) and the multi-agent debate paper's
finding that reviewers who see each other agree too easily; no code was
ported from either.
"""

from __future__ import annotations

import asyncio
import json
import logging
import re
import time
from collections.abc import Awaitable, Callable, Coroutine, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from life_graph.config import settings
from life_graph.services.dev.change_policy import classify, protected_hits
from life_graph.services.dev.risk_report import parse_unified_diff
from life_graph.services.llm import vram_budget
from life_graph.services.llm.client import get_resilient_llm
from life_graph.services.llm.resilient import only_models

logger = logging.getLogger(__name__)

# Task property the panel's record is stored under (agent_tasks.properties).
PANEL_KEY = "review_panel"

OBJECTION = "objection"
APPROVE = "approve"
NOT_REVIEWED = "not_reviewed"
# Stored when the panel did not run on purpose (not risky, busy): not a verdict.
SKIPPED = "skipped"

MODES = ("off", "shadow", "enforce")

# Only runtimes on this machine. Deliberately not the configurable
# connector_local_model_prefixes: widening that list must not widen this one.
# ``resident/`` is the shared, already-loaded model (services/llm/vram_budget.py).
LOCAL_PREFIXES = ("ollama/", "ollama_chat/", "resident/")

# Why a member did not run at all (PanelVerdict.skipped): it did not fit the
# GPU beside the resident model and the embedder.
SKIP_VRAM = "vram"

_DIFF_MAX = 30_000
# Room for the task plus the project's STANDARDS.md excerpt (services/dev/quality/standards.py).
_INSTRUCTION_MAX = 7_000
_REASON_MAX = 1_000
# Shadow panels in flight at once; more are recorded as skipped (one GPU).
MAX_SHADOW_IN_FLIGHT = 2

_PROMPT = """/no_think
You are one of several independent reviewers of a code change an AI agent \
made. You do not see the other reviewers. You can object; your approval alone \
never lands the change.

Review for:
- correctness: bugs, broken behaviour, missing error handling, wrong logic;
- security: injection, leaked secrets, missing authorisation or tenant checks, \
unsafe input handling;
- scope: changes the task did not ask for, or parts of the task left undone.

The task the agent was given:
{instruction}

The change (unified diff):
{diff}

Object only for a concrete, serious problem, with evidence: the failure (what \
goes wrong, and when), who or what is affected, and the file and line in the \
diff where it happens. An objection without all three is ignored. Also give a \
score from 1 (wrong) to 10 (clearly right); the score is only logged.

Answer with JSON only: {{"verdict": "approve" or "object", "reason": "one or \
two sentences", "failure": "what goes wrong", "affected": "who or what it \
affects", "file": "path/in/the/diff.py", "line": 123, "score": 1-10}}"""

_THINK = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)

ChatFn = Callable[[str, str], Awaitable[str]]


@dataclass(frozen=True)
class MemberVerdict:
    """One panel member's review."""

    model: str
    verdict: str  # objection | approve | not_reviewed
    reason: str | None = None
    duration_ms: int = 0
    # An objection's failure / affected / file / line (see the module docstring).
    evidence: Mapping[str, Any] | None = None
    # The member's 1-10 score: logged, never gating.
    score: int | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "model": self.model,
            "verdict": self.verdict,
            "reason": self.reason,
            "duration_ms": self.duration_ms,
            "evidence": dict(self.evidence) if self.evidence else None,
            "score": self.score,
        }


@dataclass(frozen=True)
class PanelVerdict:
    """The panel's combined verdict (:func:`aggregate`)."""

    verdict: str  # objection | approve | not_reviewed
    reason: str | None = None
    members: tuple[MemberVerdict, ...] = field(default_factory=tuple)
    # Members left out before they ran: ((model, why, detail), ...). Not
    # verdicts, so aggregate() never sees them.
    skipped: tuple[tuple[str, str, str], ...] = field(default_factory=tuple)

    @property
    def needs_person(self) -> bool:
        """What ``enforce`` acts on: anything but a unanimous approval."""
        return self.verdict != APPROVE


def is_local_model(model: str | None) -> bool:
    """Whether *model* is a local runtime id the panel may call."""
    return bool(model) and str(model).strip().lower().startswith(LOCAL_PREFIXES)


def panel_models(raw: str | None = None) -> list[str]:
    """The configured member ids (``driver_review_panel_models``), in order, deduplicated."""
    text = settings.driver_review_panel_models if raw is None else raw
    out: list[str] = []
    for part in (text or "").split(","):
        model = part.strip()
        if model and model not in out:
            out.append(model)
    return out


# ── Which diffs the panel reviews (pure) ──────────────────────


def risky_reasons(
    report: Mapping[str, Any] | None,
    diff_text: str | None,
    *,
    protected_globs: list[str] | None = None,
    min_lines: int | None = None,
) -> list[str]:
    """Why this change is risky enough for the panel (empty = it is not).

    Reuses the risk report (services/dev/risk_report.py) and the gate's
    protected globs (change_policy.protected_hits). A missing or incomplete
    report counts as risky: "could not tell" is never "safe".
    """
    reasons: list[str] = []
    if not report:
        reasons.append("no risk report")
    else:
        if not report.get("complete", False):
            reasons.append("risk report incomplete")
        block, warn = int(report.get("block") or 0), int(report.get("warn") or 0)
        if block or warn:
            reasons.append(f"risk report: {block} block, {warn} warn")
    files = parse_unified_diff(diff_text or "")
    hits = protected_hits(list(files), protected_globs)
    if hits:
        reasons.append(f"touches protected paths: {', '.join(hits[:5])}")
    threshold = settings.driver_review_panel_min_lines if min_lines is None else min_lines
    lines = sum(len(info["added"]) + int(info["removed"]) for info in files.values())
    if lines > threshold:
        reasons.append(f"{lines} changed lines (panel threshold {threshold})")
    return reasons


# ── Aggregation (pure) ────────────────────────────────────────


def aggregate(members: list[MemberVerdict] | tuple[MemberVerdict, ...]) -> PanelVerdict:
    """Combine member verdicts: any objection objects; else any not-reviewed
    is not-reviewed; only a unanimous approval approves. No chairman, no vote.

    An empty panel did not review. An unknown member verdict counts as
    not-reviewed (never as approval).
    """
    ms = tuple(members)
    if not ms:
        return PanelVerdict(NOT_REVIEWED, "the panel has no members", ms)
    objections = [m for m in ms if m.verdict == OBJECTION]
    if objections:
        why = "; ".join(f"{m.model}: {_objection_text(m)}" for m in objections)
        return PanelVerdict(OBJECTION, why[:2000], ms)
    missing = [m for m in ms if m.verdict != APPROVE]
    if missing:
        why = "; ".join(f"{m.model}: {m.reason or 'not reviewed'}" for m in missing)
        return PanelVerdict(NOT_REVIEWED, why[:2000], ms)
    return PanelVerdict(APPROVE, None, ms)


def _objection_text(m: MemberVerdict) -> str:
    ev = m.evidence or {}
    if not ev:
        return m.reason or "objection"
    where = f"{ev.get('file')}:{ev.get('line')}"
    return f"{where}: {ev.get('failure')} (affects {ev.get('affected')})"


def _score(value: Any) -> int | None:
    try:
        n = int(value)
    except (TypeError, ValueError):
        return None
    return n if 1 <= n <= 10 else None


def _evidence(answer: Mapping[str, Any]) -> dict[str, Any]:
    line = answer.get("line")
    try:
        line = int(line)
    except (TypeError, ValueError):
        line = None
    return {
        "failure": str(answer.get("failure") or "").strip()[:_REASON_MAX],
        "affected": str(answer.get("affected") or "").strip()[:300],
        "file": str(answer.get("file") or "").strip().removeprefix("./")[:300],
        "line": line if line and line > 0 else None,
    }


def missing_evidence(evidence: Mapping[str, Any], files: set[str] | None = None) -> list[str]:
    """What an objection lacks to count as a veto (empty = it is evidence-backed)."""
    missing = [k for k in ("failure", "affected", "file", "line") if not evidence.get(k)]
    if not missing and files is not None and evidence["file"] not in files:
        missing.append(f"a file in the diff ({evidence['file']} is not)")
    return missing


def parse_member(
    model: str, text: str | None, duration_ms: int = 0, files: set[str] | None = None
) -> MemberVerdict:
    """A model's JSON answer as a member verdict; unreadable = not reviewed.

    An objection without its evidence (failure, affected, file:line, and with
    *files* given, a file the diff touches) is recorded as not reviewed: it is
    not a veto. The score is kept for the log only.
    """
    body = _THINK.sub("", text or "")
    match = re.search(r"\{.*\}", body, re.DOTALL)
    try:
        answer = json.loads(match.group(0)) if match else {}
    except json.JSONDecodeError:
        answer = {}
    if not isinstance(answer, dict):
        answer = {}
    verdict = str(answer.get("verdict") or "").strip().lower()
    reason = str(answer.get("reason") or "").strip()[:_REASON_MAX] or None
    score = _score(answer.get("score"))
    if verdict in ("approve", "approved", "ok"):
        return MemberVerdict(model, APPROVE, reason, duration_ms, score=score)
    if verdict in ("object", "objection", "block", "request_changes"):
        evidence = _evidence(answer)
        missing = missing_evidence(evidence, files)
        if missing:
            why = f"unsupported objection (no {', '.join(missing)}): {reason or 'objection'}"
            return MemberVerdict(
                model, NOT_REVIEWED, why[:_REASON_MAX], duration_ms, evidence, score
            )
        return MemberVerdict(model, OBJECTION, reason or "objection", duration_ms, evidence, score)
    return MemberVerdict(model, NOT_REVIEWED, "no readable verdict", duration_ms, score=score)


# ── Running it ────────────────────────────────────────────────


def build_prompt(instruction: str, diff_text: str) -> str:
    """The one prompt every member gets: the task instruction and the diff, nothing else."""
    return _PROMPT.format(
        instruction=(instruction or "").strip()[:_INSTRUCTION_MAX],
        diff=diff_text[:_DIFF_MAX],
    )


async def _chat_local(model: str, prompt: str) -> str:
    """One completion on *model* only (no failover to any other model)."""
    with only_models([model]):
        return await get_resilient_llm().chat(
            [{"role": "user", "content": prompt}],
            model=model,
            temperature=0,
            max_tokens=1500,  # 400 cut a long reason off mid-JSON (2026-12-07)
        )


async def review_one(
    model: str,
    instruction: str,
    diff_text: str | None,
    *,
    timeout: float,
    chat: ChatFn | None = None,
) -> MemberVerdict:
    """One member's independent review. Never raises; any failure is not-reviewed."""
    if not is_local_model(model):
        return MemberVerdict(model, NOT_REVIEWED, "refused: not a local model")
    if not diff_text or not diff_text.strip():
        return MemberVerdict(model, NOT_REVIEWED, "no diff to review")
    call = chat or _chat_local
    start = time.monotonic()
    try:
        text = await asyncio.wait_for(call(model, build_prompt(instruction, diff_text)), timeout)
    except TimeoutError:
        ms = int((time.monotonic() - start) * 1000)
        return MemberVerdict(model, NOT_REVIEWED, f"timed out after {timeout:g}s", ms)
    except Exception as exc:  # noqa: BLE001 - any failure = this member did not review
        ms = int((time.monotonic() - start) * 1000)
        logger.warning("Review panel member %s unavailable: %s", model, exc)
        return MemberVerdict(model, NOT_REVIEWED, f"unavailable ({type(exc).__name__})", ms)
    files = set(parse_unified_diff(diff_text))
    return parse_member(model, text, int((time.monotonic() - start) * 1000), files)


async def run_panel(
    instruction: str,
    diff_text: str | None,
    *,
    models: list[str] | None = None,
    timeout: float | None = None,
    chat: ChatFn | None = None,
) -> PanelVerdict:
    """Every member reviews in parallel (blind to the others); then :func:`aggregate`.

    VRAM (services/llm/vram_budget.py). The first member must fit the local
    budget; one that does not is refused and is not reviewed. Each later member
    is a second model on the GPU, so it runs only if it also fits beside the
    resident model and the embedder (:func:`vram_budget.panel_room_gb`). If it
    does not, it is skipped (``PanelVerdict.skipped``; the record says
    ``second_member_skipped: vram``), not counted as a verdict.
    """
    ids = panel_models() if models is None else list(models)
    limit = float(settings.driver_review_panel_timeout_seconds if timeout is None else timeout)
    ids, refused, skipped = _fit_members(ids)
    results = await asyncio.gather(
        *(review_one(m, instruction, diff_text, timeout=limit, chat=chat) for m in ids),
        return_exceptions=True,
    )
    members = [
        r
        if isinstance(r, MemberVerdict)
        else MemberVerdict(m, NOT_REVIEWED, f"unavailable ({type(r).__name__})")
        for m, r in zip(ids, results, strict=True)
    ]
    verdict = aggregate([*refused, *members])
    return PanelVerdict(verdict.verdict, verdict.reason, verdict.members, tuple(skipped))


def _fit_members(
    ids: list[str],
) -> tuple[list[str], list[MemberVerdict], list[tuple[str, str, str]]]:
    """``(to_run, refused, skipped)``: the VRAM rules of :func:`run_panel`."""
    run: list[str] = []
    refused: list[MemberVerdict] = []
    skipped: list[tuple[str, str, str]] = []
    for i, model in enumerate(ids):
        if not is_local_model(model):
            run.append(model)  # review_one refuses it: not a local model
            continue
        if i == 0:
            check = vram_budget.check(model, where="review panel")
            if not check.allowed:
                refused.append(MemberVerdict(model, NOT_REVIEWED, f"refused: vram: {check.reason}"))
                continue
        else:
            check = vram_budget.check(
                model, where="review panel (second member)", room=vram_budget.panel_room_gb()
            )
            if not check.allowed and not vram_budget.is_resident(model):
                skipped.append((model, SKIP_VRAM, check.reason))
                continue
            if not check.allowed:
                refused.append(MemberVerdict(model, NOT_REVIEWED, f"refused: vram: {check.reason}"))
                continue
        run.append(model)
    return run, refused, skipped


# ── The stored record ─────────────────────────────────────────


def record(
    mode: str,
    verdict: PanelVerdict | None,
    *,
    risky: list[str] | None = None,
    skipped: str | None = None,
    gated: bool = False,
) -> dict[str, Any]:
    """What ``properties.review_panel`` holds for one dispatch.

    ``verdict`` is the panel's verdict, or ``skipped`` (with ``reason``) when
    it did not run on purpose. ``gated`` is True only when ``enforce`` acted
    on it (the task went to a person).
    """
    if verdict is None:
        return {
            "mode": mode,
            "verdict": SKIPPED,
            "reason": skipped,
            "risky": list(risky or []),
            "members": [],
            "gated": False,
            "at": datetime.now(UTC).isoformat(),
        }
    out = {
        "mode": mode,
        "verdict": verdict.verdict,
        "reason": verdict.reason,
        "risky": list(risky or []),
        "members": [m.as_dict() for m in verdict.members],
        "gated": bool(gated),
        "at": datetime.now(UTC).isoformat(),
    }
    if verdict.skipped:
        out["skipped_members"] = [
            {"model": m, "why": why, "detail": detail} for m, why, detail in verdict.skipped
        ]
        if any(why == SKIP_VRAM for _, why, _ in verdict.skipped):
            out["second_member_skipped"] = SKIP_VRAM
    return out


def panel_for_outcome(task_properties: Mapping[str, Any] | None) -> dict[str, Any] | None:
    """The panel's verdict as the outcome log stores it, from a task's properties.

    For services/dev/outcomes.py: call with ``AgentTask.properties`` when the
    owner's decision is recorded, and store the result as the task's panel
    verdict next to that decision (what shadow mode is compared against).
    None when the panel never wrote a record for the task (mode off, or a
    shadow review still running). Pure, never raises.
    """
    try:
        rec = (task_properties or {}).get(PANEL_KEY)
        if not isinstance(rec, Mapping) or not rec.get("verdict"):
            return None
        members = [
            {
                "model": str(m.get("model")),
                "verdict": str(m.get("verdict")),
                "score": m.get("score"),
            }
            for m in rec.get("members") or []
            if isinstance(m, Mapping)
        ]
        return {
            "mode": str(rec.get("mode") or ""),
            "verdict": str(rec["verdict"]),
            "members": members,
            "risky": [str(r) for r in rec.get("risky") or []],
            "gated": bool(rec.get("gated")),
            "at": rec.get("at"),
        }
    except Exception:  # noqa: BLE001 - malformed stored JSON reads as "no record"
        return None


# Owner decisions (services/dev/outcomes.FINAL) that accept or refuse the change.
_ACCEPTED = frozenset({"merged"})
_REFUSED = frozenset({"pr_rejected", "closed"})


def agreement(panel_verdict: str | None, owner_decision: str | None) -> str | None:
    """Whether the panel agreed with the owner: ``agree`` | ``disagree`` | None.

    An approval agrees with a merge, an objection with a rejection; the
    reverse disagrees. A panel that did not review (or was skipped), or a
    decision that is neither, has no agreement to log.
    """
    if owner_decision in _ACCEPTED:
        accepted = True
    elif owner_decision in _REFUSED:
        accepted = False
    else:
        return None
    if panel_verdict == APPROVE:
        return "agree" if accepted else "disagree"
    if panel_verdict == OBJECTION:
        return "disagree" if accepted else "agree"
    return None


def local_code_diff(driver_name: str | None, diff_text: str | None) -> bool:
    """Whether a local-driver change touches code (what shadow mode always reviews)."""
    if driver_name != "local" or not diff_text:
        return False
    files = list(parse_unified_diff(diff_text))
    return bool(files) and classify(files) == "code"


# ── Shadow runs (fire-and-record) ─────────────────────────────

_background: set[asyncio.Task[Any]] = set()


def in_flight() -> int:
    """Shadow panels still running."""
    return sum(not t.done() for t in _background)


def spawn(coro: Coroutine[Any, Any, Any]) -> asyncio.Task[Any]:
    """Start a shadow panel without waiting for it (a strong reference is kept)."""
    task = asyncio.get_running_loop().create_task(coro, name="review-panel-shadow")
    _background.add(task)
    task.add_done_callback(_background.discard)
    return task


async def drain() -> None:
    """Wait for every shadow panel still running (tests, shutdown)."""
    while _background:
        await asyncio.gather(*list(_background), return_exceptions=True)

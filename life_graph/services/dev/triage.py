"""Readiness / bug triage gate: is this task real and ready before an agent works on it?

Wave 1, item 1 (race-app docs/research/2026-11-30-feature-scan/04-decision.md). Most of the
failed and dismissed overnight tasks were ill-posed work: a bug that no longer exists, a vague
issue, a TODO already done. So an unattended intake, night-shift or bug/fix task first goes
through one cheap step on the local model (``driver_triage_model``, qwen3:14b):

* **bug / fix task** -> write a test that reproduces the bug and run it on the base commit. It
  must FAIL there (pytest exit 1: a real test failure, not a collection error). That test then
  rides along: it stays in the worktree, is bound as the task's acceptance test (each test
  function by node id, so renaming or deleting it fails the check) and the final diff must make
  it pass (verifier ``acceptance_tests_pass``).
* **anything else** -> write 2-5 observable acceptance criteria, added to the instruction.

When it cannot, the model's verdict is one of ``stale``, ``already_fixed``,
``unreproducible`` or ``unclear`` and the task is **parked with one question** for the owner
(``properties.question = {text, options?, asked_by: "triage"}``). Nothing is ever closed or
dismissed on triage's word. When triage itself cannot run (model down or unreadable, no
worktree, the test runner unavailable, the kill switch on) the verdict is ``unverified``: the
task goes to a person and the main run does not start.

Owner-started tasks are exempt unless the owner asks (``properties.triage_requested``).

Ideas adapted, text and code our own:

* imbue-ai/sculptor@43d25058a1ff (MIT) -- sculptor-workflow/skills/fix-bug/SKILL.md: sort a
  report into reproduced / stale / already fixed / unreproducible, and prove a bug with a
  failing test before any fix.
* SWE-agent/SWE-agent@3ea751c0 (MIT) -- config/default.yaml steps 2 and 4: reproduce first,
  then confirm the fix (fail on base, pass after).
* OpenHands/extensions@c04cbe49 (MIT) -- skills/github-issue-triage/SKILL.md: observable
  acceptance criteria, and ask only the one question that is still open.

See THIRD_PARTY_NOTICES.md. The LLM is an advisor here, not the authority: the verdict
"reproduced" is only ever given by actually running the test.
"""

from __future__ import annotations

import ast
import asyncio
import json
import logging
import re
import time
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx

from life_graph.config import settings
from life_graph.services.dev.acceptance import is_js_test_ref, is_safe_test_ref
from life_graph.services.dev.review_panel import is_local_model
from life_graph.services.dev.verifiers import _verify_acceptance_tests_pass
from life_graph.services.llm import local_runtime, vram_budget
from life_graph.services.llm.client import get_resilient_llm
from life_graph.services.llm.resilient import only_models

logger = logging.getLogger(__name__)

#: Task origins that are always triaged (unattended work nobody asked for right now).
TRIAGE_ORIGINS = frozenset({"intake", "nightly"})
#: Origins never triaged: work cut from an owner-approved plan, a team's own pieces, a race.
#: A schedule is a standing instruction the owner wrote (e.g. the nightly health check:
#: "run the checks; if anything fails, fix it; else say no changes are needed"): there is
#: no report to reproduce, so it is treated as owner-started.
EXEMPT_ORIGINS = frozenset(
    {
        "plan_approval",
        "team_worker",
        "team_integration",
        "arena",
        "outcome_resolution",
        "schedule",
        "skill_bench",
    }
)
#: Only a task's title (its first sentence, at most this long) says whether it is a fix.
_TITLE_MAX = 120

REPRODUCED = "reproduced"  # bug: a test fails on the base commit
READY = "ready"  # not a bug: acceptance criteria written
STALE = "stale"
ALREADY_FIXED = "already_fixed"
UNREPRODUCIBLE = "unreproducible"
UNCLEAR = "unclear"
UNVERIFIED = "unverified"  # triage could not run: a person decides
WAIVED = "waived"  # the owner resumed or answered after a park
#: The verdicts that park the task with one question.
PARK_VERDICTS = (STALE, ALREADY_FIXED, UNREPRODUCIBLE, UNCLEAR)

MIN_CRITERIA, MAX_CRITERIA = 2, 5
_CRITERION_MAX = 300
_QUESTION_MAX = 400
_OPTION_MAX = 80
_TEST_MAX_CHARS = 12_000
_PROMPT_INSTRUCTION_MAX = 9_000
#: The CODE block (task context plus, on the code-lookup re-run, what the question asked for).
_PROMPT_CODE_MAX = 10_000
_EVIDENCE_MAX = 1_200
#: Model calls per triage: the first, plus one repair when its test or reply was unusable.
MAX_ATTEMPTS = 2

_BUG_WORDS = re.compile(
    r"\b(fix(es|ed|ing)?|bugs?|broken|breaks?|crash(es|ed|ing)?|regressions?|"
    r"exceptions?|traceback|errors?|fail(s|ed|ing|ure)?|wrong|incorrect)\b",
    re.IGNORECASE,
)
_BUG_FINDING_KINDS = frozenset({"failing_ci", "production_error", "error", "bug", "crash"})
_JSON_BLOCK = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL)
_JS_FAILED = re.compile(r"(?:Tests:?\s+(\d+) failed|^\s*(\d+) fail\s*$)", re.MULTILINE)

ChatFn = Callable[[str, str], Awaitable[str]]
#: Given what a parking verdict asked (question + reason), the repository code it
#: names that exists ("" for none): services/dev/triage_context.lookup.
LookupFn = Callable[[str], str]
LoadFn = Callable[[str], Awaitable[None]]
RunTestsFn = Callable[[Path, dict], Awaitable[tuple[bool | None, dict]]]


# ── Who is triaged ─────────────────────────────────────────


def owner_started(props: Mapping[str, Any]) -> bool:
    """Someone asked for this task right now (dashboard, API, MCP, "start now")."""
    return bool(props.get("requested_by") or props.get("interactive"))


def is_bug_task(instruction: str | None, props: Mapping[str, Any] | None = None) -> bool:
    """Whether the task asks to fix something (its title, or the finding it came from)."""
    props = props or {}
    automation = props.get("automation") or {}
    key = str(automation.get("external_key") or "")
    if str(props.get("finding_kind") or "") in _BUG_FINDING_KINDS or key.startswith("ci:"):
        return True
    text = (instruction or "").strip()
    first = text.splitlines()[0] if text else ""
    title = re.split(r"(?<=[.!?])\s", first, maxsplit=1)[0][:_TITLE_MAX]
    return bool(_BUG_WORDS.search(title))


def applies(props: Mapping[str, Any], instruction: str | None, task_type: str | None) -> str | None:
    """Why this task goes through triage (``"intake"``, ``"nightly"``, ``"bug"``,
    ``"requested"``), or None when it does not."""
    if not settings.driver_triage_enabled:
        return None
    if props.get("triage_requested"):
        return "requested"
    if task_type == "plan" or props.get("spec_first"):
        return None
    origin = str(props.get("origin") or "")
    if origin in EXEMPT_ORIGINS or owner_started(props):
        return None
    if origin in TRIAGE_ORIGINS:
        return origin
    if is_bug_task(instruction, props):
        return "bug"
    return None


# ── Talking to the model ───────────────────────────────────

_PROMPT_BUG = """You are checking whether a bug report is real before anyone spends time fixing it.
You do NOT fix anything. Read the report and the code context, then reply with ONE JSON object
and nothing else.

If you can reproduce it, write ONE small {lang} test file that exercises the reported behaviour
and FAILS on the current code because of the bug (not because of a typo, an import error or a
missing fixture). Use the project's real module paths and names from the context. The test must
pass once the bug is fixed.
  {{"status": "ready", "test_path": "<relative path to a NEW test file, e.g. {example}>",
    "test_code": "<the whole file>"}}

If you cannot, say why with one of these statuses and ask the owner ONE short question whose
answer would unblock the work (offer 2-3 short answer options when they fit). Never ask the owner
for code, definitions, constants or file contents: they are in the repository, and the parts that
matter are under CODE below. Ask only about what is wanted.
  "stale"          - the code it talks about no longer exists or has changed shape
  "already_fixed"  - the current code already behaves correctly
  "unreproducible" - you cannot see how to trigger it from the description
  "unclear"        - the report does not say what is wrong or what should happen
  {{"status": "<one of the above>", "reason": "<one sentence>", "question": "<one question>",
    "options": ["...", "..."]}}

Existing test files (for naming and layout): {tests}
{feedback}
--- BUG REPORT ---
{instruction}
{code}"""

_PROMPT_CHANGE = """You are checking whether a task is ready to be worked on. You do NOT do the
work. Read the task and the code context, then reply with ONE JSON object and nothing else.

If it is clear enough, write 2 to 5 acceptance criteria: short, observable statements a reviewer
can check against the finished change (behaviour, not implementation steps).
  {{"status": "ready", "criteria": ["...", "..."]}}

If it is not, say why with one of these statuses and ask the owner ONE short question whose
answer would unblock the work (offer 2-3 short answer options when they fit). Never ask the owner
for code, definitions, constants or file contents: they are in the repository, and the parts that
matter are under CODE below. Ask only about what is wanted.
  "stale"         - the code or item it talks about no longer exists
  "already_fixed" - the current code already does what is asked
  "unclear"       - it does not say what should change or what done looks like
  {{"status": "<one of the above>", "reason": "<one sentence>", "question": "<one question>",
    "options": ["...", "..."]}}
{feedback}
--- TASK ---
{instruction}
{code}"""


def code_section(context: str | None) -> str:
    """The CODE block of the prompt: repository code read for this task ("" when none)."""
    body = (context or "").strip()[:_PROMPT_CODE_MAX]
    if not body:
        return ""
    return (
        "\n--- CODE (from this repository, at the base commit; read it, do not ask for it) ---\n"
        f"{body}\n"
    )


def build_prompt(
    instruction: str,
    *,
    bug: bool,
    tests: list[str] | None = None,
    feedback: str | None = None,
    context: str | None = None,
) -> str:
    """The one prompt for this attempt: the instruction (with the dispatcher's code
    context) and *context*, the code triage itself read (services/dev/triage_context.py)."""
    text = (instruction or "").strip()[:_PROMPT_INSTRUCTION_MAX]
    note = f"\n--- YOUR PREVIOUS ATTEMPT DID NOT WORK ---\n{feedback.strip()}\n" if feedback else ""
    code = code_section(context)
    if not bug:
        return _PROMPT_CHANGE.format(instruction=text, feedback=note, code=code)
    listing = ", ".join((tests or [])[:40]) or "(none found)"
    js = bool(tests) and all(is_js_test_ref(t) for t in tests[:10])
    return _PROMPT_BUG.format(
        instruction=text,
        feedback=note,
        code=code,
        tests=listing,
        lang="JavaScript/TypeScript (vitest)" if js else "pytest",
        example="src/foo.repro.test.ts" if js else "tests/unit/test_repro_<topic>.py",
    )


def parse_reply(text: str | None) -> dict[str, Any] | None:
    """The JSON object in the model's reply (fenced or bare), or None."""
    if not text:
        return None
    candidates = [m.group(1) for m in _JSON_BLOCK.finditer(text)]
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        candidates.append(text[start : end + 1])
    for raw in candidates:
        try:
            data = json.loads(raw)
        except (ValueError, TypeError):
            continue
        if isinstance(data, dict):
            return data
    return None


def _clean(value: Any, limit: int) -> str:
    return " ".join(str(value or "").split())[:limit]


def criteria_of(data: Mapping[str, Any]) -> list[str]:
    """2-5 distinct, non-empty criteria from the reply ([] when there are fewer than 2)."""
    raw = data.get("criteria")
    out: list[str] = []
    for item in raw if isinstance(raw, list) else []:
        text = _clean(item, _CRITERION_MAX)
        if text and text.lower() not in {c.lower() for c in out}:
            out.append(text)
    return out[:MAX_CRITERIA] if len(out) >= MIN_CRITERIA else []


# ── The question ───────────────────────────────────────────

#: Option ids of the default questions: ``drop`` dismisses the task (the
#: questions API, services/dev/questions.py), ``run`` resumes it. Options the
#: model wrote are plain strings (ids ``o1``.. by position) and always resume.
RUN_OPTION = "run"
DROP_OPTION = "drop"
#: Labels of the drop options before they carried an id (positional ``o1``/``o2``):
#: questions parked before then still read as a drop.
DROP_LABELS = frozenset({"Drop it", "It's fixed - drop it"})


def _opt(ident: str, label: str) -> dict[str, str]:
    return {"id": ident, "label": label}


_DEFAULT_QUESTIONS = {
    STALE: (
        "This looks stale: the code it refers to seems to have changed. Is it still wanted?",
        [_opt(RUN_OPTION, "Still wanted - run it"), _opt(DROP_OPTION, "Drop it")],
    ),
    ALREADY_FIXED: (
        "This looks already fixed on the base branch. Is something still wrong?",
        [_opt(DROP_OPTION, "It's fixed - drop it"), _opt(RUN_OPTION, "Still broken - run it")],
    ),
    UNREPRODUCIBLE: (
        "I could not reproduce this with a failing test. Can you give the exact steps or input?",
        [_opt(RUN_OPTION, "Run it anyway"), _opt(DROP_OPTION, "Drop it")],
    ),
    UNCLEAR: (
        "This is not clear enough to start. What should be different when it is done?",
        [_opt(RUN_OPTION, "Run it anyway"), _opt(DROP_OPTION, "Drop it")],
    ),
}


def question_for(verdict: str, data: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """``{text, options?, asked_by: "triage", verdict, asked_at}``: exactly one question."""
    data = data or {}
    default_text, default_options = _DEFAULT_QUESTIONS.get(verdict, _DEFAULT_QUESTIONS[UNCLEAR])
    text = _clean(data.get("question"), _QUESTION_MAX)
    if text and "?" in text:
        # One question: keep only the first sentence that asks something.
        text = text[: text.index("?") + 1]
    raw = data.get("options")
    options: list[Any] = [
        _clean(o, _OPTION_MAX) for o in (raw if isinstance(raw, list) else []) if _clean(o, 1)
    ][:3]
    record: dict[str, Any] = {
        "text": text or default_text,
        "asked_by": "triage",
        "verdict": verdict,
        "asked_at": datetime.now(UTC).isoformat(),
    }
    record["options"] = options or [dict(o) for o in default_options]
    return record


# ── The reproduction test ──────────────────────────────────


def test_nodes(path: str, source: str) -> list[str]:
    """Node ids of the test functions in a pytest file (``path::test_x``, ``path::C::test_x``).

    Binding each node (not just the file) means a renamed or deleted test fails the
    acceptance check instead of being skipped. [] when the source does not parse.
    """
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    nodes: list[str] = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.name.startswith(
            "test"
        ):
            nodes.append(f"{path}::{node.name}")
        elif isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
            for child in node.body:
                if isinstance(
                    child, ast.FunctionDef | ast.AsyncFunctionDef
                ) and child.name.startswith("test"):
                    nodes.append(f"{path}::{node.name}::{child.name}")
    return nodes


def check_test_reply(data: Mapping[str, Any], workdir: Path) -> tuple[str, str, list[str]] | str:
    """``(path, code, bound refs)`` for a usable reproduction test, else why not (a str)."""
    path = str(data.get("test_path") or "").strip().removeprefix("./")
    code = str(data.get("test_code") or "")
    if not path or not code.strip():
        return "the reply had no test_path / test_code"
    if not is_safe_test_ref(path) or "::" in path:
        return f"{path!r} is not a plain relative test file path"
    if len(code) > _TEST_MAX_CHARS:
        return "the test file is too long for a reproduction"
    target = workdir / path
    try:
        target.resolve().relative_to(workdir.resolve())
    except ValueError:
        return f"{path!r} is outside the worktree"
    if target.exists():
        return f"{path} already exists; write a NEW file"
    if is_js_test_ref(path):
        return path, code, [path]
    nodes = test_nodes(path, code)
    if not nodes:
        return "the file has no test functions (or does not parse)"
    return path, code, nodes


def failed_for_real(passed: bool | None, evidence: Mapping[str, Any], *, js: bool) -> bool:
    """A real test failure: pytest exit 1, or a JS runner that reports failed tests."""
    if passed is not False:
        return False
    if js:
        runs = evidence.get("runs") or []
        return bool(runs) and all(_JS_FAILED.search(str(r.get("stdout") or "")) for r in runs)
    return evidence.get("returncode") == 1


def evidence_text(evidence: Mapping[str, Any]) -> str:
    """What the test run printed, clipped (for the owner and the next attempt)."""
    if evidence.get("runs"):
        out = "\n".join(str(r.get("stdout") or "") for r in evidence["runs"])
    else:
        out = str(evidence.get("stdout") or evidence.get("note") or evidence.get("error") or "")
    return out.strip()[-_EVIDENCE_MAX:]


def list_tests(workdir: Path, limit: int = 40) -> list[str]:
    """A few existing test files, so the model follows the project's layout."""
    found: list[str] = []
    for pattern in ("tests/**/test_*.py", "**/*.test.ts", "**/*.test.tsx", "**/*.test.js"):
        for p in sorted(workdir.glob(pattern)):
            rel = p.relative_to(workdir).as_posix()
            if "node_modules" in rel or rel.startswith("."):
                continue
            found.append(rel)
            if len(found) >= limit:
                return found
    return found


# ── The outcome ────────────────────────────────────────────


@dataclass
class TriageResult:
    """What triage decided, and the evidence for it (``properties.triage``)."""

    verdict: str
    reason: str = ""
    kind: str = "change"  # "bug" | "change"
    model: str = ""
    duration_ms: int = 0
    attempts: int = 0
    criteria: list[str] = field(default_factory=list)
    # {path, nodes, content, base: {returncode, output}} for a reproduced bug.
    repro: dict[str, Any] | None = None
    question: dict[str, Any] | None = None
    # The guard: a question that asked for repository code got it attached and
    # triage ran once more ({asked, attached_chars, then}); None when it did not.
    code_lookup: dict[str, Any] | None = None

    @property
    def proceeds(self) -> bool:
        return self.verdict in (REPRODUCED, READY, WAIVED)

    @property
    def parks(self) -> bool:
        return self.verdict in PARK_VERDICTS

    def as_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["at"] = datetime.now(UTC).isoformat()
        return data

    def summary(self) -> str:
        if self.verdict == REPRODUCED and self.repro:
            return f"reproduced: {self.repro['path']} fails on the base commit"
        if self.verdict == READY and not self.criteria:
            return f"ready: {self.reason}"
        if self.verdict == READY:
            return f"ready: {len(self.criteria)} acceptance criteria"
        if self.parks and self.question:
            return f"{self.verdict}: asks the owner: {self.question['text']}"
        return f"{self.verdict}: {self.reason}"


def criteria_block(criteria: list[str]) -> str:
    """The instruction addendum for a ready (non-bug) task ("" for no criteria)."""
    if not criteria:
        return ""
    lines = "\n".join(f"AC-{i}: {c}" for i, c in enumerate(criteria, 1))
    return "\n\n--- ACCEPTANCE CRITERIA (from triage; the change must meet each one) ---\n" + lines


def repro_block(repro: Mapping[str, Any]) -> str:
    """The instruction addendum for a reproduced bug."""
    base = (repro.get("base") or {}).get("output") or ""
    return (
        "\n\n--- REPRODUCTION TEST (from triage) ---\n"
        f"{repro['path']} is already in this worktree. It reproduces the bug: it FAILS on the "
        "base commit. Fix the code so it passes. Do not delete, rename or weaken it; it is "
        "this task's acceptance check.\n"
        + (f"Its failure on the base commit:\n{base[-600:]}\n" if base else "")
    )


def answer_block(question: Mapping[str, Any]) -> str:
    """The owner's answer to triage's question, for the run after it."""
    raw = question.get("answer")
    if isinstance(raw, Mapping):
        # The questions API's record (services/dev/questions.py):
        # {option, label, text, by, decided_by, at}.
        parts = [_clean(raw.get("label"), 500), _clean(raw.get("text"), 2000)]
        answer = " -- ".join(p for p in parts if p)
    else:
        answer = _clean(raw, 2000)
    if not answer:
        return ""
    return (
        "\n\n--- THE OWNER'S ANSWER TO A QUESTION ABOUT THIS TASK ---\n"
        f"Q: {question.get('text')}\nA: {answer}"
    )


# ── Running it ─────────────────────────────────────────────


async def load_local(model: str) -> None:
    """Load *model* into Ollama with no prompt, at the context size every call asks for.

    Loading is the slow, variable part (a cold load waits for the GPU to be freed and
    reads the weights from disk); timing it apart keeps the per-call limit honest.
    Raises on any failure: the caller fails closed. Non-Ollama ids have nothing to load.
    """
    name = model.strip()
    for prefix in ("ollama_chat/", "ollama/"):
        if name.startswith(prefix):
            name = name.removeprefix(prefix)
            break
    else:
        return
    body = {
        "model": name,
        "keep_alive": local_runtime.keep_alive(),
        "options": {"num_ctx": local_runtime.num_ctx()},
    }
    async with httpx.AsyncClient(timeout=None) as client:
        resp = await client.post(f"{local_runtime.ollama_base()}/api/generate", json=body)
        resp.raise_for_status()


async def chat_local(model: str, prompt: str) -> str:
    """One completion on *model* only: no failover to any other (paid) model."""
    with only_models([model]):
        return await get_resilient_llm().chat(
            [{"role": "user", "content": prompt}],
            model=model,
            temperature=0,
            max_tokens=2500,
        )


@dataclass
class _Verdict:
    """A final verdict from one attempt (the caller fills in timing)."""

    verdict: str
    reason: str
    extra: dict[str, Any] = field(default_factory=dict)


async def _try_test(
    data: Mapping[str, Any],
    workdir: Path,
    test_ctx: Mapping[str, Any],
    run_tests: RunTestsFn,
) -> _Verdict | str:
    """Write the proposed reproduction test, run it on the base: a verdict, or feedback."""
    checked = check_test_reply(data, workdir)
    if isinstance(checked, str):
        return f"The test could not be used: {checked}."
    path, code, refs = checked
    target = workdir / path
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(code, encoding="utf-8")
        passed, evidence = await run_tests(workdir, {**test_ctx, "acceptance_tests": refs})
    except Exception as exc:  # noqa: BLE001 - the runner broke: triage could not run
        target.unlink(missing_ok=True)
        return _Verdict(UNVERIFIED, f"the test runner failed ({type(exc).__name__})")
    output = evidence_text(evidence)
    if failed_for_real(passed, evidence, js=is_js_test_ref(path)):
        base = {"returncode": evidence.get("returncode"), "output": output}
        repro = {"path": path, "nodes": refs, "content": code, "base": base}
        return _Verdict(REPRODUCED, "the test fails on the base commit", {"repro": repro})
    target.unlink(missing_ok=True)
    if passed is None:
        note = str(evidence.get("note") or "no test runner")
        return _Verdict(UNVERIFIED, f"the reproduction test could not run: {note}")
    if passed is True:
        return _Verdict(
            UNREPRODUCIBLE,
            f"{path} passes on the base commit, so the bug did not reproduce",
            {
                "question": question_for(UNREPRODUCIBLE, {}),
                "repro": {"path": path, "base": {"returncode": 0, "output": output}},
            },
        )
    return (
        f"{path} did not run cleanly on the base commit (exit {evidence.get('returncode')}); "
        "it must fail on an assertion about the bug, not on an import or setup error. "
        f"Output:\n{output[-800:]}"
    )


async def _judge(
    data: Mapping[str, Any],
    *,
    bug: bool,
    workdir: Path,
    test_ctx: Mapping[str, Any],
    run_tests: RunTestsFn,
) -> _Verdict | str:
    """One readable reply: a final verdict, or feedback for the next attempt."""
    status = str(data.get("status") or "").strip().lower().replace("-", "_")
    if status in PARK_VERDICTS:
        if status == UNREPRODUCIBLE and not bug:
            status = UNCLEAR
        reason = _clean(data.get("reason"), 500) or status
        return _Verdict(status, reason, {"question": question_for(status, data)})
    if status != READY:
        return f"Unknown status {status!r}; use one of the statuses listed."
    if bug:
        return await _try_test(data, workdir, test_ctx, run_tests)
    criteria = criteria_of(data)
    if criteria:
        return _Verdict(READY, "acceptance criteria written", {"criteria": criteria})
    return f"Give {MIN_CRITERIA} to {MAX_CRITERIA} distinct acceptance criteria."


async def _ask(
    *,
    instruction: str,
    workdir: Path,
    bug: bool,
    test_ctx: Mapping[str, Any],
    model: str,
    timeout: float,
    chat: ChatFn,
    run_tests: RunTestsFn,
    result: TriageResult,
    tests: list[str],
    context: str | None,
    attempts: int,
    feedback: str | None = None,
) -> _Verdict:
    """Up to *attempts* model calls until one gives a final verdict."""
    unreadable = False
    for _ in range(attempts):
        result.attempts += 1
        prompt = build_prompt(instruction, bug=bug, tests=tests, feedback=feedback, context=context)
        try:
            reply = await asyncio.wait_for(chat(model, prompt), timeout)
        except TimeoutError:
            return _Verdict(UNVERIFIED, f"the triage model timed out after {timeout:g}s")
        except Exception as exc:  # noqa: BLE001 - any model failure: triage could not run
            return _Verdict(UNVERIFIED, f"the triage model is unavailable ({type(exc).__name__})")
        data = parse_reply(reply)
        unreadable = data is None
        if data is None:
            feedback = "Your reply was not a JSON object. Reply with ONE JSON object only."
            continue
        outcome = await _judge(
            data, bug=bug, workdir=workdir, test_ctx=test_ctx, run_tests=run_tests
        )
        if isinstance(outcome, _Verdict):
            return outcome
        feedback = outcome
    if unreadable:
        return _Verdict(UNVERIFIED, f"no readable reply from the triage model in {attempts} tries")
    verdict = UNREPRODUCIBLE if bug else UNCLEAR
    return _Verdict(
        verdict,
        f"after {attempts} attempts: {feedback or 'no usable reply'}",
        {"question": question_for(verdict, {})},
    )


def _asked(outcome: _Verdict) -> str:
    """What a parking verdict asked the owner: its question and its reason."""
    question = (outcome.extra.get("question") or {}).get("text") or ""
    return f"{question}\n{outcome.reason}".strip()


def asks_owner_for_code(outcome: _Verdict) -> bool:
    """A parking verdict whose question asks for code, definitions or files."""
    from life_graph.services.dev.triage_context import asks_for_code

    return outcome.verdict in PARK_VERDICTS and asks_for_code(_asked(outcome))


async def _decide(
    *,
    instruction: str,
    workdir: Path,
    bug: bool,
    test_ctx: Mapping[str, Any],
    model: str,
    timeout: float,
    chat: ChatFn,
    run_tests: RunTestsFn,
    result: TriageResult,
    load: LoadFn | None = None,
    load_timeout: float | None = None,
    context: str | None = None,
    lookup: LookupFn | None = None,
) -> _Verdict:
    if load is not None:
        limit = load_timeout or timeout
        try:
            await asyncio.wait_for(load(model), limit)
        except TimeoutError:
            return _Verdict(UNVERIFIED, f"the triage model did not load within {limit:g}s")
        except Exception as exc:  # noqa: BLE001 - any load failure: triage could not run
            return _Verdict(
                UNVERIFIED, f"the triage model could not be loaded ({type(exc).__name__})"
            )
    common = {
        "instruction": instruction,
        "workdir": workdir,
        "bug": bug,
        "test_ctx": test_ctx,
        "model": model,
        "timeout": timeout,
        "chat": chat,
        "run_tests": run_tests,
        "result": result,
        "tests": list_tests(workdir) if bug else [],
    }
    outcome = await _ask(**common, context=context, attempts=MAX_ATTEMPTS)
    if lookup is None or not asks_owner_for_code(outcome):
        return outcome
    # The guard (2026-12-04): the question asks for code that may be in the repo.
    asked = _asked(outcome)
    try:
        found = await asyncio.to_thread(lookup, asked)
    except Exception:  # noqa: BLE001 - best-effort: the question then stands
        logger.warning("triage: code lookup failed", exc_info=True)
        found = ""
    if not found.strip():
        return outcome  # nothing it named exists here: the question stands
    record: dict[str, Any] = {
        "asked": _clean(asked, _QUESTION_MAX),
        "attached_chars": len(found),
        "first": outcome.verdict,
    }
    result.code_lookup = record
    feedback = (
        "You asked the owner for code that is in this repository. It is now under CODE, "
        "after what you saw before. Never ask the owner for code, definitions or files; read "
        "them. Decide again; ask the owner only if what is WANTED is still unclear."
    )
    code = "\n\n".join(p for p in ((context or "").strip(), found.strip()) if p)
    again = await _ask(**common, context=code, attempts=1, feedback=feedback)
    record["then"] = again.verdict
    if not asks_owner_for_code(again):
        return again
    # Still asking for code it was given: not a question for the owner.
    if bug:
        return _Verdict(
            UNVERIFIED,
            "triage kept asking for repository code it was given; a person decides",
        )
    return _Verdict(
        READY,
        "no acceptance criteria: triage asked only for repository code, which the agent reads",
    )


async def triage(
    *,
    instruction: str,
    workdir: Path,
    bug: bool,
    test_ctx: Mapping[str, Any],
    model: str,
    timeout: float,
    chat: ChatFn | None = None,
    run_tests: RunTestsFn | None = None,
    load: LoadFn | None = None,
    load_timeout: float | None = None,
    context: str | None = None,
    lookup: LookupFn | None = None,
) -> TriageResult:
    """Triage one task in its fresh worktree (at the base commit). Never raises.

    *context* is repository code for the first prompt; *lookup* finds the code a
    parking question asked for, which is attached for one more call (the guard).

    A reproduced bug leaves its test file in *workdir*; every other outcome removes it.
    The model is loaded first (*load*, within *load_timeout*; the real Ollama load when
    *chat* is the real one too), then each call has *timeout*.
    """
    started = time.monotonic()
    result = TriageResult(verdict=UNVERIFIED, kind="bug" if bug else "change", model=model)
    vram = vram_budget.check(model, where="triage")
    if not is_local_model(model):
        outcome = _Verdict(UNVERIFIED, f"refused: {model!r} is not a local model")
    elif not vram.allowed:
        # Over the local VRAM budget (services/llm/vram_budget.py): never loaded.
        outcome = _Verdict(UNVERIFIED, f"refused by the VRAM budget: {model}: {vram.reason}")
    else:
        outcome = await _decide(
            instruction=instruction,
            workdir=workdir,
            bug=bug,
            test_ctx=test_ctx,
            model=model,
            timeout=timeout,
            chat=chat or chat_local,
            run_tests=run_tests or _verify_acceptance_tests_pass,
            result=result,
            load=load or (load_local if chat is None else None),
            load_timeout=load_timeout,
            context=context,
            lookup=lookup,
        )
    result.verdict, result.reason = outcome.verdict, outcome.reason[:500]
    for key, value in outcome.extra.items():
        setattr(result, key, value)
    result.duration_ms = int((time.monotonic() - started) * 1000)
    return result

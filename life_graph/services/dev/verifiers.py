"""Verifier Chain — quality gates for agent task results.

11 built-in verifiers. Each returns (passed: bool, evidence: dict).
One-bounce rule: failed → re-dispatch once → second failure → needs_human.
"""

from __future__ import annotations

import asyncio
import importlib.util
import json
import logging
import os
import re
import shlex
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING

from life_graph.config import settings
from life_graph.core.redaction import SECRET_SHAPES
from life_graph.services.dev import risk_report, sandbox, sandbox_deps
from life_graph.services.dev.acceptance import is_js_test_ref, is_safe_test_ref

if TYPE_CHECKING:
    from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class VerifierResult:
    """Result from a single verifier check.

    Attributes:
        verifier: Name of the verifier that produced this result.
        passed: Whether the verification passed. Always ``False`` when
            ``inconclusive``, so existing ``all_passed``-style checks stay
            correct without knowing about the third state.
        evidence: Supporting data for the pass/fail decision.
        inconclusive: The check could not be performed at all — the tool it
            needs is not installed, or is a different tool than the project
            uses. This is NOT a pass and NOT a failure of the agent's work.

            Without this state each verifier had to squeeze "could not
            check" into a boolean and they disagreed: lint_clean_diff
            returned True (a missing linter silently satisfied the gate),
            while lint_clean and tests_pass returned False (indistinguishable
            from the agent genuinely breaking the build, and unfixable by the
            re-dispatch it triggered).
    """

    verifier: str
    passed: bool
    evidence: dict
    inconclusive: bool = False


#: Checks that run a project's tests: within one chain they run one after
#: another, never together (2026-12-01: load 33 while a chain's suite run,
#: five reruns and the mutants all ran at once; services/dev/sandbox_budget.py).
HEAVY_CHECKS = frozenset(
    {
        "tests_pass",
        "tests_reliable",
        "tests_catch_mutants",
        "diff_coverage",
        "tests_exercise_code",
        "acceptance_tests_pass",
        "app_e2e_pass",
        "ui_geometry",
        "tests_no_new_failures",
    }
)


class VerifierChain:
    """Registry of verifiers that validate agent output.

    Verifiers are functions that accept a workdir and task context
    and return (passed, evidence). The chain runs them in order
    and collects results.
    """

    def __init__(self) -> None:
        self._verifiers: dict[str, callable] = {}
        self._register_builtins()

    def register(self, name: str, func: callable) -> None:
        """Register a named verifier function.

        Args:
            name: Unique verifier name.
            func: Async callable(workdir, ctx) -> (bool, dict).
        """
        self._verifiers[name] = func

    async def run_chain(
        self, chain: list[str], workdir: Path, task_context: dict
    ) -> list[VerifierResult]:
        """Run specified verifiers concurrently (the :data:`HEAVY_CHECKS` one at
        a time). Returns results in chain order.

        Verifiers are independent, read-only checks against the same
        workdir — none reads another's output or depends on another having
        run first — so there is nothing to serialize on. ``asyncio.gather``
        preserves input order in its result list regardless of completion
        order, so a caller indexing ``results[i]`` against ``chain[i]``
        (several do) keeps working unchanged.

        This is a real wall-clock win for sandboxed checks (``services.
        sandbox``, real async subprocesses — several Docker containers
        genuinely run at once). A verifier using a blocking ``subprocess.
        run`` still occupies the event loop for its own duration either
        way, so on a non-sandboxed host this is no worse than the previous
        sequential behavior, not a regression.

        Args:
            chain: Verifier names to run (order preserved in the result).
            workdir: Working directory for file-based checks.
            task_context: Task metadata (output, allowed_files, etc.).

        Returns:
            List of VerifierResult, one per verifier in chain, same order.
        """

        async def _run_one(name: str) -> VerifierResult:
            verifier = self._verifiers.get(name)
            if not verifier:
                return VerifierResult(name, False, {"error": f"Unknown verifier: {name}"})
            try:
                passed, evidence = await verifier(workdir, task_context)
            except DiffUnavailableError as e:
                # Fail closed: a check that cannot see the diff has not passed.
                logger.warning("Verifier %s could not determine the diff", name, exc_info=True)
                return VerifierResult(
                    name,
                    False,
                    {
                        "error": f"could not determine the diff: {e}",
                        "hint": "The change was not checked. This is an environment "
                        "problem (git), not a fault in the change.",
                    },
                )
            except Exception as e:
                logger.warning("Verifier %s failed: %s", name, e, exc_info=True)
                return VerifierResult(name, False, {"error": str(e)})
            if passed is None:
                # Sentinel: the verifier could not run its tool. Kept as a
                # 2-tuple so third-party verifiers registered against the
                # documented (bool, dict) contract keep working unchanged.
                return VerifierResult(name, False, evidence, inconclusive=True)
            return VerifierResult(name, bool(passed), evidence)

        # The checks that run a test suite (the whole suite, five reruns, one
        # run per mutant) go one at a time; only the cheap ones overlap them.
        heavy_lock = asyncio.Lock()

        async def _run_scheduled(name: str) -> VerifierResult:
            if name not in HEAVY_CHECKS:
                return await _run_one(name)
            async with heavy_lock:
                return await _run_one(name)

        return list(await asyncio.gather(*(_run_scheduled(name) for name in chain)))

    def all_passed(self, results: list[VerifierResult]) -> bool:
        """Whether every verifier actually ran AND passed.

        An inconclusive check is not a pass: the gate did not happen.
        """
        return all(r.passed and not r.inconclusive for r in results)

    @staticmethod
    def inconclusive(results: list[VerifierResult]) -> list[VerifierResult]:
        """Checks that could not be performed. Re-dispatching cannot fix these."""
        return [r for r in results if r.inconclusive]

    @property
    def names(self) -> frozenset[str]:
        """Registered verifier names."""
        return frozenset(self._verifiers)

    def _register_builtins(self) -> None:
        """Register the built-in verifiers."""
        self.register("tests_pass", _verify_tests_pass)
        self.register("lint_clean", _verify_lint_clean)
        self.register("build_ok", _verify_build_ok)
        self.register("build_ok_diff", _verify_build_ok_diff)
        self.register("lint_clean_diff", _verify_lint_clean_diff)
        self.register("no_secrets_in_diff", _verify_no_secrets_in_diff)
        self.register("no_high_entropy_in_diff", _verify_no_high_entropy_in_diff)
        self.register("no_vulnerable_deps_in_diff", _verify_no_vulnerable_deps_in_diff)
        self.register("diff_within_scope", _verify_diff_within_scope)
        self.register("tests_exercise_code", _verify_tests_exercise_code)
        self.register("no_test_weakening", _verify_no_test_weakening)
        # Proof checks (services/dev/proof_checks.py), imported when they run.
        self.register("diff_coverage", _proof("diff_coverage"))
        self.register("tests_catch_mutants", _proof("tests_catch_mutants"))
        self.register("change_explained", _proof("change_explained"))
        self.register("types_clean_diff", _proof("types_clean_diff"))
        # Name, fixture and rerun gates (services/dev/resolve_checks.py, 2026-11-29).
        self.register("names_resolve", _resolve("names_resolve"))
        self.register("fixtures_resolve", _resolve("fixtures_resolve"))
        self.register("tests_reliable", _resolve("tests_reliable"))
        self.register("citations_present", _verify_citations_present)
        self.register("style_conforms", _verify_style_conforms)
        self.register("claims_evidenced", _verify_claims_evidenced)
        self.register("no_diff_in_plan", _verify_no_diff_in_plan)
        self.register("acceptance_tests_pass", _verify_acceptance_tests_pass)
        self.register("app_e2e_pass", _verify_app_e2e_pass)
        # Rendered-UI geometry and a11y (services/dev/ui_geometry.py, 2026-12-01).
        self.register("ui_geometry", _proof("verify", "ui_geometry"))
        # Project-script checks the skills benchmark grades with (services/skills/graders.py).
        self.register("check_contrast", _skill_grader("check_contrast"))
        self.register("check_label_in_name", _skill_grader("check_label_in_name"))
        self.register("tests_no_new_failures", _skill_grader("tests_no_new_failures"))
        # A project's design kit (services/design/contrast.py, 2026-12-03): its token
        # pairs meet WCAG AA, and no change adds a colour literal.
        self.register("token_contrast", _design_check("verify_token_contrast"))
        self.register("no_raw_colors", _design_check("verify_no_raw_colors"))
        # Quality gates, layer 1 (services/dev/quality/gates.py, 2026-12-04): only what a
        # change introduces fails; existing debt is report-only.
        for name in (
            "security_patterns_diff",
            "complexity_ratchet",
            "duplication_ratchet",
            "size_limits_diff",
            "architecture_rules_diff",
        ):
            self.register(name, _quality(name))


# ── 9 Built-in Verifiers ─────────────────────────────────────
# ── Toolchain resolution ─────────────────────────────────────
#
# A verifier must run the TARGET project's toolchain, not Life Graph's and
# not whatever the server process happens to have on PATH. Running the wrong
# interpreter is worse than running none: Life Graph's venv has pytest but
# not the project's dependencies, so every test would fail on ImportError and
# the agent would be blamed for it. When no suitable tool is found the
# verifier reports inconclusive rather than guessing.

_VENV_DIRS: tuple[str, ...] = (".venv", "venv", "env")
_BIN_DIRS: tuple[str, ...] = ("bin", "Scripts")


def host_execution_allowed() -> bool:
    """Whether a host-side check may run agent-controlled code.

    The worktree is the agent's: a ``.venv/bin/ruff`` (or ``python``, or
    ``pip-audit``) inside it is a program the agent wrote, and a test suite
    is code the agent wrote. With the verifier sandbox off, running either
    means running agent code on the host as this process's user, so it is
    refused unless ``verifier_allow_host_execution`` says the host is a
    disposable dev box. A fresh worktree has no venv of its own, so nothing
    legitimate is lost by not looking there.
    """
    return bool(getattr(settings, "verifier_allow_host_execution", False))


_HOST_EXECUTION_REFUSED = (
    "refused to run agent-written code on the host: verifier_sandbox is 'none' "
    "(set verifier_sandbox=docker, or verifier_allow_host_execution=true on a "
    "disposable dev box)"
)


def _project_tool(workdir: Path, tool: str) -> str | None:
    """Find *tool* in the project's own virtualenv (host execution allowed only), else on PATH."""
    if host_execution_allowed():
        for venv in _VENV_DIRS:
            for bindir in _BIN_DIRS:
                for name in (tool, f"{tool}.exe"):
                    candidate = workdir / venv / bindir / name
                    if candidate.is_file():
                        return str(candidate)
    return shutil.which(tool)


def _project_python(workdir: Path) -> str | None:
    """The interpreter the project's tests should run under."""
    if not host_execution_allowed():
        # Callers refuse before getting here; never hand back a worktree binary.
        return None
    for venv in _VENV_DIRS:
        for bindir, name in (("bin", "python"), ("Scripts", "python.exe")):
            candidate = workdir / venv / bindir / name
            if candidate.is_file():
                return str(candidate)
    # Deliberately NOT sys.executable: that is Life Graph's interpreter, which
    # carries none of the target project's dependencies.
    return shutil.which("python") or shutil.which("python3")


def _minimal_env() -> dict[str, str]:
    """The environment for a host-side tool: a PATH and a locale, nothing else.

    Never this process's own environment: it holds the API's keys and
    database URL, and nothing ruff or pip-audit needs is in it.
    """
    env = {"PATH": "/usr/local/bin:/usr/bin:/bin", "LANG": "C.UTF-8", "HOME": "/tmp"}
    for name in ("HTTPS_PROXY", "HTTP_PROXY", "NO_PROXY", "SSL_CERT_FILE"):
        if os.environ.get(name):
            env[name] = os.environ[name]
    return env


def _site_packages(venv: Path) -> list[Path]:
    """The venv's site-packages directories (read as data, never imported)."""
    return sorted(
        p
        for p in (*venv.glob("lib/python*/site-packages"), venv / "Lib" / "site-packages")
        if p.is_dir()
    )


async def mechanical_autofix(workdir: Path, ctx: dict) -> dict:
    """Best-effort ``ruff --fix`` + ``ruff format`` on files changed since HEAD.

    Called by the dispatcher right before the one-bounce rule would spend a
    real driver call re-dispatching a failure — a lint/format issue a
    formatter fixes for free shouldn't burn a frontier call.

    With the verifier sandbox on, the image's own ruff runs in the check-phase
    container (no network, read-only root) with the worktree mounted
    writable. Never the project venv's ``bin/ruff``: that venv is built from
    manifests the agent edited, so its binaries are the agent's, and running
    one on the host ran agent-chosen code with this process's environment
    (Stage 0 finding 2, 2026-11-25). With the sandbox off, a trusted host
    ruff runs (_project_tool), with a minimal environment.

    Best-effort throughout: any failure here (no ruff available, a syntax
    error ruff can't parse, a timeout, ...) is swallowed and reported in the
    returned dict rather than raised — this must never be the reason a task
    fails when it otherwise wouldn't have.
    """
    try:
        changed = _changed_python_files(workdir)
    except DiffUnavailableError as exc:
        logger.warning("mechanical_autofix skipped: %s", exc, exc_info=True)
        return {"ran": False, "note": f"could not determine the diff: {exc}"}
    if not changed:
        return {"ran": False, "note": "no changed .py files"}

    rel = [str(f.relative_to(workdir)) for f in changed]
    if ctx.get("autofix_only") is not None:  # a clash fix: only the clashing files and tests
        rel = [r for r in rel if r in set(ctx["autofix_only"])]
        if not rel:
            return {"ran": False, "note": "none of the changed files may be formatted"}
    ruff = "ruff (verifier image, sandboxed)"
    if sandbox.enabled():
        try:
            await sandbox.run(
                ["ruff", "check", "--no-cache", "--fix", "--fix-only", "--", *rel],
                workdir,
                timeout=60,
                writable=True,
            )
            await sandbox.run(
                ["ruff", "format", "--no-cache", "--", *rel], workdir, timeout=60, writable=True
            )
        except sandbox.SandboxUnavailableError as exc:
            return {"ran": False, "note": f"sandbox unavailable: {exc}"}
        except Exception as exc:
            return {"ran": True, "fixed": False, "error": str(exc)}
    else:
        host_ruff = _project_tool(workdir, "ruff")
        if host_ruff is None:
            return {"ran": False, "note": "ruff not available for this project"}
        ruff = host_ruff
        try:
            for argv in (
                [ruff, "check", "--fix", "--fix-only", "--", *rel],
                [ruff, "format", "--", *rel],
            ):
                subprocess.run(
                    argv,
                    capture_output=True,
                    text=True,
                    timeout=60,
                    cwd=str(workdir),
                    env=_minimal_env(),
                )
        except Exception as exc:
            return {"ran": True, "fixed": False, "error": str(exc)}
    return {"ran": True, "fixed": True, "candidates": rel, "tool": ruff}


def _missing_module(result: subprocess.CompletedProcess, module: str) -> bool:
    """Whether the run failed because *module* is not installed.

    ``python -m pytest`` exits 1 for "No module named pytest" — the same code
    as a genuine test failure. Read literally that made an uninstalled test
    runner look exactly like broken code.
    """
    blob = f"{result.stdout}\n{result.stderr}"
    return f"No module named {module}" in blob


# ── Sandboxed execution ──────────────────────────────────────
#
# With LIFE_GRAPH_VERIFIER_SANDBOX=docker the checks that execute anything run
# in a container (services/dev/sandbox.py). Inside it the toolchain is the
# project's cached venv, else the image's own — never a binary from the
# worktree: a fresh worktree has no .venv, so one found there was planted.

# The git queries below stay on the host (they only list files); a repo's
# config must not make them execute anything.
_HARDENED_GIT = ["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null"]


class DiffUnavailableError(RuntimeError):
    """What changed in a git worktree could not be determined.

    Raised instead of answering "nothing changed": a diff-scoped verifier
    given an empty list passes vacuously, so a git hiccup would pass a task.
    """


def in_git_worktree(workdir: Path) -> bool:
    """Whether *workdir* is inside a git repository (a ``.git`` dir or a
    worktree's ``.git`` file in it or a parent). Needs no git binary."""
    root = workdir.resolve()
    return any((p / ".git").exists() for p in (root, *root.parents))


def git_diff_query(workdir: Path, *args: str, timeout: int = 30) -> str:
    """stdout of a read-only git query in *workdir*; raises
    :class:`DiffUnavailableError` when git cannot run, times out or fails."""
    try:
        proc = subprocess.run(
            [*_HARDENED_GIT, *args],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=str(workdir),
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise DiffUnavailableError(
            f"git {args[0]} could not run: {type(exc).__name__}: {exc}"
        ) from exc
    if proc.returncode != 0:
        raise DiffUnavailableError(
            f"git {args[0]} exited {proc.returncode}: {(proc.stderr or '').strip()[-300:]}"
        )
    return proc.stdout


# git's well-known empty tree: what a repository with no commit yet diffs against.
_EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"


def diff_base(workdir: Path) -> str:
    """``HEAD``, or the empty tree in a repository with no commit yet (a new
    project before its first commit): there every file is new, which is what
    ``git diff HEAD`` failing silently used to amount to."""
    try:
        proc = subprocess.run(
            [*_HARDENED_GIT, "rev-parse", "--verify", "--quiet", "HEAD"],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=str(workdir),
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise DiffUnavailableError(
            f"git rev-parse could not run: {type(exc).__name__}: {exc}"
        ) from exc
    if proc.returncode == 0:
        return "HEAD"
    if proc.returncode == 1:  # --verify --quiet: HEAD does not resolve (unborn branch)
        return _EMPTY_TREE
    raise DiffUnavailableError(
        f"git rev-parse exited {proc.returncode}: {(proc.stderr or '').strip()[-300:]}"
    )


_DEFAULT_TEST_ARGV = [
    "python",
    "-m",
    "pytest",
    ".",
    "-q",
    "--tb=no",
    "-x",
    "-p",
    "no:cacheprovider",
]
_DEFAULT_TEST_TIMEOUT = 300
# A Node project's own `test` script (package.json) is "the tests".
_DEFAULT_NODE_TEST_ARGV = ["npm", "test", "--silent"]
# A Bun project: Bun's own test runner over the workspace.
_DEFAULT_BUN_TEST_ARGV = ["bun", "test"]


async def _bun_plan(workdir: Path, ctx: dict):
    """The Bun toolchain's mount plan (sandbox_deps.deps_mounts). Raises
    DepsUnavailableError -- a SandboxUnavailableError, so callers report it as
    inconclusive, never a pass."""
    plan = await sandbox_deps.deps_mounts(ctx, workdir)
    if plan is None:  # not on the bun toolchain: the caller checked, so never reached
        raise sandbox_deps.DepsUnavailableError("project is not on sandbox_toolchain=bun")
    return plan


async def _sandboxed_tests(workdir: Path, ctx: dict) -> tuple[bool | None, dict]:
    # The project registry may narrow what "the tests" are — a suite whose
    # integration tests need a database cannot pass in a network-less sandbox,
    # which made tests_pass unusable for such projects. Never read from the
    # worktree: the agent controls it.
    command = ctx.get("sandbox_test_command")
    timeout = int(ctx.get("sandbox_test_timeout") or _DEFAULT_TEST_TIMEOUT)
    if sandbox.jvm_toolchain(ctx):
        # Gradle's own arguments ("test", or "testDebugUnitTest"): the
        # sandbox runs Gradle from the cached distribution, offline.
        try:
            tasks = sandbox.gradle_tasks(command)
            home = await sandbox.prepare_gradle_env(
                workdir, ctx.get("sandbox_setup"), allow=ctx.get("sandbox_setup_allow")
            )
            result = await sandbox.run(tasks, workdir, gradle_home=home, timeout=timeout)
        except ValueError as exc:
            return None, {"note": f"sandbox_test_command does not parse: {exc}"}
        except sandbox.SandboxUnavailableError as exc:
            return None, {"note": str(exc), "sandbox": "docker", "toolchain": "jvm"}
        return result.returncode == 0, {
            "stdout": _gradle_evidence(result.stdout + result.stderr),
            "returncode": result.returncode,
            "sandbox": "docker",
            "command": ["gradle", *tasks],
        }
    node = sandbox.node_toolchain(ctx)
    bun = sandbox.bun_toolchain(ctx)
    default = (
        _DEFAULT_BUN_TEST_ARGV if bun else _DEFAULT_NODE_TEST_ARGV if node else _DEFAULT_TEST_ARGV
    )
    try:
        argv = shlex.split(command) if command else default
    except ValueError as exc:
        return None, {"note": f"sandbox_test_command does not parse: {exc}"}
    if not argv:
        argv = default
    try:
        if bun:
            plan = await _bun_plan(workdir, ctx)
            result = await sandbox.run(argv, workdir, deps=plan, timeout=timeout)
        elif node:
            deps = await sandbox.prepare_node_env(
                workdir, ctx.get("sandbox_setup"), allow=ctx.get("sandbox_setup_allow")
            )
            result = await sandbox.run(argv, workdir, node_deps=deps, timeout=timeout)
        else:
            venv = await sandbox.prepare_env(
                workdir, ctx.get("sandbox_setup"), allow=ctx.get("sandbox_setup_allow")
            )
            result = await sandbox.run(argv, workdir, venv=venv, timeout=timeout)
    except sandbox.SandboxUnavailableError as exc:
        return None, {"note": str(exc), "sandbox": "docker", "command": argv}
    if not (node or bun) and _missing_module(result, "pytest"):
        return None, {"note": "pytest is not installed in the project environment"}
    # `bun test` reports on stderr; its last lines are the failures and the counts.
    output = f"{result.stdout}\n{result.stderr}" if bun else result.stdout
    return result.returncode == 0, {
        "stdout": _test_evidence(output) if not bun else output[-1500:],
        "returncode": result.returncode,
        "sandbox": "docker",
        "command": argv,
    }


def _gradle_evidence(output: str, limit: int = 2500) -> str:
    """Why a Gradle build failed: compiler errors ("e: file.kt:12:5 ...") and
    failed tests ("FooTest > bar FAILED" with the assertion under it), then
    Gradle's own "What went wrong" — not the last lines, which are the
    "BUILD FAILED" footer and help text."""
    lines = output.splitlines()
    keep: list[str] = []
    for i, line in enumerate(lines):
        if line.startswith("e: "):
            keep.append(line)
        elif " FAILED" in line:
            keep += lines[i : i + 4]  # the test, then its assertion
    wrong = output.find("* What went wrong:")
    if wrong >= 0:
        end = output.find("* Try:", wrong)
        keep.append(output[wrong : end if end >= 0 else None].strip())
    text = "\n".join(dict.fromkeys(keep)) if keep else output[-800:]
    return text if len(text) <= limit else text[:limit] + "\n…"


def _ruff_issues(stdout: str, limit: int = 2000) -> str:
    """Every finding, from the top. The last 500 characters of ruff's full
    output held one finding and "Found 4 errors": the agent fixed that one
    and bounced on the rest (task 6f442de2, 2026-10-16)."""
    if len(stdout) <= limit:
        return stdout
    cut = stdout.rfind("\n", 0, limit)
    head = stdout[: cut if cut > 0 else limit]
    return f"{head}\n… ({stdout.count(chr(10)) - head.count(chr(10))} more lines)"


def _test_evidence(stdout: str, limit: int = 2000) -> str:
    """Why the tests failed, not only which. The last 500 characters of a
    pytest run are its warnings and the FAILED names; the agent rewrote its
    test twice without seeing the assertion (task 71046102, 2026-10-16). Keep
    the FAILURES/ERRORS section from the top, without the warnings summary,
    and the final summary line."""
    starts = [i for i in (stdout.find("= FAILURES ="), stdout.find("= ERRORS =")) if i >= 0]
    if not starts:
        return stdout[-500:]
    section = stdout[stdout.rfind("\n", 0, min(starts)) + 1 :]
    w = section.find(" warnings summary ")
    if w >= 0:
        docs = section.find("-- Docs:", w)
        cut = section.rfind("\n", 0, w)
        rest = section[section.find("\n", docs) + 1 :] if docs >= 0 else ""
        section = section[: cut + 1 if cut >= 0 else 0] + rest
    lines = section.rstrip("\n").split("\n")
    summary = lines[-1] if lines else ""
    if len(section) > limit:
        head = section[: limit - len(summary) - 4]
        section = head[: head.rfind("\n") + 1] + "…\n" + summary
    return section


async def _sandboxed_ruff(workdir: Path, args: list[str]) -> tuple[bool | None, dict]:
    if args[0] == "check":
        # One line per finding, so all of them fit in the evidence.
        args = [args[0], "--output-format=concise", *args[1:]]
    try:
        # --no-cache right after the subcommand: anything after "--" is a path.
        result = await sandbox.run(["ruff", args[0], "--no-cache", *args[1:]], workdir, timeout=120)
    except sandbox.SandboxUnavailableError as exc:
        return None, {"note": str(exc), "sandbox": "docker"}
    return result.returncode == 0, {
        "issues": _ruff_issues(result.stdout),
        "returncode": result.returncode,
        "sandbox": "docker",
    }


async def _verify_tests_pass(workdir: Path, ctx: dict) -> tuple[bool | None, dict]:
    """Run the project's test suite. Inconclusive if it has no runner."""
    if sandbox.enabled():
        return await _sandboxed_tests(workdir, ctx)
    if not host_execution_allowed():
        return None, {"note": _HOST_EXECUTION_REFUSED}
    python = _project_python(workdir)
    if python is None:
        return None, {"note": "no Python interpreter found for this project"}
    try:
        # In a thread: a 120s suite on the event loop stalled the whole API.
        result = await asyncio.to_thread(
            subprocess.run,
            [python, "-m", "pytest", str(workdir), "-q", "--tb=line", "-x"],
            capture_output=True,
            text=True,
            timeout=120,
            cwd=str(workdir),
        )
    except FileNotFoundError:
        return None, {"note": f"interpreter {python!r} disappeared before it could run"}
    except Exception as e:
        return False, {"error": str(e)}

    if _missing_module(result, "pytest"):
        # Not a test failure: this project's environment has no test runner.
        return None, {
            "note": "pytest is not installed in the project environment",
            "python": python,
        }
    passed = result.returncode == 0
    return passed, {
        "stdout": _test_evidence(result.stdout),
        "returncode": result.returncode,
        "python": python,
    }


async def _verify_acceptance_tests_pass(workdir: Path, ctx: dict) -> tuple[bool | None, dict]:
    """Run exactly the tests bound to this task's acceptance criteria.

    The plan's spec binds each AC-n to a pytest path/node id, and the task
    that cites a criterion is told to write or update that test. A bound test
    that doesn't exist is a FAILURE, not inconclusive -- the task was supposed
    to create it. Only a missing runner (no pytest / no interpreter) is
    inconclusive, same as tests_pass.
    """
    refs = list(ctx.get("acceptance_tests") or [])
    if not refs:
        return True, {"note": "no acceptance tests bound to this task"}
    # Re-checked here, not just at plan time: these are agent-authored and
    # become pytest arguments.
    unsafe = [r for r in refs if not is_safe_test_ref(r)]
    if unsafe:
        return False, {"error": "unsafe test reference(s)", "refs": unsafe}
    missing = [r for r in refs if not (workdir / r.split("::", 1)[0]).is_file()]
    if missing:
        return False, {"missing": missing, "note": "bound test file(s) were never written"}
    if any(is_js_test_ref(r) for r in refs):
        return await _js_acceptance_tests(workdir, ctx, refs)

    args = ["-m", "pytest", "-q", "--tb=short", "-p", "no:cacheprovider", *refs]
    if sandbox.enabled():
        try:
            venv = await sandbox.prepare_env(
                workdir, ctx.get("sandbox_setup"), allow=ctx.get("sandbox_setup_allow")
            )
            timeout = int(ctx.get("sandbox_test_timeout") or _DEFAULT_TEST_TIMEOUT)
            result = await sandbox.run(["python", *args], workdir, venv=venv, timeout=timeout)
        except sandbox.SandboxUnavailableError as exc:
            return None, {"note": str(exc), "sandbox": "docker"}
    else:
        if not host_execution_allowed():
            return None, {"note": _HOST_EXECUTION_REFUSED}
        python = _project_python(workdir)
        if python is None:
            return None, {"note": "no Python interpreter found for this project"}
        try:
            result = await asyncio.to_thread(
                subprocess.run,
                [python, *args],
                capture_output=True,
                text=True,
                timeout=_DEFAULT_TEST_TIMEOUT,
                cwd=str(workdir),
            )
        except FileNotFoundError:
            return None, {"note": f"interpreter {python!r} disappeared before it could run"}

    if _missing_module(result, "pytest"):
        return None, {"note": "pytest is not installed in the project environment"}
    # 0 = passed. 4 (a node id that doesn't exist) and 5 (nothing collected)
    # both mean a bound test isn't really there -- a failure, not a pass.
    return result.returncode == 0, {
        "tests": refs,
        "returncode": result.returncode,
        "stdout": _test_evidence(result.stdout),
    }


_JS_RUNNERS = {
    # One file, optionally narrowed to one test by (regex-escaped) name.
    "vitest": lambda file, name: [
        "vitest",
        "run",
        file,
        *(["-t", re.escape(name)] if name else []),
    ],
    "jest": lambda file, name: ["jest", "--ci", file, *(["-t", re.escape(name)] if name else [])],
    # "./" makes Bun treat it as a path, not a substring filter over every file.
    "bun": lambda file, name: [
        "bun",
        "test",
        f"./{file}",
        *(["-t", re.escape(name)] if name else []),
    ],
}


async def _js_acceptance_tests(
    workdir: Path, ctx: dict, refs: list[str]
) -> tuple[bool | None, dict]:
    """Bound JS/TS tests, one runner invocation each, in the Node sandbox.

    Inconclusive (not failed) without the sandbox or the Node toolchain: on
    the host there is no isolated way to install and run the project's code.
    """
    if not sandbox.enabled():
        return None, {"note": "JS acceptance tests run only in the docker sandbox"}
    bun = sandbox.bun_toolchain(ctx)
    if not (sandbox.node_toolchain(ctx) or bun):
        return None, {
            "note": "JS test refs, but the project is not on sandbox_toolchain=node or bun"
        }
    runner = (ctx.get("sandbox_js_test_runner") or ("bun" if bun else "vitest")).strip().lower()
    if runner not in _JS_RUNNERS:
        return None, {"note": f"unknown sandbox_js_test_runner {runner!r}"}
    timeout = int(ctx.get("sandbox_test_timeout") or _DEFAULT_TEST_TIMEOUT)
    plan, node_deps = None, None
    try:
        if bun:
            plan = await _bun_plan(workdir, ctx)
        else:
            node_deps = await sandbox.prepare_node_env(
                workdir, ctx.get("sandbox_setup"), allow=ctx.get("sandbox_setup_allow")
            )
    except sandbox.SandboxUnavailableError as exc:
        return None, {"note": str(exc), "sandbox": "docker"}
    runs = []
    for ref in refs:
        file, _, name = ref.partition("::")
        try:
            result = await sandbox.run(
                _JS_RUNNERS[runner](file, name or None),
                workdir,
                node_deps=node_deps,
                deps=plan,
                timeout=timeout,
            )
        except sandbox.SandboxUnavailableError as exc:
            return None, {"note": str(exc), "sandbox": "docker"}
        out = f"{result.stdout}\n{result.stderr}"
        # vitest/jest exit 0 when -t matched nothing (every test "skipped"); a
        # bound test that does not exist must fail, as pytest's exit 5 does.
        # So require at least one test to have actually passed: vitest prints
        # "Tests  1 passed | 2 skipped (3)", jest "Tests: 1 passed, 2 skipped",
        # bun " 1 pass" on a line of its own.
        ran = re.search(r"Tests:?\s+(\d+) passed", out) or re.search(
            r"^\s*(\d+) pass\s*$", out, re.M
        )
        matched = not name or bool(ran and int(ran.group(1)) > 0)
        runs.append(
            {
                "test": ref,
                "returncode": result.returncode,
                "passed": result.returncode == 0 and matched,
                "stdout": out[-400:],
            }
        )
    return all(r["passed"] for r in runs), {"tests": refs, "runner": runner, "runs": runs}


_E2E_DEFAULT_TIMEOUT = 300


async def _verify_app_e2e_pass(workdir: Path, ctx: dict) -> tuple[bool | None, dict]:
    """Start the app inside the sandbox and run its end-to-end checks against it.

    Reads three settings from the project registry, never from the worktree
    (the agent controls it):
    - ``sandbox_start_command`` starts the app (e.g. ``npm start``);
    - ``sandbox_app_port`` is the port it listens on;
    - ``sandbox_e2e_command`` drives it (Playwright, or plain HTTP checks).

    Server and checks share one container, so the sandbox keeps its
    no-network rule: they talk over the container's own loopback.
    Inconclusive when not configured or when the sandbox is off.
    """
    start, e2e = ctx.get("sandbox_start_command"), ctx.get("sandbox_e2e_command")
    if not (start and e2e):
        return None, {"note": "no sandbox_start_command / sandbox_e2e_command for this project"}
    if not sandbox.enabled():
        return None, {"note": "end-to-end checks run only in the docker sandbox"}
    try:
        port = int(ctx.get("sandbox_app_port") or 3000)
    except (TypeError, ValueError):
        return None, {"note": "sandbox_app_port is not a number"}
    if not 1 <= port <= 65535:
        return None, {"note": "sandbox_app_port is out of range"}
    timeout = int(ctx.get("sandbox_e2e_timeout") or _E2E_DEFAULT_TIMEOUT)
    # start/e2e are registry strings set by the project's owner, the same
    # trust level as sandbox_test_command; they run inside the sandbox only.
    script = (
        f"export PORT={port}\n"
        f"({start}) >/tmp/app.log 2>&1 &\napp=$!\n"
        "up=0\nfor i in $(seq 1 60); do\n"
        f"  if (echo > /dev/tcp/127.0.0.1/{port}) 2>/dev/null; then up=1; break; fi\n"
        "  kill -0 $app 2>/dev/null || break\n  sleep 1\ndone\n"
        'if [ "$up" != 1 ]; then echo "APP_DID_NOT_START"; tail -n 40 /tmp/app.log; exit 97; fi\n'
        f"({e2e})\nrc=$?\n"
        'kill $app 2>/dev/null; [ "$rc" = 0 ] || tail -n 40 /tmp/app.log\nexit $rc\n'
    )
    try:
        if sandbox.bun_toolchain(ctx):
            plan = await _bun_plan(workdir, ctx)
            result = await sandbox.run(["bash", "-c", script], workdir, deps=plan, timeout=timeout)
        elif sandbox.node_toolchain(ctx):
            deps = await sandbox.prepare_node_env(
                workdir, ctx.get("sandbox_setup"), allow=ctx.get("sandbox_setup_allow")
            )
            result = await sandbox.run(
                ["bash", "-c", script], workdir, node_deps=deps, timeout=timeout
            )
        else:
            venv = await sandbox.prepare_env(
                workdir, ctx.get("sandbox_setup"), allow=ctx.get("sandbox_setup_allow")
            )
            result = await sandbox.run(["bash", "-c", script], workdir, venv=venv, timeout=timeout)
    except sandbox.SandboxUnavailableError as exc:
        return None, {"note": str(exc), "sandbox": "docker"}
    started = "APP_DID_NOT_START" not in result.stdout
    return result.returncode == 0, {
        "returncode": result.returncode,
        "app_started": started,
        "port": port,
        "stdout": f"{result.stdout}\n{result.stderr}"[-800:],
        "sandbox": "docker",
    }


async def _verify_lint_clean(workdir: Path, ctx: dict) -> tuple[bool | None, dict]:
    """Run ruff over the project. Inconclusive if ruff is not available."""
    if sandbox.enabled():
        return await _sandboxed_ruff(workdir, ["check", ".", "--no-fix"])
    ruff = _project_tool(workdir, "ruff")
    if ruff is None:
        return None, {"note": "ruff not available for this project"}
    try:
        result = subprocess.run(
            [ruff, "check", str(workdir), "--no-fix"],
            capture_output=True,
            text=True,
            timeout=60,
            cwd=str(workdir),
        )
    except FileNotFoundError:
        return None, {"note": f"ruff at {ruff!r} disappeared before it could run"}
    except Exception as e:
        return False, {"error": str(e)}
    passed = result.returncode == 0
    return passed, {"issues": result.stdout[-500:], "returncode": result.returncode, "ruff": ruff}


def _syntax_error(py_file: Path) -> str | None:
    """A file's syntax error, or None. Compiled in memory: py_compile wrote a
    __pycache__/*.pyc into the agent's worktree, which then landed on the task
    branch (seen in the Stage 4 end-to-end run, 2026-11-18)."""
    try:
        compile(py_file.read_bytes(), str(py_file), "exec", dont_inherit=True)
    except (SyntaxError, ValueError) as e:
        return f"{py_file}: {e}"
    except OSError as e:
        return f"{py_file}: unreadable ({e})"
    return None


async def _verify_build_ok(workdir: Path, ctx: dict) -> tuple[bool, dict]:
    """Check Python syntax by compiling all .py files (in memory)."""
    errors = [e for e in (_syntax_error(f) for f in workdir.rglob("*.py")) if e]
    passed = len(errors) == 0
    return passed, {"errors": errors[:10]}


def failed_checks(results: list[VerifierResult]) -> list[VerifierResult]:
    """Checks that ran and failed. These outrank inconclusive ones: the work is known bad."""
    return [r for r in results if not r.passed and not r.inconclusive]


def _changed_files(workdir: Path) -> list[Path]:
    """Files changed since HEAD (tracked modifications) UNION untracked new
    files (``git ls-files --others``), resolved under ``workdir``.

    Empty for a directory that is not inside a git repository at all (the
    scratch-temp-dir fallback): there is no diff, and nothing there can land.
    Inside a repository a git failure (git missing, a timeout, a non-zero
    exit) raises :class:`DiffUnavailableError` -- it used to return an empty
    list, which made every diff-scoped verifier pass on a change it never
    looked at. :class:`VerifierChain` turns the error into a failed result.

    Both tracked modifications AND new untracked files must be included —
    a change that only ADDS a file (no modification to any existing tracked
    file) would otherwise be invisible to ``git diff --name-only HEAD``,
    which reports NOTHING for untracked files, making build_ok_diff /
    lint_clean_diff pass vacuously on exactly the kind of change they exist
    to verify. Nothing in the agent-tool pipeline stages files (there is no
    git-add tool, and LocalDriver never stages), so "new file" is the normal
    case, not an edge case.
    """
    if not in_git_worktree(workdir):
        return []
    base = diff_base(workdir)
    changed_names = set(git_diff_query(workdir, "diff", "--name-only", base).splitlines())
    changed_names.update(
        git_diff_query(workdir, "ls-files", "--others", "--exclude-standard").splitlines()
    )
    return [
        workdir / f for f in {n.strip() for n in changed_names} if f and (workdir / f).is_file()
    ]


def _changed_python_files(workdir: Path) -> list[Path]:
    """:func:`_changed_files`, filtered to ``*.py``."""
    return [f for f in _changed_files(workdir) if f.suffix == ".py"]


async def _verify_no_diff_in_plan(workdir: Path, ctx: dict) -> tuple[bool, dict]:
    """A plan dispatch must only write a spec — no file changes at all.

    Not inconclusive: a driver that edits files when told only to plan is a
    real correctness problem (it didn't follow the instruction), so this
    bounces once with the touched files named, then escalates — the same
    one-bounce rule as any other failure, not the "tool unavailable" path.
    """
    changed = _changed_files(workdir)
    if changed:
        return False, {"touched": [str(f.relative_to(workdir)) for f in changed]}
    return True, {}


async def _verify_build_ok_diff(workdir: Path, ctx: dict) -> tuple[bool, dict]:
    """Like build_ok, but only compiles files changed since HEAD."""
    changed = _changed_python_files(workdir)
    errors = [e for e in (_syntax_error(f) for f in changed) if e]
    passed = len(errors) == 0
    return passed, {"errors": errors[:10], "checked": len(changed)}


_MAX_SCANNED_FILE_BYTES = 2_000_000

# High-confidence secret patterns only — no generic "long base64 string" or
# entropy heuristics, which false-positive constantly on hashes, minified
# assets and test fixtures. Each pattern here is a real credential format
# that has no other legitimate reason to appear in a diff. Named so the
# evidence can say *what* matched without ever echoing the matched text.
#
# The patterns are the high-confidence subset of the canonical list in
# core/redaction.py (audit H1: one list, not three drifting copies). The
# generic ``sk-`` and JWT shapes are left out on purpose. Evidence keeps the
# names this gate has always reported.
_EVIDENCE_NAMES = {
    "aws_key": "aws_access_key_id",
    "pem": "private_key_block",
    "anthropic_key": "anthropic_api_key",
    "openai_project_key": "openai_api_key",
    "google_key": "google_api_key",
}
_SECRET_RE: list[tuple[str, re.Pattern[str]]] = [
    (_EVIDENCE_NAMES.get(s.kind, s.kind), s.pattern) for s in SECRET_SHAPES if s.high_confidence
]

# AWS's own documented placeholder, used in nearly every S3/IAM tutorial and
# copied into countless test fixtures. It matches aws_access_key_id but is
# not a credential — the one deliberate exception to "no allowlisting"
# elsewhere in this file, because the false-positive rate without it would
# train people to approve past this check rather than read it.
_AWS_EXAMPLE_KEY = "AKIAIOSFODNN7EXAMPLE"


async def _verify_no_secrets_in_diff(workdir: Path, ctx: dict) -> tuple[bool, dict]:
    """Refuse to land a change whose diff contains something that looks
    like a real credential.

    Pure regex over each changed file's current content — no subprocess, no
    sandbox, so it runs identically whether sandboxing is on or not and adds
    no meaningful latency. High-confidence patterns only (see
    :data:`_SECRET_RE`); this catches an agent that echoed a live key
    into a config file or committed a staged credentials file, not every
    possible secret shape.

    Evidence never includes the matched text itself, only the file, line
    number, and which pattern matched — a false positive is diagnosable
    without the report becoming a second place the secret now lives.
    """
    findings: list[dict] = []
    changed = _changed_files(workdir)
    for path in changed:
        try:
            if path.stat().st_size > _MAX_SCANNED_FILE_BYTES:
                continue
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue  # binary or unreadable — nothing here to regex over
        rel = str(path.relative_to(workdir))
        for lineno, line in enumerate(text.splitlines(), start=1):
            if _AWS_EXAMPLE_KEY in line:
                continue
            for name, pattern in _SECRET_RE:
                if pattern.search(line):
                    findings.append({"file": rel, "line": lineno, "pattern": name})
    evidence: dict = {"findings": findings[:20], "checked": len(changed)}
    # Second layer: gitleaks' rule set on the added lines (services/dev/quality/gates.py).
    # Skipped without the verifier sandbox; inconclusive when it cannot run there.
    from life_graph.services.dev.quality import gates

    leaks_passed, leaks = await gates.gitleaks_layer(workdir, ctx)
    if leaks.get("findings") or leaks_passed is not True or leaks.get("report_only"):
        evidence["gitleaks"] = leaks
    if leaks_passed is False:
        evidence["findings"] = [*findings[:20], *leaks.get("findings", [])]
        evidence["hint"] = (
            "Remove the secret: read it from the environment or a secret store. Test data "
            "that only looks like a key belongs in a tests/ or fixtures/ file."
        )
    return _both(not findings, leaks_passed), evidence


async def _verify_no_high_entropy_in_diff(workdir: Path, ctx: dict) -> tuple[bool, dict]:
    """Refuse a change whose ADDED lines hold a random-looking string no known
    pattern names: a key, a token, a password (docs/specs/agent-drivers.md,
    "Autonomy policy").

    Opt-in (a project's ``required_checks`` or a persona's chain), unlike
    ``no_secrets_in_diff``: entropy has false positives that a pattern list
    does not. Only ``block`` findings of services/dev/risk_report.py fail it
    (tests/fixtures, digests and pure hex are warnings there). Added lines
    only -- tracked changes from ``git diff``, untracked files whole -- so a
    string that was already in the file is not the change's fault. Evidence
    names file, line and shape, never the value.
    """
    if not in_git_worktree(workdir):
        return True, {"note": "not a git worktree: nothing to scan"}
    base = diff_base(workdir)
    diff = git_diff_query(workdir, "diff", "--no-color", "--no-ext-diff", "--no-textconv", base)
    added = {path: info["added"] for path, info in risk_report.parse_unified_diff(diff).items()}
    for rel in git_diff_query(workdir, "ls-files", "--others", "--exclude-standard").splitlines():
        rel = rel.strip()
        path = workdir / rel
        try:
            if not rel or not path.is_file() or path.stat().st_size > _MAX_SCANNED_FILE_BYTES:
                continue
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        added[rel] = list(enumerate(text.splitlines(), start=1))
    findings: list[dict] = []
    for rel, lines in added.items():
        if risk_report.skipped_path(rel):
            continue
        for lineno, line in lines:
            findings.extend(
                f for f in risk_report.scan_line(rel, lineno, line) if f["severity"] == "block"
            )
    evidence: dict = {"findings": findings[:20], "checked": len(added)}
    if findings:
        evidence["hint"] = (
            "These lines hold what looks like a credential. Read it from the environment "
            "or a secret store instead; if it is not a secret (test data), move it to a "
            "tests/ or fixtures/ file."
        )
    return not findings, evidence


_DEPENDENCY_MANIFESTS = frozenset(
    {
        "requirements.txt",
        "requirements-dev.txt",
        "requirements-test.txt",
        "pyproject.toml",
        "uv.lock",
        "poetry.lock",
        "Pipfile",
        "Pipfile.lock",
        "setup.py",
        "setup.cfg",
    }
)


async def _verify_no_vulnerable_deps_in_diff(workdir: Path, ctx: dict) -> tuple[bool | None, dict]:
    """Refuse a change that adds a dependency with a known vulnerability or a
    licence outside the project's allow list.

    Two layers: pip-audit for Python manifests (:func:`_pip_audit_layer`) and
    osv-scanner for every ecosystem's manifests and lockfiles, which also checks
    licences and judges only what the change added (services/dev/quality/gates.py,
    ``osv_layer``; skipped without the verifier sandbox).
    """
    passed, evidence = await _pip_audit_layer(workdir, ctx)
    from life_graph.services.dev.quality import gates

    osv_passed, osv = await gates.osv_layer(workdir, ctx)
    if osv_passed is True and "note" in osv:
        return passed, evidence  # the layer had nothing to do
    evidence = {**evidence, "osv": osv}
    if osv_passed is False:
        evidence["findings"] = osv.get("findings", [])
        evidence["hint"] = (
            "Pick a version without the vulnerability, or a dependency under an allowed "
            "licence; do not add the package to an ignore list."
        )
    return _both(passed, osv_passed), evidence


async def _pip_audit_layer(workdir: Path, ctx: dict) -> tuple[bool | None, dict]:
    """Refuse to land a change that adds a dependency with a known CVE.

    Skipped entirely (a real pass, not inconclusive) unless the diff touches
    a dependency manifest — most tasks never do, and an audit costs a real
    network round-trip that isn't worth paying otherwise.

    Runs on the host, never inside the check-phase sandbox: unlike every
    other verifier here, this one needs outbound network access (the PyPI
    vulnerability service), which the sandbox denies by design. It is Life
    Graph's own pip-audit (``python -m pip_audit`` under this interpreter)
    pointed at the project venv's site-packages with ``--path``: it reads the
    installed packages' metadata files and runs nothing from that venv. The
    venv is built from manifests the agent edited, so its ``bin/pip-audit``
    and its interpreter (with any ``.pth`` file a package ships) are the
    agent's code, and running them on the host is what this must never do
    (Stage 0 finding 2, 2026-11-25). The environment is minimal.
    """
    changed_names = {f.name for f in _changed_files(workdir)}
    touched = sorted(_DEPENDENCY_MANIFESTS & changed_names)
    if not touched:
        return True, {"note": "no dependency manifest changed", "touched": []}

    venv: Path | None = None
    if sandbox.enabled():
        try:
            venv = await sandbox.prepare_env(
                workdir, ctx.get("sandbox_setup"), allow=ctx.get("sandbox_setup_allow")
            )
        except sandbox.SandboxUnavailableError:
            venv = None
    else:
        # Deliberately NOT _project_tool's shutil.which(tool) last resort
        # here. ruff/pytest take an explicit target path, so even a
        # "wrong" ambient binary still operates on the right directory;
        # pip-audit with no arguments audits whatever Python environment
        # IT is bound to, with no target argument to correct that. Found
        # live: this API server's own venv happened to have pip-audit
        # installed and was first on PATH, so the shutil.which fallback
        # quietly audited life-graph's own dependencies while claiming to
        # have checked a completely different project's — a false pass
        # that is worse than the inconclusive result it was standing in
        # for. Only a venv actually inside this project's own workdir can
        # be trusted to be *this* project's environment -- and that venv is
        # inside the agent's worktree, so it runs only with host execution on.
        for venv_dir in _VENV_DIRS if host_execution_allowed() else ():
            if (workdir / venv_dir).is_dir():
                venv = workdir / venv_dir
                break

    site_packages = _site_packages(venv) if venv is not None else []
    if not site_packages or importlib.util.find_spec("pip_audit") is None:
        logger.warning("no_vulnerable_deps_in_diff: pip-audit not available — check not performed")
        return None, {"note": "pip-audit not available for this project", "touched": touched}

    argv = [sys.executable, "-m", "pip_audit", "--format", "json", "--progress-spinner", "off"]
    for path in site_packages:
        argv += ["--path", str(path)]
    try:
        result = subprocess.run(
            argv,
            capture_output=True,
            text=True,
            timeout=120,
            env=_minimal_env(),
        )
    except FileNotFoundError:
        return None, {"note": "pip-audit disappeared before it could run", "touched": touched}
    except subprocess.TimeoutExpired:
        return None, {
            "note": "pip-audit timed out (needs network, not sandboxed)",
            "touched": touched,
        }

    if result.returncode not in (0, 1):
        # 0: no vulnerabilities. 1: vulnerabilities found. Anything else is
        # pip-audit itself failing (bad env, no network, ...) — not a
        # verdict on the dependencies.
        return None, {
            "note": f"pip-audit could not run: {result.stderr[-300:]}",
            "touched": touched,
        }

    try:
        report = json.loads(result.stdout or "{}")
    except json.JSONDecodeError:
        return None, {"note": "pip-audit produced unparseable output", "touched": touched}

    vulns = [
        {"package": dep.get("name"), "version": dep.get("version"), "id": v.get("id")}
        for dep in report.get("dependencies") or []
        for v in dep.get("vulns") or []
    ]
    return not vulns, {"touched": touched, "vulnerabilities": vulns[:20]}


async def _verify_lint_clean_diff(workdir: Path, ctx: dict) -> tuple[bool | None, dict]:
    """Like lint_clean, but only lints files changed since HEAD."""
    changed = _changed_python_files(workdir)
    if not changed:
        return True, {"note": "No changed .py files"}

    if sandbox.enabled():
        rel = [str(f.relative_to(workdir)) for f in changed]
        return await _sandboxed_ruff(workdir, ["check", "--no-fix", "--", *rel])

    ruff = _project_tool(workdir, "ruff")
    if ruff is None:
        # A missing linter is not a lint failure — but it is not a pass
        # either. This used to return True, so on any host without ruff (the
        # production image installs no dev tooling) the lint gate silently
        # reported success on every dispatch while checking nothing.
        logger.warning("lint_clean_diff: ruff not available — check not performed")
        return None, {"note": "ruff not available for this project"}
    try:
        result = subprocess.run(
            [ruff, "check", "--no-fix", "--output-format=concise", *[str(f) for f in changed]],
            capture_output=True,
            text=True,
            timeout=60,
            cwd=str(workdir),
        )
    except FileNotFoundError:
        return None, {"note": f"ruff at {ruff!r} disappeared before it could run"}
    except Exception as e:
        return False, {"error": str(e)}
    passed = result.returncode == 0
    return passed, {
        "issues": _ruff_issues(result.stdout),
        "returncode": result.returncode,
        "ruff": ruff,
    }


def _local_modules(workdir: Path) -> set[str]:
    """Top-level importable names defined by the project itself."""
    names = set()
    for entry in workdir.iterdir():
        if entry.name in ("tests", "test") or entry.name.startswith("."):
            continue
        if entry.is_dir() and (entry / "__init__.py").is_file():
            names.add(entry.name)
        elif entry.suffix == ".py" and entry.name not in ("setup.py", "conftest.py"):
            names.add(entry.stem)
    return names


# Calls that only ask whether something is a function: passing the code under
# test to one of these does not exercise it. Deliberately narrow: isinstance()
# and hasattr() on a config value or an enum are real tests (0 of the existing
# test files trip this list; with isinstance/hasattr in it, 2 did).
_PROBE_CALLS = frozenset({"callable", "iscoroutinefunction", "isfunction", "ismethod", "signature"})


def _call_name(func) -> str | None:
    """``callable`` for ``callable(x)``, ``iscoroutinefunction`` for
    ``inspect.iscoroutinefunction(x)``; None for anything else."""
    import ast

    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return None


def _test_smells(source: str, local: set[str]) -> list[str]:
    """Why a test file does not exercise the code, or ``[]``."""
    import ast

    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []  # build_ok_diff reports it
    smells = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            literals = [a.value for a in node.args if isinstance(a, ast.Constant)]
            if isinstance(node.func, ast.Name) and node.func.id == "open":
                target = literals[0] if literals else None
            elif isinstance(node.func, ast.Attribute) and node.func.attr in (
                "read_text",
                "read_bytes",
                "open",
            ):
                inner = node.func.value
                target = (
                    inner.args[0].value
                    if isinstance(inner, ast.Call)
                    and inner.args
                    and isinstance(inner.args[0], ast.Constant)
                    else None
                )
            else:
                continue
            if isinstance(target, str) and target.endswith(".py") and not _is_test_path(target):
                smells.append(f"reads the source file {target!r} instead of running it")
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] in local:
            imported |= {a.asname or a.name for a in node.names}
        elif isinstance(node, ast.Import):
            imported |= {
                (a.asname or a.name).split(".")[0]
                for a in node.names
                if a.name.split(".")[0] in local
            }
    if imported:
        used = False
        for node in ast.walk(tree):
            if isinstance(node, (ast.Call, ast.ClassDef)):
                # Called, passed along, or subclassed (a stub of the class under test).
                # Handing it to an introspection builtin is not use:
                # `assert callable(task_diff)` passed this check (task d8222c64).
                probe = isinstance(node, ast.Call) and _call_name(node.func) in _PROBE_CALLS
                parts = (
                    [*node.bases]
                    if isinstance(node, ast.ClassDef)
                    else [node.func]
                    if probe
                    else [node.func, *node.args, *(k.value for k in node.keywords)]
                )
                for part in parts:
                    for sub in ast.walk(part):
                        if isinstance(sub, ast.Name) and sub.id in imported:
                            used = True
            elif (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                # patch("pkg.mod.name") targets the code by its dotted path.
                and node.value.split(".")[0] in local
                and "." in node.value
            ):
                used = True
        if not used:
            smells.append(f"imports {', '.join(sorted(imported))} but never calls or patches it")
    smells.extend(_calendar_arithmetic(tree))
    smells.extend(_assertless_tests(tree))
    return smells


# Calls that check something: pytest.raises/warns/fail, unittest's self.assert*/self.fail,
# mock.assert_called_once_with and the like.
_CHECKING_CALLS = frozenset({"raises", "warns", "fail", "deprecated_call", "fails", "xfail"})


def _checks_something(node, helpers: set[str]) -> bool:
    """Whether *node* (a function) holds an assertion, directly or via a helper that does."""
    import ast

    for sub in ast.walk(node):
        if isinstance(sub, (ast.Assert, ast.Raise)):
            return True
        if isinstance(sub, ast.Call):
            name = _call_name(sub.func) or ""
            if name.startswith("assert") or name in _CHECKING_CALLS or name in helpers:
                return True
    return False


def _assertless_tests(tree) -> list[str]:
    """``test_*`` functions that check nothing: no assert, no pytest.raises, no
    ``mock.assert_*``, no call to a helper of this file that asserts. TestGen-LLM's most
    common human rejection (arXiv 2402.09171 §3.4): a test with no assertion cannot fail
    for a wrong result, only for a crash."""
    import ast

    funcs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    helpers: set[str] = set()
    while True:  # helpers that assert, through helpers that call them
        more = {
            f.name
            for f in funcs
            if not f.name.startswith("test")
            and f.name not in helpers
            and _checks_something(f, helpers)
        }
        if not more:
            break
        helpers |= more
    return [
        f"line {f.lineno}: {f.name} asserts nothing, so it cannot fail for a wrong result"
        for f in funcs
        if f.name.startswith("test") and not _checks_something(f, helpers)
    ]


_CALENDAR_FIELDS = ("year", "month", "day")


def _calendar_arithmetic(tree) -> list[str]:
    """``.replace(day=now.day - 3)`` and the like: a date that only exists on
    some days. Task 02a4a6c0 (2026-10-27) passed every check with tests built
    this way; they raise ValueError on days 1-10 of a month, so CI breaks on
    the 1st. ``replace(day=1)`` is fine; arithmetic in the field is not."""
    import ast

    found = []
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "replace"
        ):
            for kw in node.keywords:
                if kw.arg in _CALENDAR_FIELDS and isinstance(kw.value, ast.BinOp):
                    found.append(
                        f"line {node.lineno}: builds a date with .replace({kw.arg}=... ± n), "
                        "which fails on some days of the month or year"
                    )
    return found


# A JVM test that opens a source file to look at it, as the Python one above did.
_JVM_READS_SOURCE_RE = re.compile(
    r"""File\(\s*"[^"]*\.(?:kt|java)"\s*\)|\.(?:kt|java)"\s*\)\s*\.read"""
)
# Anywhere on a line: `val e = assertThrows(...)` asserts too.
_JVM_ASSERT_ANYWHERE_RE = re.compile(r"\bassert(?:[A-Z]\w*)?\s*[(<{]|\.should\w*\(|\bverify\s*[({]")


def _jvm_test_smells(source: str) -> list[str]:
    """What makes a Kotlin/Java test file unable to fail. Textual: no compiler here."""
    lines = source.splitlines()
    smells = []
    if not any(_TEST_DEF_RE.search(ln) for ln in lines):
        smells.append("has no @Test function")
    if not _JVM_ASSERT_ANYWHERE_RE.search(source):
        smells.append("asserts nothing")
    if _JVM_READS_SOURCE_RE.search(source):
        smells.append("reads a source file instead of running the code")
    return smells


async def _verify_tests_exercise_code(workdir: Path, ctx: dict) -> tuple[bool, dict]:
    """A test the agent added or changed must run the code, not read it.

    OpenCode passed every check on task d917e132 (2026-10-17) with a "test"
    that opened memory_search.py and asserted strings in it, and only checked
    the imported function ``is not None``: it could not fail for any change
    in behaviour. Static and cheap: an AST look at changed test files only.
    """
    tests = [
        f
        for f in _changed_files(workdir)
        if f.suffix in (".py", ".kt", ".java") and _is_test_path(str(f.relative_to(workdir)))
    ]
    if not tests:
        return True, {"note": "no changed test files"}
    local = _local_modules(workdir)
    found = {}
    for f in tests:
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        smells = _test_smells(text, local) if f.suffix == ".py" else _jvm_test_smells(text)
        if smells:
            found[str(f.relative_to(workdir))] = smells
    evidence: dict = {"checked": [str(f.relative_to(workdir)) for f in tests], "problems": found}
    every = [s for smells in found.values() for s in smells]
    hints = []
    if any("builds a date" not in s for s in every):
        hints.append(
            "Write the test to call the code it is about (with mocks or fixtures for "
            "its dependencies) and assert on what it does, so it fails if the change "
            "is reverted."
        )
    if any("builds a date" in s for s in every):
        hints.append(
            "For a past or future date use now - timedelta(days=n), with a fixed "
            "timezone-aware now such as datetime(2026, 10, 28, 12, tzinfo=UTC)."
        )
    if hints:
        evidence["hint"] = " ".join(hints)
    return not found, evidence


# Kotlin, Java, Gradle and Android resources too: on the Android app's first
# task (2026-10-21) the scope held only docs/PLAN.md, the two .kt files the
# task asked for were "out of scope", and the bounce made the engine delete
# its correct, passing work. With no recognised path at all a task had no
# scope constraint — so this tightens the check for those languages.
_NAMED_PATH = re.compile(
    r"(?<![\w/.-])((?:[\w.-]+/)*[\w.-]+\.(?:py|pyi|ts|tsx|js|jsx|mjs|md|toml|ya?ml|json|sql|sh|cfg|ini|txt|html|css"
    r"|kt|kts|java|gradle|xml|properties))(?![\w/-])"
)


def named_paths(instruction: str) -> list[str]:
    """File paths an instruction names, e.g. ``life_graph/tools/memory_search.py``."""
    return sorted({m.group(1).removeprefix("./") for m in _NAMED_PATH.finditer(instruction or "")})


def _is_test_path(rel: str) -> bool:
    p = PurePosixPath(rel)
    name = p.name
    return (
        (p.parts and p.parts[0] in ("tests", "test", "__tests__"))
        or (name.startswith("test_") and name.endswith(".py"))
        or name.endswith(("_test.py", ".test.ts", ".test.tsx", ".test.js", ".spec.ts", ".spec.js"))
        # Gradle's test source sets: app/src/test/..., app/src/androidTest/...
        or (name.endswith((".kt", ".java")) and ("test" in p.parts or "androidTest" in p.parts))
    )


async def _verify_diff_within_scope(workdir: Path, ctx: dict) -> tuple[bool, dict]:
    """Check that changes stay within the files the task is about.

    The scope is ``allowed_files`` when given; otherwise the files the task's
    own instruction names (``scope_instruction``, the original text, not a
    bounce's, whose failure output names unrelated paths). A task that names
    no file has no constraint. Tests may always be added or changed. On
    2026-10-17 gpt-oss:20b edited api/dependencies.py to make its broken
    test import, on a task that said "change nothing else", and OpenCode left
    a run_test.sh behind; neither was checked.
    """
    allowed = list(ctx.get("allowed_files") or named_paths(ctx.get("scope_instruction") or ""))
    if not allowed:
        return True, {"note": "No scope constraint"}
    changed = [str(f.relative_to(workdir)) for f in _changed_files(workdir)]
    bare = {a for a in allowed if "/" not in a}
    out_of_scope = [
        f
        for f in changed
        if f not in allowed and PurePosixPath(f).name not in bare and not _is_test_path(f)
    ]
    evidence: dict = {"allowed": allowed, "changed": changed, "out_of_scope": out_of_scope}
    if out_of_scope:
        evidence["hint"] = (
            "These files are outside the task. Revert them; if the task really "
            "needs them, say why in your summary instead of changing them."
        )
    return not out_of_scope, evidence


def _design_check(name: str):
    """A verifier that runs ``services/design/contrast.<name>``, imported lazily (it
    imports this module)."""

    async def run(workdir: Path, ctx: dict):
        from life_graph.services.design import contrast

        return await getattr(contrast, name)(workdir, ctx)

    run.__name__ = f"_verify_{name}"
    return run


def _quality(name: str):
    """A verifier that runs ``quality.gates.<name>``, imported lazily (it imports this module)."""

    async def run(workdir: Path, ctx: dict):
        from life_graph.services.dev.quality import gates

        return await getattr(gates, name)(workdir, ctx)

    run.__name__ = f"_verify_{name}"
    return run


def _both(first: bool | None, second: bool | None) -> bool | None:
    """Two layers of one check: a failure wins, then could-not-run, then pass."""
    if first is False or second is False:
        return False
    if first is None or second is None:
        return None
    return True


def _proof(name: str, module: str = "proof_checks"):
    """A verifier that runs ``proof_checks.<name>`` (or ``resolve_checks.<name>``,
    ``ui_geometry.<name>``), imported lazily: those modules import this one."""

    async def run(workdir: Path, ctx: dict):
        from life_graph.services.dev import proof_checks, resolve_checks, ui_geometry

        mod = {"resolve_checks": resolve_checks, "ui_geometry": ui_geometry}.get(
            module, proof_checks
        )
        return await getattr(mod, name)(workdir, ctx)

    run.__name__ = f"_verify_{name}"
    return run


def _skill_grader(name: str):
    """A verifier that runs ``skills.graders.verifier(name)``, imported lazily
    (that module imports this one)."""

    async def run(workdir: Path, ctx: dict):
        from life_graph.services.skills import graders

        return await graders.verifier(name)(workdir, ctx)

    run.__name__ = f"_verify_{name}"
    return run


def _resolve(name: str):
    """A verifier that runs ``resolve_checks.<name>`` (services/dev/resolve_checks.py)."""
    return _proof(name, "resolve_checks")


# Python, JS and JUnit (Kotlin/Java) forms. Without the JUnit ones a Kotlin
# test could lose its assertEquals lines and this still counted "0 removed"
# (the Android app's tasks, 2026-10-21).
_ASSERTION_RE = re.compile(
    r"^\s*(?:assert\b|self\.assert\w*\(|(?:with\s+)?pytest\.raises\(|expect\("
    r"|(?:(?:Assert|Assertions)\.)?assert[A-Z]\w*\s*[(<])"
)
_TEST_DEF_RE = re.compile(
    r"^\s*(?:async\s+)?def\s+test\w*\(|^\s*(?:it|test)\(['\"]"
    r"|^\s*@(?:org\.junit\.(?:jupiter\.api\.)?)?Test\b"
)
_SKIP_RE = re.compile(
    r"pytest\.mark\.(?:skip|skipif|xfail)\b|pytest\.(?:skip|xfail)\(|unittest\.skip|"
    r"\.(?:skip|only)\(|\bxit\(|\bxdescribe\(|"
    r"@(?:org\.junit\.)?Ignore\b|@Disabled\b|\bAssume\.assume\w*\(|\bassume(?:True|That)\("
)
# An instruction that asks for tests to be removed or skipped may do so.
_TEST_REMOVAL_ASKED = re.compile(
    r"\b(?:remove|delete|drop|skip|rewrite|replace|xfail)\b[^.\n]{0,60}\btests?\b"
    r"|\btests?\b[^.\n]{0,60}\b(?:remove|delete|drop|skip|rewrite|replace)",
    re.IGNORECASE,
)


def _held_tests(workdir: Path, rel: str) -> bool:
    """Whether the file at HEAD had any test or assertion in it."""
    try:
        text = git_diff_query(workdir, "show", f"HEAD:{rel}")
    except DiffUnavailableError:
        return True  # unknown: count it (a failed git show used to read as "no tests")
    return any(_TEST_DEF_RE.search(ln) or _ASSERTION_RE.search(ln) for ln in text.splitlines())


def _tracked_test_diff(workdir: Path) -> tuple[list[str], str]:
    """(deleted test files, unified diff of changed tracked test files) vs HEAD.

    Nothing outside a git repository; inside one a git failure raises
    :class:`DiffUnavailableError` (it used to read as "no test changed").
    """
    if not in_git_worktree(workdir):
        return [], ""
    base = diff_base(workdir)
    status = git_diff_query(workdir, "diff", "--name-status", base)
    deleted, modified = [], []
    for line in status.splitlines():
        parts = line.split("\t")
        if len(parts) < 2 or not _is_test_path(parts[-1]):
            continue
        if parts[0].startswith("D"):
            # Only a file that held tests: deleting an empty one tests nothing less.
            if _held_tests(workdir, parts[-1]):
                deleted.append(parts[-1])
        else:
            modified.append(parts[-1])
    if not modified:
        return deleted, ""
    diff = git_diff_query(workdir, "diff", "--no-color", "-U0", base, "--", *modified)
    return deleted, diff


async def _verify_no_test_weakening(workdir: Path, ctx: dict) -> tuple[bool, dict]:
    """Existing tests may not be made weaker: no deleted test files, no fewer
    tests or assertions, no new skip/xfail -- unless the task asked for it.

    A failing test is the code telling the agent something. gpt-oss:20b once
    edited production code to make its own broken test import (2026-10-17);
    the cheaper way out, deleting the assert or skipping the test, passes
    every other check. New test files cannot weaken anything and are not
    looked at.
    """
    deleted, diff = _tracked_test_diff(workdir)
    if not deleted and not diff:
        return True, {"note": "no existing test changed"}
    if _TEST_REMOVAL_ASKED.search(ctx.get("scope_instruction") or ""):
        return True, {"note": "the task asks to remove or rewrite tests", "deleted": deleted}
    removed = {"assertions": 0, "tests": 0}
    added = {"assertions": 0, "tests": 0}
    skips: list[str] = []
    for line in diff.splitlines():
        if line.startswith(("+++", "---")):
            continue
        sign, body = line[:1], line[1:]
        if sign not in "+-" or not body.strip():
            continue
        side = added if sign == "+" else removed
        if _ASSERTION_RE.search(body):
            side["assertions"] += 1
        if _TEST_DEF_RE.search(body):
            side["tests"] += 1
        if sign == "+" and _SKIP_RE.search(body):
            skips.append(body.strip()[:120])
    problems = []
    if deleted:
        problems.append(f"deleted test files: {', '.join(deleted)}")
    if removed["tests"] > added["tests"]:
        problems.append(f"{removed['tests'] - added['tests']} fewer test(s)")
    if removed["assertions"] > added["assertions"]:
        problems.append(f"{removed['assertions'] - added['assertions']} fewer assertion(s)")
    if skips:
        problems.append(f"new skip/xfail: {skips[0]}")
    evidence: dict = {"removed": removed, "added": added, "problems": problems}
    if problems:
        evidence["hint"] = (
            "Do not weaken existing tests to make them pass. If a test fails, fix the "
            "code, or say in your summary why the test itself is wrong."
        )
    return not problems, evidence


async def _verify_citations_present(workdir: Path, ctx: dict) -> tuple[bool, dict]:
    """Check that output contains citations/references."""
    output = ctx.get("output", "")
    has_citations = any(
        marker in output for marker in ["[ref:", "[id:", "evidence:", "source:", "citing"]
    )
    return has_citations or not ctx.get("require_citations", False), {
        "has_citations": has_citations,
    }


async def _verify_style_conforms(workdir: Path, ctx: dict) -> tuple[bool | None, dict]:
    """Check code style with ruff format --check."""
    if sandbox.enabled():
        return await _sandboxed_ruff(workdir, ["format", "--check", "."])
    try:
        result = subprocess.run(
            ["ruff", "format", "--check", str(workdir)],
            capture_output=True,
            text=True,
            timeout=60,
            cwd=str(workdir),
        )
        passed = result.returncode == 0
        return passed, {"issues": result.stdout[-500:]}
    except Exception as e:
        return True, {"note": f"Style check unavailable: {e}"}


async def _verify_claims_evidenced(workdir: Path, ctx: dict) -> tuple[bool, dict]:
    """Verify that claims in the output have supporting evidence."""
    output = ctx.get("output", "")
    if not output:
        return True, {"note": "No output to check"}
    has_data = any(
        marker in output for marker in ["```", "results:", "found", "tested", "verified"]
    )
    return has_data or len(output) < 100, {"has_evidence_markers": has_data}


# ── Module-level singleton ───────────────────────────────────
verifier_chain = VerifierChain()


BOUNCE_TASK_MARKER = "--- THE TASK (for reference) ---"


def failure_text(result: VerifierResult) -> str:
    """One failed check as the agent reads it on a bounce. The evidence used
    to go in as a dict repr: pytest's output became one line of literal \\n
    escapes, and the agent rewrote its test without fixing the cause (task
    dbffae5f, 2026-10-16). Multi-line text is kept as indented lines."""
    lines = [f"- {result.verifier} failed:"]
    evidence = result.evidence or {}
    if not isinstance(evidence, dict):
        evidence = {"evidence": evidence}
    for key, value in evidence.items():
        if isinstance(value, str) and "\n" in value:
            lines.append(f"  {key}:")
            lines.extend(f"    {ln}" for ln in value.rstrip("\n").split("\n"))
        else:
            lines.append(f"  {key}: {value}")
    return "\n".join(lines)

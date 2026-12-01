"""Gates that catch made-up names, missing fixtures and flaky tests, by running plain tools.

Review council 2026-11-29 (wave 1, docs in race-app ``docs/research/2026-11-29-review-council``).
The night-shift failure of 2026-11-28 was a test that imported ``provenance_score`` from
``life_graph.services.memory.snapshot``. The real one lives in ``services/memory/retrieval.py``.
ruff, the only lint gate, cannot see that: pyflakes never resolves an import. mypy and pytest
can, in about a second:

* ``names_resolve`` -- mypy ``--check-untyped-defs`` on the changed ``.py`` files (tests
  included). It fails only on ``attr-defined`` / ``name-defined`` errors that point into the
  repository's own package, on a changed line. Everything else mypy says is ignored: over
  life-graph's own 751 test files the general error count is 984, the count of these is 1. The
  bounce names the error and where the real definition is, so the driver can fix the import
  instead of guessing again.
* ``fixtures_resolve`` -- ``pytest --setup-plan`` on the changed test files: collects them and
  resolves every fixture without running any. A failure is classified ``missing_fixture`` or
  ``nonexistent_api``.
* ``tests_reliable`` -- the changed test files run five times (TestGen-LLM's "passes reliably"
  filter); any failing run fails the gate. A pytest loop for Python, ``bun test
  --rerun-each=5`` for Bun.

All three are deterministic vetoes (CHARTER invariant 1), bounded in time, and fail closed: a
gate that cannot run its tool -- no sandbox, no mypy, a timeout -- reports inconclusive, never a
pass. A project on a toolchain a gate does not serve (Node, JVM; Bun for the two Python gates)
passes it with ``skipped`` in the evidence: there is nothing for that tool to check.
"""

from __future__ import annotations

import ast
import asyncio
import difflib
import re
import subprocess
import tempfile
import time
from hashlib import sha256
from pathlib import Path, PurePosixPath

from life_graph.services.dev import sandbox
from life_graph.services.dev.code_graph import _python_files
from life_graph.services.dev.proof_checks import _test_root, changed_lines
from life_graph.services.dev.verifiers import (
    _HOST_EXECUTION_REFUSED,
    _bun_plan,
    _changed_files,
    _is_test_path,
    _minimal_env,
    _project_python,
    _project_tool,
    _syntax_error,
    host_execution_allowed,
)

NAMES_TIMEOUT = 180
FIXTURES_TIMEOUT = 120
RELIABLE_RUNS = 5
RELIABLE_RUN_TIMEOUT = 120
_LOOKUP_BUDGET_S = 5.0
_MAX_ERRORS = 20
_OUTPUT_TAIL = 3000

# The codes that mean "this name does not exist", as opposed to "this type is wrong".
_NAME_CODES = ("attr-defined", "name-defined")
_MYPY_ROW = re.compile(
    r"^(?P<file>[^:\n]+\.py):(?P<line>\d+):(?:(?P<col>\d+):)? error: (?P<msg>.*?)"
    r"\s+\[(?P<code>[a-z-]+)\]$"
)
_MODULE_ATTR = re.compile(r'^Module "(?P<module>[\w.]+)" has no attribute "(?P<name>\w+)"')
_BARE_MODULE_ATTR = re.compile(r'^Module has no attribute "(?P<name>\w+)"')
_NAME_UNDEFINED = re.compile(r'^Name "(?P<name>\w+)" is not defined')


class _ToolUnavailableError(Exception):
    """The tool could not run here: the gate is inconclusive, not passed."""


# ── Shared plumbing ─────────────────────────────────────────


def _python_toolchain(ctx: dict) -> bool:
    """Whether the project is on the (default) Python toolchain."""
    return not (
        sandbox.bun_toolchain(ctx) or sandbox.node_toolchain(ctx) or sandbox.jvm_toolchain(ctx)
    )


def _rel(workdir: Path, f: Path) -> str:
    return f.relative_to(workdir).as_posix()


def _changed_py(workdir: Path) -> list[str]:
    return sorted(_rel(workdir, f) for f in _changed_files(workdir) if f.suffix == ".py")


def _is_test_module(rel: str) -> bool:
    """A file pytest collects tests from (not a conftest or a helper)."""
    name = PurePosixPath(rel).name
    return name.endswith(".py") and (name.startswith("test_") or name.endswith("_test.py"))


def _changed_test_modules(workdir: Path) -> list[str]:
    return [r for r in _changed_py(workdir) if _is_test_path(r) and _is_test_module(r)]


def local_packages(workdir: Path) -> set[str]:
    """Top-level importable names the repository defines itself (``src/`` layout too).

    Unlike ``verifiers._local_modules`` this keeps ``tests``: a helper module under
    ``tests/`` that does not exist is just as made up.
    """
    names: set[str] = set()
    for base in (workdir, workdir / "src"):
        if not base.is_dir():
            continue
        for entry in base.iterdir():
            if entry.name.startswith(".") or entry.name in ("setup.py", "conftest.py"):
                continue
            if entry.is_dir() and (entry / "__init__.py").is_file():
                names.add(entry.name)
            elif entry.suffix == ".py":
                names.add(entry.stem)
    return names


def _host_cache(workdir: Path, tool: str) -> str:
    """A cache directory outside the worktree: anything written inside it lands on the branch."""
    key = sha256(str(workdir.resolve()).encode()).hexdigest()[:16]
    path = Path(tempfile.gettempdir()) / f"lg-{tool}-cache-{key}"
    path.mkdir(parents=True, exist_ok=True)
    return str(path)


def _host_env() -> dict[str, str]:
    # No __pycache__ in the agent's worktree (it would land on the task branch).
    return {**_minimal_env(), "PYTHONDONTWRITEBYTECODE": "1"}


async def _run_host(
    argv: list[str], workdir: Path, timeout: int, extra_env: dict[str, str] | None = None
) -> tuple[int, str]:
    """*argv* on the host, in a thread, with a minimal environment. Raises _ToolUnavailableError."""
    try:
        proc = await asyncio.to_thread(
            subprocess.run,
            argv,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=str(workdir),
            env={**_host_env(), **(extra_env or {})},
        )
    except subprocess.TimeoutExpired as exc:
        raise _ToolUnavailableError(f"{Path(argv[0]).name} timed out after {timeout}s") from exc
    except OSError as exc:
        raise _ToolUnavailableError(f"{argv[0]!r} could not run: {exc}") from exc
    return proc.returncode, f"{proc.stdout}\n{proc.stderr}"


async def _run_sandboxed(
    argv: list[str], workdir: Path, ctx: dict, timeout: int
) -> tuple[int, str]:
    """*argv* in the check sandbox with the project's venv. Raises _ToolUnavailableError."""
    try:
        venv = await sandbox.prepare_env(
            workdir, ctx.get("sandbox_setup"), allow=ctx.get("sandbox_setup_allow")
        )
        res = await sandbox.run(argv, workdir, venv=venv, timeout=timeout)
    except sandbox.SandboxUnavailableError as exc:
        raise _ToolUnavailableError(str(exc)) from exc
    return res.returncode, f"{res.stdout}\n{res.stderr}"


def _tail(text: str, limit: int = _OUTPUT_TAIL) -> str:
    text = text.strip()
    return text if len(text) <= limit else "…\n" + text[-limit:]


# ── names_resolve ────────────────────────────────────────────


def _import_bindings(tree: ast.AST) -> dict[str, str]:
    """Local name -> the module it names, for every ``import`` in a file."""
    out: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                out[a.asname or a.name.split(".")[0]] = a.name if a.asname else a.name.split(".")[0]
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            for a in node.names:
                # `from pkg import mod` binds a module (or a name in pkg; either is pkg's).
                out[a.asname or a.name] = f"{node.module}.{a.name}"
    return out


def _dotted(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        inner = _dotted(node.value)
        return f"{inner}.{node.attr}" if inner else None
    return None


def _receiver_module(tree: ast.AST | None, line: int, col: int | None, name: str) -> str | None:
    """For mypy's bare "Module has no attribute X": the module the receiver names, from the
    file's own imports (``snapshot.provenance_weight`` -> ``life_graph...snapshot``)."""
    if tree is None:
        return None
    bindings = _import_bindings(tree)
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Attribute) and node.attr == name and node.lineno == line):
            continue
        if col is not None and node.col_offset != col - 1:
            continue
        receiver = _dotted(node.value)
        if not receiver:
            continue
        head, _, rest = receiver.partition(".")
        if head in bindings:
            return bindings[head] + (f".{rest}" if rest else "")
    return None


def _module_file(workdir: Path, module: str) -> Path | None:
    parts = module.split(".")
    for base in (workdir, workdir / "src"):
        for candidate in (
            base.joinpath(*parts).with_suffix(".py"),
            base.joinpath(*parts, "__init__.py"),
        ):
            if candidate.is_file():
                return candidate
    return None


def _module_names(workdir: Path, module: str) -> list[str]:
    """The public top-level names a local module really defines."""
    path = _module_file(workdir, module)
    if path is None:
        return []
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except (OSError, SyntaxError, ValueError):
        return []
    names: list[str] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.append(node.name)
        elif isinstance(node, ast.Assign):
            names += [t.id for t in node.targets if isinstance(t, ast.Name)]
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.append(node.target.id)
    return [n for n in dict.fromkeys(names) if not n.startswith("_")]


def _module_of(rel: str) -> str:
    parts = list(PurePosixPath(rel).with_suffix("").parts)
    if parts and parts[0] == "src":
        parts = parts[1:]
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def find_definitions(workdir: Path, name: str, limit: int = 3) -> list[dict]:
    """Where *name* is really defined at module level in the repository (code-graph walk,
    vendored dirs pruned), production code before tests. Bounded by a time budget."""
    pattern = re.compile(
        rf"^(?:(?:async\s+)?def|class)\s+{re.escape(name)}\b|^{re.escape(name)}\s*[:=]", re.M
    )
    deadline = time.monotonic() + _LOOKUP_BUDGET_S
    found: list[dict] = []
    for path in _python_files(workdir):
        if time.monotonic() > deadline:
            break
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if name not in text:
            continue
        m = pattern.search(text)
        if m:
            rel = _rel(workdir, path)
            found.append(
                {"file": rel, "line": text.count("\n", 0, m.start()) + 1, "module": _module_of(rel)}
            )
    found.sort(key=lambda d: (_is_test_path(d["file"]), d["file"]))
    return found[:limit]


def _names_hint(workdir: Path, name: str, module: str | None) -> str:
    """What to tell the driver: where *name* really lives, or what *module* really offers."""
    where = find_definitions(workdir, name)
    if where:
        places = "; ".join(f"{d['file']}:{d['line']} (module {d['module']})" for d in where)
        lead = f"`{name}` is not in {module}. " if module else f"`{name}` is defined elsewhere. "
        return f"{lead}It is defined at {places}: import it from there."
    offered = _module_names(workdir, module) if module else []
    close = difflib.get_close_matches(name, offered, n=3, cutoff=0.5)
    text = f"No definition named `{name}` exists anywhere in this repository; do not use it."
    if close:
        text += f" Did you mean: {', '.join(f'`{c}`' for c in close)}?"
    if offered:
        shown = ", ".join(offered[:20]) + (" …" if len(offered) > 20 else "")
        text += f" {module} defines: {shown}."
    return text


def _mypy_flags(cache_dir: str) -> list[str]:
    # --explicit-package-bases: name each file from the repository root (and ``src/``, via
    # MYPYPATH) rather than by crawling up ``__init__.py`` files. Without it a
    # ``tests/unit/__init__.py`` under a ``tests/`` with none is both ``unit`` (crawled) and
    # ``tests.unit`` (imported), mypy exits 2 with "Source file found twice under different
    # module names", and the gate reports inconclusive on every such repo (task df3c3072).
    return [
        "--explicit-package-bases",
        "--check-untyped-defs",
        "--ignore-missing-imports",
        "--follow-imports=silent",
        "--no-error-summary",
        "--show-column-numbers",
        "--no-color-output",
        "--show-error-codes",
        f"--cache-dir={cache_dir}",
    ]


def _mypy_path(workdir: Path) -> str:
    """The extra package bases: ``src`` for a src-layout repo (the root is always one)."""
    return "src" if (workdir / "src").is_dir() else ""


async def _run_mypy(workdir: Path, ctx: dict, files: list[str]) -> tuple[int, str]:
    mypy_path = _mypy_path(workdir)
    if sandbox.enabled():
        argv = [
            "sh",
            "-c",
            'command -v mypy >/dev/null || { echo "@@NOMYPY"; exit 0; }; '
            f"MYPYPATH={mypy_path} mypy --python-executable /venv/bin/python {' '.join(_mypy_flags('/tmp/mypy'))} "
            '"$@"',
            "sh",
            *files,
        ]
        rc, out = await _run_sandboxed(argv, workdir, ctx, NAMES_TIMEOUT)
        if "@@NOMYPY" in out:
            raise _ToolUnavailableError("mypy is not installed in the verifier image")
        return rc, out
    if not host_execution_allowed():
        raise _ToolUnavailableError(_HOST_EXECUTION_REFUSED)
    mypy = _project_tool(workdir, "mypy")
    if mypy is None:
        raise _ToolUnavailableError("mypy is not available for this project")
    python = _project_python(workdir)
    argv = [mypy, *(["--python-executable", python] if python else [])]
    argv += [*_mypy_flags(_host_cache(workdir, "mypy")), "--", *files]
    return await _run_host(argv, workdir, NAMES_TIMEOUT, {"MYPYPATH": mypy_path})


def parse_name_errors(
    workdir: Path, output: str, changed: dict[str, set[int]], local: set[str]
) -> list[dict]:
    """The mypy rows that mean "a name in this repository does not exist", on changed lines."""
    trees: dict[str, ast.AST | None] = {}
    errors: list[dict] = []
    for raw in output.splitlines():
        m = _MYPY_ROW.match(raw.strip())
        if not m or m.group("code") not in _NAME_CODES:
            continue
        rel = m.group("file").removeprefix("/work/").removeprefix("./")
        line = int(m.group("line"))
        if line not in changed.get(rel, set()):
            continue  # pre-existing debt is not this change's fault
        col = int(m.group("col")) if m.group("col") else None
        msg = m.group("msg")
        module: str | None = None
        if m.group("code") == "name-defined":
            hit = _NAME_UNDEFINED.match(msg)
            if not hit:
                continue
            name = hit.group("name")
        elif hit := _MODULE_ATTR.match(msg):
            module, name = hit.group("module"), hit.group("name")
        elif hit := _BARE_MODULE_ATTR.match(msg):
            name = hit.group("name")
            if rel not in trees:
                try:
                    trees[rel] = ast.parse((workdir / rel).read_text(encoding="utf-8"))
                except (OSError, SyntaxError, ValueError):
                    trees[rel] = None
            module = _receiver_module(trees[rel], line, col, name)
            if module is None:
                continue
        else:
            continue  # an attribute of a class or value: not a module of ours, by this rule
        if module is not None and module.split(".")[0] not in local:
            continue  # a third-party module: not the repository's own package
        errors.append(
            {
                "where": f"{rel}:{line}",
                "error": f"{msg} [{m.group('code')}]",
                "name": name,
                "module": module,
            }
        )
    return errors


async def names_resolve(workdir: Path, ctx: dict) -> tuple[bool | None, dict]:
    """Every name a changed line imports or uses from this repository must exist."""
    if not _python_toolchain(ctx):
        return True, {"skipped": True, "note": "not a Python project: names_resolve does not apply"}
    files = _changed_py(workdir)
    if not files:
        return True, {"note": "no changed .py files"}
    broken = [e for e in (_syntax_error(workdir / f) for f in files) if e]
    if broken:
        # mypy stops at a syntax error; build_ok_diff names it. A fail, not "could not run":
        # the change is broken either way, and a bounce is what fixes it.
        return False, {"errors": broken[:10], "hint": "Fix the syntax error first."}
    started = time.monotonic()
    try:
        rc, out = await _run_mypy(workdir, ctx, files)
    except _ToolUnavailableError as exc:
        return None, {"note": str(exc)}
    if rc not in (0, 1):
        # 2 is mypy's own crash or a blocking error: the check did not happen.
        return None, {"note": f"mypy exited {rc}", "output": _tail(out, 1500)}
    lines = {f: changed_lines(workdir, f) for f in files}
    errors = parse_name_errors(workdir, out, lines, local_packages(workdir))
    evidence: dict = {"checked": files, "seconds": round(time.monotonic() - started, 2)}
    if not errors:
        return True, evidence
    evidence["cause"] = "nonexistent_api"
    evidence["errors"] = [f"{e['where']}: {e['error']}" for e in errors[:_MAX_ERRORS]]
    hints = []
    for e in errors[:5]:
        hints.append(f"{e['where']}: {_names_hint(workdir, e['name'], e['module'])}")
    evidence["definitions"] = "\n".join(hints)
    evidence["hint"] = (
        "These names do not exist where the code looks for them. Use the real definition "
        "named above (fix the import path), or the names the module really defines. Do not "
        "invent a name a test expects to exist."
    )
    return False, evidence


# ── fixtures_resolve ─────────────────────────────────────────

_FIXTURE_MISSING = re.compile(r"fixture '(?P<name>[\w-]+)' not found")
_AVAILABLE = re.compile(r">\s+available fixtures: (?P<names>.*)")
_CANNOT_IMPORT = re.compile(
    r"ImportError: cannot import name '(?P<name>\w+)' from '(?P<module>[\w.]+)'"
)
_NO_MODULE = re.compile(r"ModuleNotFoundError: No module named '(?P<module>[\w.]+)'")
_NO_ATTR = re.compile(
    r"AttributeError: module '(?P<module>[\w.]+)' has no attribute '(?P<name>\w+)'"
)
_SETUP_ERROR = re.compile(r"^ERROR (?P<node>\S+)", re.M)


def classify_setup_plan(output: str, local: set[str]) -> list[dict]:
    """What ``pytest --setup-plan`` says is wrong: one entry per problem, each with a cause
    (``missing_fixture``, ``nonexistent_api``, ``missing_dependency`` or ``collection_error``)."""
    problems: list[dict] = []
    available = []
    if m := _AVAILABLE.search(output):
        available = [n.strip() for n in m.group("names").split(",") if n.strip()]
    for m in _FIXTURE_MISSING.finditer(output):
        close = difflib.get_close_matches(m.group("name"), available, n=3, cutoff=0.5)
        problems.append(
            {
                "cause": "missing_fixture",
                "detail": f"fixture '{m.group('name')}' not found",
                **({"close": close} if close else {}),
            }
        )
    for m in _CANNOT_IMPORT.finditer(output):
        local_mod = m.group("module").split(".")[0] in local
        problems.append(
            {
                "cause": "nonexistent_api" if local_mod else "missing_dependency",
                "detail": f"cannot import name '{m.group('name')}' from '{m.group('module')}'",
                "name": m.group("name"),
                "module": m.group("module"),
            }
        )
    for m in _NO_ATTR.finditer(output):
        local_mod = m.group("module").split(".")[0] in local
        problems.append(
            {
                "cause": "nonexistent_api" if local_mod else "missing_dependency",
                "detail": f"module '{m.group('module')}' has no attribute '{m.group('name')}'",
                "name": m.group("name"),
                "module": m.group("module"),
            }
        )
    for m in _NO_MODULE.finditer(output):
        local_mod = m.group("module").split(".")[0] in local
        problems.append(
            {
                "cause": "nonexistent_api" if local_mod else "missing_dependency",
                "detail": f"no module named '{m.group('module')}'",
                "module": m.group("module"),
            }
        )
    seen: set[str] = set()
    unique = []
    for p in problems:
        if p["detail"] not in seen:
            seen.add(p["detail"])
            unique.append(p)
    return unique


async def _run_pytest(workdir: Path, ctx: dict, args: list[str], timeout: int) -> tuple[int, str]:
    base = ["python", "-m", "pytest", "-p", "no:cacheprovider", "-o", "addopts="]
    if sandbox.enabled():
        return await _run_sandboxed([*base, *args], workdir, ctx, timeout)
    if not host_execution_allowed():
        raise _ToolUnavailableError(_HOST_EXECUTION_REFUSED)
    python = _project_python(workdir)
    if python is None:
        raise _ToolUnavailableError("no Python interpreter found for this project")
    return await _run_host([python, *base[1:], *args], workdir, timeout)


_PYTEST_NOT_INSTALLED = "No module named pytest"


async def fixtures_resolve(workdir: Path, ctx: dict) -> tuple[bool | None, dict]:
    """The changed test files must collect, and every fixture they ask for must exist."""
    if not _python_toolchain(ctx):
        return True, {
            "skipped": True,
            "note": "not a pytest project: fixtures_resolve does not apply",
        }
    tests = _changed_test_modules(workdir)
    if not tests:
        return True, {"note": "no changed test files"}
    try:
        rc, out = await _run_pytest(
            workdir,
            ctx,
            ["--setup-plan", "-q", "--continue-on-collection-errors", "--", *tests],
            FIXTURES_TIMEOUT,
        )
    except _ToolUnavailableError as exc:
        return None, {"note": str(exc)}
    if _PYTEST_NOT_INSTALLED in out:
        return None, {"note": "pytest is not installed in the project environment"}
    if rc in (0, 5):  # 5: nothing collected (a helper module), which is not a broken fixture
        return True, {"checked": tests}
    if rc not in (1, 2):
        return None, {"note": f"pytest exited {rc}", "output": _tail(out, 1500)}
    local = local_packages(workdir)
    problems = classify_setup_plan(out, local)
    evidence: dict = {"checked": tests}
    if not problems:
        problems = [{"cause": "collection_error", "detail": "the changed tests do not collect"}]
        evidence["output"] = _tail(out)
    evidence["problems"] = problems
    evidence["failing"] = sorted(set(_SETUP_ERROR.findall(out)))[:_MAX_ERRORS]
    causes = {p["cause"] for p in problems}
    evidence["cause"] = (
        "missing_fixture"
        if causes == {"missing_fixture"}
        else "nonexistent_api"
        if "nonexistent_api" in causes
        else sorted(causes)[0]
    )
    hints = []
    if "missing_fixture" in causes:
        hints.append(
            "A test asks for a fixture no conftest.py or plugin defines. Use one of the "
            "available fixtures (closest names are listed), or define it in the test file."
        )
    for p in problems:
        if p["cause"] == "nonexistent_api" and p.get("name"):
            hints.append(_names_hint(workdir, p["name"], p.get("module")))
        elif p["cause"] == "nonexistent_api":
            hints.append(f"{p['detail']}: this module does not exist in the repository.")
    if hints:
        evidence["hint"] = "\n".join(hints[:6])
    return False, evidence


# ── tests_reliable ──────────────────────────────────────────

_BUN_TEST_SUFFIXES = (".test.ts", ".test.tsx", ".test.js", ".test.jsx", ".spec.ts", ".spec.js")

_PYTEST_LOOP = (
    "n=0; for i in $(seq 1 {runs}); do n=$i; "
    'timeout {per_run} python -m pytest -q -p no:cacheprovider -o addopts= --tb=short "$@" '
    '> /tmp/rel.txt 2>&1; rc=$?; echo "@@RUN $i $rc"; '
    "if [ $rc -ne 0 ]; then tail -c {tail} /tmp/rel.txt; break; fi; done"
)
_RUN_ROW = re.compile(r"^@@RUN (\d+) (\d+)$", re.M)


async def _pytest_reruns(workdir: Path, ctx: dict, tests: list[str]) -> tuple[list[int], str]:
    """Exit codes of up to RELIABLE_RUNS runs (stops at the first failure), plus its output."""
    if sandbox.enabled():
        script = _PYTEST_LOOP.format(
            runs=RELIABLE_RUNS, per_run=RELIABLE_RUN_TIMEOUT, tail=_OUTPUT_TAIL
        )
        _, out = await _run_sandboxed(
            ["sh", "-c", script, "sh", *tests],
            workdir,
            ctx,
            60 + RELIABLE_RUNS * RELIABLE_RUN_TIMEOUT,
        )
        codes = [int(c) for _, c in _RUN_ROW.findall(out)]
        if not codes:
            raise _ToolUnavailableError(f"the rerun loop gave no result: {_tail(out, 500)}")
        return codes, out
    codes: list[int] = []
    out = ""
    for _ in range(RELIABLE_RUNS):
        rc, out = await _run_pytest(
            workdir, ctx, ["-q", "--tb=short", "--", *tests], RELIABLE_RUN_TIMEOUT
        )
        codes.append(rc)
        if rc != 0:
            break
    return codes, out


async def _bun_reliable(workdir: Path, ctx: dict, changed: list[str]) -> tuple[bool | None, dict]:
    """tests_reliable for a Bun project: ``bun test --rerun-each`` in the sandbox."""
    tests = sorted(r for r in changed if r.endswith(_BUN_TEST_SUFFIXES))
    if not tests:
        return True, {"note": "no changed test files"}
    if not sandbox.enabled():
        return None, {"note": "the Bun rerun check needs the docker sandbox"}
    argv = ["bun", "test", f"--rerun-each={RELIABLE_RUNS}", *(f"./{t}" for t in tests)]
    try:
        plan = await _bun_plan(workdir, ctx)
        res = await sandbox.run(
            argv, workdir, deps=plan, timeout=60 + RELIABLE_RUNS * RELIABLE_RUN_TIMEOUT
        )
    except sandbox.SandboxUnavailableError as exc:
        return None, {"note": str(exc)}
    evidence = {"tests": tests, "runs": RELIABLE_RUNS, "command": argv}
    if res.returncode == 0:
        return True, evidence
    evidence["output"] = _tail(f"{res.stdout}\n{res.stderr}")
    evidence["hint"] = (
        f"The changed tests failed within {RELIABLE_RUNS} runs. A test that passes only "
        "sometimes depends on time, order, randomness or shared state: remove that dependency."
    )
    return False, evidence


async def tests_reliable(workdir: Path, ctx: dict) -> tuple[bool | None, dict]:
    """The changed test files pass RELIABLE_RUNS times in a row."""
    changed = [_rel(workdir, f) for f in _changed_files(workdir)]
    if sandbox.bun_toolchain(ctx):
        return await _bun_reliable(workdir, ctx, changed)
    if not _python_toolchain(ctx):
        return True, {
            "skipped": True,
            "note": "tests_reliable runs for Python (pytest) and Bun projects only",
        }
    root = _test_root(ctx)
    tests = sorted(r for r in changed if _is_test_path(r) and _is_test_module(r))
    if not tests:
        return True, {"note": "no changed test files"}
    runnable = [t for t in tests if t == root or t.startswith(root.rstrip("/") + "/")]
    evidence: dict = {"tests": runnable, "runs_required": RELIABLE_RUNS}
    if len(runnable) < len(tests):
        evidence["not_run"] = [t for t in tests if t not in runnable]
    if not runnable:
        return None, {
            **evidence,
            "note": f"no changed test file is under the sandbox test root ({root}): not checked",
        }
    try:
        codes, out = await _pytest_reruns(workdir, ctx, runnable)
    except _ToolUnavailableError as exc:
        return None, {**evidence, "note": str(exc)}
    if _PYTEST_NOT_INSTALLED in out:
        return None, {**evidence, "note": "pytest is not installed in the project environment"}
    evidence["exit_codes"] = codes
    if codes and codes[0] == 5:
        return True, {**evidence, "note": "the changed files collect no tests"}
    if codes and codes[-1] in (124, 137):
        return None, {
            **evidence,
            "note": f"run {len(codes)} timed out after {RELIABLE_RUN_TIMEOUT}s",
        }
    if len(codes) == RELIABLE_RUNS and all(c == 0 for c in codes):
        return True, evidence
    failed_run = len(codes)
    evidence["output"] = _tail(out)
    if failed_run == 1:
        evidence["hint"] = "The changed tests fail. Fix the test or the code, whichever is wrong."
    else:
        evidence["flaky"] = True
        evidence["hint"] = (
            f"The changed tests passed {failed_run - 1} run(s), then failed on run {failed_run}: "
            "they are flaky. A test that passes only sometimes depends on time, order, "
            "randomness or shared state: remove that dependency."
        )
    return False, evidence

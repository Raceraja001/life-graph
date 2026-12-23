"""Function-local ``life_graph`` imports may not grow (audit M13 ratchet).

On 2026-11-19 the package held 1,505 imports inside functions. Some are
deliberate (heavy optional dependencies, startup steps that import what they
wire), but many exist only to dodge an import cycle, and every one hides an
edge of the dependency graph from a reader and from tooling. Rewriting them
all at once would be a large, risky diff, so this is a ratchet instead: the
count per top-level package may go down, never up.

When a change removes some, lower the number here in the same commit (the
test says which). When a change genuinely needs a new one, prefer a
module-level import; the layer contracts (``[tool.importlinter]`` in
pyproject.toml) say which directions are allowed.

Counted: ``import life_graph...`` / ``from life_graph... import`` / relative
``from . import`` statements nested in a ``def`` or ``async def`` body,
anywhere in ``life_graph/``.
"""

from __future__ import annotations

import ast
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "life_graph"

# Per top-level package (or module) under life_graph/, 2026-11-20 after the
# p2-boundaries batch removed the cycle-dodging imports it made unnecessary:
# storage 10 -> 7 (postgres.py reached into api.responses and
# services.embeddings), api 268 -> 261 (sessions/memories logic moved to
# services), services/claude_code_sessions.py and services/memory/page.py no
# longer import routers. services grew by the helpers moved into it verbatim
# (services/memory/transitions.py) -- net 1529 -> 1523 on 18b9e4e; 1532 after rebasing onto
# c626ddd, whose own commits added 9 (api 3, autonomy 2, kernel 4).
# autonomy 57 -> 53: PR #306 (p2appr) hoisted the autonomy-queue service's
# model imports to module level.
# p2db (shared arq pool): main 47 -> 46, workers 106 -> 104 (per-call
# create_pool sites removed); runtime 49 -> 50 for get_arq_pool's
# workers.settings import, which must stay local (test_runtime_module.py:
# importing runtime may not load the worker/API packages). Net -2.
# p2-small-items: api 263 -> 262, api/jarvis.py's approval_identity import
# hoisted to module level.
BASELINE = {
    "agents": 4,
    "api": 246,
    "autonomy": 53,
    "cli": 23,
    "cold_start": 6,
    "connectors": 26,
    "core": 26,
    # 54 -> 56: drivers/setup.py imports the codex and gemini drivers inside
    # register_default_drivers, like the four drivers before them (Phase 3a).
    # 56 -> 57: drivers/accounts_hook.py's _sf() imports storage.database
    # lazily, like services/dev/task_events.py (no engine at import) (Phase 3b).
    # 57 -> 58: drivers/setup.py imports the qwen_code driver inside
    # register_default_drivers, like the six drivers before it (2026-12-21).
    # 58 -> 57: dispatcher.py imports its models at the top (hands-free projects).
    "drivers": 57,
    "extraction": 10,
    "integrations": 25,
    "jobs": 5,
    "kernel": 24,
    # 46 -> 47 (Phase 4a): the dev-automation notice handler's startup step
    # imports what it wires, like every other startup step.
    "main": 47,
    "mcp_server": 1,
    "runtime": 53,
    "self_improving": 59,
    # +11 / api -14: the chat turn moved from api/kernel.py (M16). 621 -> 622:
    # services/agent_accounts/limits.py imports drivers.codex inside the probe
    # (codex -> cli_driver -> accounts_hook -> limits is a cycle at import).
    # 622 -> 626 (Phase 3b part 2): services/dev/tasks.py imports core.events
    # (_emit_bus), services.dev.runner (resume_parked wakes it; runner imports
    # tasks) and drivers.dispatcher (sweep_kept_worktrees; the dispatcher
    # pulls in the driver stack) lazily, as its other event/runner calls do;
    # runner.housekeep imports tasks lazily like its __init__ does.
    # 626 -> 628 (Phase 4b): tasks.create_dev_task imports services.dev.dependencies
    # lazily (dependencies imports tasks at module level), and runner.housekeep
    # imports dependencies/teams lazily like the tasks import beside it.
    # 628 -> 629 (Bun toolchain, sandbox side): sandbox.prepare_bun_env imports
    # sandbox_bun and setup_guard lazily, as prepare_env/_check_manifests already
    # do for setup_guard: both import sandbox at module level (SandboxUnavailableError).
    # 629 -> 628: services/contradiction.py imports settings at module level.
    # 627 -> 626: services/dev/suggestions.py imports services.dev.tasks at
    # module level (it now also needs the breaker and the automation service).
    # 627 -> 628: services/dev/verifiers.py's _skill_grader imports
    # services.skills.graders lazily (graders imports verifiers), like _proof.
    # 628 -> 629: services/dev/verifiers.py _design_check imports services/design/contrast
    # lazily, like _proof and _skill_grader: contrast imports verifiers' git helpers.
    # 629 -> 632: services/dev/verifiers.py imports services/dev/quality/gates lazily
    # in _quality and in the secrets/dependency checks' gitleaks and osv-scanner
    # layers: gates -> runner -> verifiers is a real cycle (2026-12-04).
    # 632 -> 633: services/dev/model_health.py imports automation.wiring lazily (wiring ->
    # dev.tasks -> model_health is a cycle at module level).
    # 633 -> 634: services/brief.py imports the tool watch's brief_lines inside
    # _tech_watch_lines, like the digest_lines beside it (a section never
    # blocks the brief).
    # 634 -> 635: services/web_research.ask_reader imports runtime.get_lm_client
    # inside the call, as every service does (runtime is never imported at
    # module level from services/).
    "services": 629,
    "storage": 7,
    "tools": 101,
    "watchers": 28,
    # 104 -> 105 (Phase 4a): WorkerSettings.on_startup subscribes the
    # dev-automation notice handler inside its guarded try, like its siblings.
    # 105 -> 106 (Phase 4b): workers.tasks.poll_pr_feedback imports its service
    # inside the job, like every other job in that module.
    # 106 -> 108: workers.tasks.sync_dev_task_prs builds a dispatcher for the hands-free
    # retry inside the job, like the other jobs that dispatch.
    "workers": 108,
}


def _is_life_graph_import(node: ast.AST) -> bool:
    if isinstance(node, ast.Import):
        return any(a.name == "life_graph" or a.name.startswith("life_graph.") for a in node.names)
    if isinstance(node, ast.ImportFrom):
        if node.level:
            return True  # relative: inside the package by definition
        mod = node.module or ""
        return mod == "life_graph" or mod.startswith("life_graph.")
    return False


def _local_imports(tree: ast.AST) -> int:
    count = 0

    def visit(node: ast.AST, in_function: bool) -> None:
        nonlocal count
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                visit(child, True)
            else:
                if in_function and _is_life_graph_import(child):
                    count += 1
                visit(child, in_function)

    visit(tree, False)
    return count


def count_local_imports(root: Path = ROOT) -> Counter[str]:
    counts: Counter[str] = Counter()
    for path in sorted(root.rglob("*.py")):
        rel = path.relative_to(root).parts
        package = rel[0].removesuffix(".py")
        n = _local_imports(ast.parse(path.read_text(encoding="utf-8")))
        if n:
            counts[package] += n
    return counts


def test_function_local_imports_do_not_grow():
    counts = count_local_imports()
    grew = {
        pkg: (BASELINE.get(pkg, 0), n)
        for pkg, n in sorted(counts.items())
        if n > BASELINE.get(pkg, 0)
    }
    assert not grew, (
        "New function-local life_graph imports (package: (baseline, now)). Import at "
        f"module level instead, or justify and raise the baseline: {grew}"
    )


def test_the_baseline_is_lowered_when_imports_go():
    """Keeps the ratchet tight: a removal must also lower the number."""
    counts = count_local_imports()
    stale = {
        pkg: (n, counts.get(pkg, 0))
        for pkg, n in sorted(BASELINE.items())
        if counts.get(pkg, 0) < n
    }
    assert not stale, f"Lower BASELINE in this file (package: (baseline, now)): {stale}"


def test_the_counter_counts_only_function_local_package_imports():
    src = (
        "import life_graph.config\n"  # module level: not counted
        "from life_graph.core import tenant\n"
        "import json\n"
        "def f():\n"
        "    from life_graph.storage import database\n"  # 1
        "    import json\n"  # not life_graph
        "    if True:\n"
        "        import life_graph.runtime\n"  # 2
        "    def g():\n"
        "        from . import sibling\n"  # 3 (relative)
        "class C:\n"
        "    from life_graph import api\n"  # class body, not a function: not counted
        "    async def m(self):\n"
        "        from life_graph.services import lead\n"  # 4
    )
    assert _local_imports(ast.parse(src)) == 4

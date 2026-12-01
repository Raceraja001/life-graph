"""resolve_checks: names_resolve, fixtures_resolve, tests_reliable, and the no_assertion smell.

The real-tool tests run mypy and pytest on a small git repository shaped like life-graph, on
the host (sandbox off, host execution allowed). The parsing and fail-closed tests feed captured
tool output through a fake runner.
"""

from __future__ import annotations

import ast
import shutil
import subprocess
import sys

import pytest

from life_graph.drivers.verify_chain import (
    DEFAULT_VERIFY_CHAIN,
    TESTS_PROOF_CHECKS,
    with_kind_checks,
)
from life_graph.services.dev import change_policy, failure_causes, sandbox
from life_graph.services.dev import resolve_checks as rc
from life_graph.services.dev import verifiers as verifiers_mod
from life_graph.services.dev.verifiers import _assertless_tests, _test_smells, verifier_chain

SNAPSHOT = '''\
"""Memory snapshots."""


def fingerprint(version: int, text: str) -> str:
    return f"{version}:{text}"
'''

RETRIEVAL = '''\
"""Retrieval."""


def provenance_score(m) -> float:
    return 0.5
'''

# The 2026-11-28 night-shift failure: the right name, imported from the wrong module.
HALLUCINATED_TEST = """\
from life_graph.services.memory.snapshot import fingerprint, provenance_score


def test_score():
    assert provenance_score("x") > 0
    assert fingerprint(1, "a")
"""


def _git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    _git(tmp_path, "init", "-q", "-b", "main")
    _git(tmp_path, "config", "user.email", "t@t")
    _git(tmp_path, "config", "user.name", "t")
    mem = tmp_path / "life_graph" / "services" / "memory"
    mem.mkdir(parents=True)
    for pkg in (tmp_path / "life_graph", mem.parent, mem):
        (pkg / "__init__.py").write_text("")
    (mem / "snapshot.py").write_text(SNAPSHOT)
    (mem / "retrieval.py").write_text(RETRIEVAL)
    (tmp_path / "tests" / "unit").mkdir(parents=True)
    (tmp_path / "tests" / "unit" / "test_existing.py").write_text(
        "from life_graph.services.memory.snapshot import fingerprint\n\n"
        "def test_fp():\n    assert fingerprint(1, 'a') == '1:a'\n"
    )
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "base")
    return tmp_path


@pytest.fixture
def host(monkeypatch):
    """Sandbox off, host execution allowed, and this interpreter's tools on PATH."""
    monkeypatch.setattr(sandbox, "enabled", lambda: False)
    monkeypatch.setattr(verifiers_mod.settings, "verifier_allow_host_execution", True)
    bindir = str(__import__("pathlib").Path(sys.executable).parent)
    monkeypatch.setattr(
        rc, "_host_env", lambda: {"PATH": f"{bindir}:/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"}
    )
    monkeypatch.setattr(rc, "_project_python", lambda workdir: sys.executable)
    mypy = shutil.which("mypy", path=bindir) or shutil.which("mypy")
    monkeypatch.setattr(rc, "_project_tool", lambda workdir, tool: mypy if tool == "mypy" else None)
    return mypy


def _write_test(repo, name, body):
    path = repo / "tests" / "unit" / name
    path.write_text(body)
    return path


# ── names_resolve ──


async def test_the_night_shift_import_fails_names_resolve_and_points_at_the_real_definition(
    repo, host
):
    if host is None:
        pytest.skip("mypy is not installed (it is in the dev extra)")
    _write_test(repo, "test_snapshot_score.py", HALLUCINATED_TEST)
    passed, evidence = await rc.names_resolve(repo, {})
    assert passed is False
    assert evidence["cause"] == "nonexistent_api"
    assert evidence["errors"] == [
        "tests/unit/test_snapshot_score.py:1: Module "
        '"life_graph.services.memory.snapshot" has no attribute "provenance_score" [attr-defined]'
    ]
    # The bounce says where the name really lives, so the driver fixes the import.
    assert "life_graph/services/memory/retrieval.py:4" in evidence["definitions"]
    assert "module life_graph.services.memory.retrieval" in evidence["definitions"]
    assert "not in life_graph.services.memory.snapshot" in evidence["definitions"]
    # And it reaches the driver through the bounce text.
    result = verifiers_mod.VerifierResult("names_resolve", passed, evidence)
    text = verifiers_mod.failure_text(result)
    assert "provenance_score" in text and "retrieval.py:4" in text


async def test_names_resolve_passes_a_correct_import(repo, host):
    if host is None:
        pytest.skip("mypy is not installed (it is in the dev extra)")
    _write_test(
        repo,
        "test_ok.py",
        "from life_graph.services.memory.retrieval import provenance_score\n\n"
        "def test_score():\n    assert provenance_score('x') == 0.5\n",
    )
    passed, evidence = await rc.names_resolve(repo, {})
    assert passed is True, evidence
    assert evidence["checked"] == ["tests/unit/test_ok.py"]


async def test_names_resolve_catches_a_made_up_module_attribute_and_undefined_name(repo, host):
    if host is None:
        pytest.skip("mypy is not installed (it is in the dev extra)")
    _write_test(
        repo,
        "test_attr.py",
        "from life_graph.services.memory import snapshot\n\n"
        "def test_attr():\n    assert snapshot.provenance_weight('x') == 1\n\n"
        "def test_undefined():\n    assert normalise_txt('A') == 'a'\n",
    )
    passed, evidence = await rc.names_resolve(repo, {})
    assert passed is False
    joined = "\n".join(evidence["errors"])
    assert 'test_attr.py:4: Module has no attribute "provenance_weight"' in joined
    assert 'test_attr.py:7: Name "normalise_txt" is not defined' in joined
    assert "No definition named `provenance_weight`" in evidence["definitions"]
    assert "fingerprint" in evidence["definitions"]  # what snapshot really defines


async def test_names_resolve_runs_on_a_tests_package_inside_a_plain_tests_dir(repo, host):
    """Task df3c3072: ``tests/unit/__init__.py`` under a ``tests/`` with none made mypy exit 2
    ("Source file found twice under different module names": ``unit`` and ``tests.unit``), so
    the gate was inconclusive on life-graph's own layout. Explicit package bases fix that."""
    if host is None:
        pytest.skip("mypy is not installed (it is in the dev extra)")
    unit = repo / "tests" / "unit"
    (unit / "__init__.py").write_text('"""Unit tests."""\n')
    (unit / "helpers.py").write_text("def make() -> int:\n    return 1\n")
    _write_test(
        repo,
        "test_pkg.py",
        "from tests.unit import helpers\n"
        "from tests.unit.helpers import make\n"
        "from life_graph.services.memory.snapshot import provenance_score\n\n"
        "def test_make():\n    assert make() == helpers.make() and provenance_score\n",
    )
    passed, evidence = await rc.names_resolve(repo, {})
    assert passed is False, evidence  # ran, and found the made-up import
    assert "tests/unit/__init__.py" in evidence["checked"]
    assert evidence["errors"] == [
        "tests/unit/test_pkg.py:3: Module "
        '"life_graph.services.memory.snapshot" has no attribute "provenance_score" [attr-defined]'
    ]


async def test_names_resolve_resolves_a_src_layout_package(tmp_path, host):
    if host is None:
        pytest.skip("mypy is not installed (it is in the dev extra)")
    _git(tmp_path, "init", "-q", "-b", "main")
    pkg = tmp_path / "src" / "pkg"
    pkg.mkdir(parents=True)
    (pkg / "__init__.py").write_text("")
    (pkg / "mod.py").write_text("def real() -> int:\n    return 1\n")
    _git(tmp_path, "config", "user.email", "t@t")
    _git(tmp_path, "config", "user.name", "t")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "base")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_mod.py").write_text("from pkg.mod import fake\n")
    passed, evidence = await rc.names_resolve(tmp_path, {})
    assert passed is False, evidence
    assert evidence["errors"] == [
        'tests/test_mod.py:1: Module "pkg.mod" has no attribute "fake" [attr-defined]'
    ]


def test_parse_name_errors_ignores_other_codes_third_party_modules_and_unchanged_lines(tmp_path):
    out = "\n".join(
        [
            'tests/t.py:1:1: error: Module "life_graph.x" has no attribute "y"  [attr-defined]',
            'tests/t.py:2:1: error: Module "requests" has no attribute "nope"  [attr-defined]',
            'tests/t.py:3:5: error: Argument 1 to "f" has incompatible type  [arg-type]',
            'tests/t.py:9:1: error: Name "old_debt" is not defined  [name-defined]',
            'tests/t.py:4:5: error: "Foo" has no attribute "bar"  [attr-defined]',
        ]
    )
    errors = rc.parse_name_errors(tmp_path, out, {"tests/t.py": {1, 2, 3, 4}}, {"life_graph"})
    assert [(e["where"], e["name"], e["module"]) for e in errors] == [
        ("tests/t.py:1", "y", "life_graph.x")
    ]


async def test_names_resolve_is_unverified_when_mypy_cannot_run(repo, monkeypatch):
    _write_test(repo, "test_x.py", HALLUCINATED_TEST)
    monkeypatch.setattr(sandbox, "enabled", lambda: False)
    monkeypatch.setattr(verifiers_mod.settings, "verifier_allow_host_execution", False)
    passed, evidence = await rc.names_resolve(repo, {})
    assert passed is None and "refused" in evidence["note"]

    async def crashed(*_a, **_k):
        return 2, "mypy: error: INTERNAL ERROR"

    monkeypatch.setattr(rc, "_run_mypy", crashed)
    passed, evidence = await rc.names_resolve(repo, {})
    assert passed is None and evidence["note"] == "mypy exited 2"

    async def timed_out(*_a, **_k):
        raise rc._ToolUnavailableError("mypy timed out after 180s")

    monkeypatch.setattr(rc, "_run_mypy", timed_out)
    passed, evidence = await rc.names_resolve(repo, {})
    assert passed is None and "timed out" in evidence["note"]


async def test_names_resolve_in_the_sandbox_reports_a_missing_mypy_as_unverified(repo, monkeypatch):
    _write_test(repo, "test_x.py", HALLUCINATED_TEST)
    monkeypatch.setattr(sandbox, "enabled", lambda: True)

    async def prepare_env(*_a, **_k):
        return repo

    async def run(argv, workdir, **kw):
        assert "--check-untyped-defs" in argv[2] and argv[-1] == "tests/unit/test_x.py"
        assert kw["timeout"] == rc.NAMES_TIMEOUT
        return sandbox.SandboxResult(0, "@@NOMYPY\n", "")

    monkeypatch.setattr(sandbox, "prepare_env", prepare_env)
    monkeypatch.setattr(sandbox, "run", run)
    passed, evidence = await rc.names_resolve(repo, {})
    assert passed is None and "not installed" in evidence["note"]


async def test_names_resolve_skips_non_python_projects_and_python_free_diffs(repo):
    (repo / "app.ts").write_text("export const x = 1\n")
    assert (await rc.names_resolve(repo, {}))[0] is True
    passed, evidence = await rc.names_resolve(repo, {"sandbox_toolchain": "bun"})
    assert passed is True and evidence["skipped"] is True


async def test_names_resolve_fails_a_syntax_error_without_running_mypy(repo, monkeypatch):
    _write_test(repo, "test_bad.py", "def test_x(:\n    pass\n")

    async def never(*_a, **_k):
        raise AssertionError("mypy must not run")

    monkeypatch.setattr(rc, "_run_mypy", never)
    passed, evidence = await rc.names_resolve(repo, {})
    assert passed is False and "test_bad.py" in evidence["errors"][0]


# ── fixtures_resolve ──


async def test_fixtures_resolve_classifies_a_missing_fixture(repo, host):
    _write_test(
        repo,
        "test_fx.py",
        "def test_fixture(memory_factry):\n    assert memory_factry\n\n"
        "def test_ok(tmp_path):\n    assert tmp_path\n",
    )
    passed, evidence = await rc.fixtures_resolve(repo, {})
    assert passed is False
    assert evidence["cause"] == "missing_fixture"
    assert evidence["problems"][0]["detail"] == "fixture 'memory_factry' not found"
    assert "tests/unit/test_fx.py::test_fixture" in evidence["failing"]
    assert not list(repo.rglob("__pycache__"))  # nothing written into the worktree


async def test_fixtures_resolve_classifies_a_made_up_import(repo, host):
    _write_test(repo, "test_snapshot_score.py", HALLUCINATED_TEST)
    passed, evidence = await rc.fixtures_resolve(repo, {})
    assert passed is False
    assert evidence["cause"] == "nonexistent_api"
    assert "retrieval.py:4" in evidence["hint"]


async def test_fixtures_resolve_passes_good_tests_and_skips_other_toolchains(repo, host):
    _write_test(repo, "test_good.py", "def test_ok(tmp_path):\n    assert tmp_path\n")
    passed, evidence = await rc.fixtures_resolve(repo, {})
    assert passed is True, evidence
    passed, evidence = await rc.fixtures_resolve(repo, {"sandbox_toolchain": "node"})
    assert passed is True and evidence["skipped"] is True


def test_classify_setup_plan_names_each_cause():
    out = "\n".join(
        [
            "E       fixture 'memory_factory' not found",
            ">       available fixtures: capsys, memory_fixture, tmp_path",
            "E   ImportError: cannot import name 'provenance_score' from 'life_graph.x' (/w/x.py)",
            "E   ModuleNotFoundError: No module named 'life_graph.nope'",
            "E   ModuleNotFoundError: No module named 'yaml'",
            "E   AttributeError: module 'life_graph.y' has no attribute 'z'",
        ]
    )
    problems = rc.classify_setup_plan(out, {"life_graph"})
    assert [(p["cause"], p["detail"]) for p in problems] == [
        ("missing_fixture", "fixture 'memory_factory' not found"),
        ("nonexistent_api", "cannot import name 'provenance_score' from 'life_graph.x'"),
        ("nonexistent_api", "module 'life_graph.y' has no attribute 'z'"),
        ("nonexistent_api", "no module named 'life_graph.nope'"),
        ("missing_dependency", "no module named 'yaml'"),
    ]
    assert problems[0]["close"] == ["memory_fixture"]


async def test_fixtures_resolve_is_unverified_on_a_pytest_usage_error(repo, monkeypatch):
    _write_test(repo, "test_x.py", "def test_x():\n    assert 1\n")

    async def usage(*_a, **_k):
        return 4, "ERROR: usage"

    monkeypatch.setattr(rc, "_run_pytest", usage)
    passed, evidence = await rc.fixtures_resolve(repo, {})
    assert passed is None and evidence["note"] == "pytest exited 4"


# ── tests_reliable ──


async def test_tests_reliable_passes_five_clean_runs(repo, host):
    _write_test(repo, "test_stable.py", "def test_ok():\n    assert 1 + 1 == 2\n")
    passed, evidence = await rc.tests_reliable(repo, {})
    assert passed is True, evidence
    assert evidence["exit_codes"] == [0] * rc.RELIABLE_RUNS


async def test_tests_reliable_fails_a_flaky_test(repo, host, tmp_path_factory):
    counter = tmp_path_factory.mktemp("flaky") / "n"
    counter.write_text("0")
    _write_test(
        repo,
        "test_flaky.py",
        "from pathlib import Path\n\n"
        f"P = Path({str(counter)!r})\n\n"
        "def test_sometimes():\n"
        "    n = int(P.read_text()) + 1\n"
        "    P.write_text(str(n))\n"
        "    assert n != 3\n",
    )
    passed, evidence = await rc.tests_reliable(repo, {})
    assert passed is False
    assert evidence["flaky"] is True
    assert evidence["exit_codes"] == [0, 0, 1]
    assert "failed on run 3" in evidence["hint"]


async def test_tests_reliable_in_the_sandbox_uses_one_bounded_loop(repo, monkeypatch):
    _write_test(repo, "test_stable.py", "def test_ok():\n    assert 1\n")
    seen = {}

    async def run_sandboxed(argv, workdir, ctx, timeout):
        seen["argv"], seen["timeout"] = argv, timeout
        return 0, "".join(f"@@RUN {i} 0\n" for i in range(1, 6))

    monkeypatch.setattr(sandbox, "enabled", lambda: True)
    monkeypatch.setattr(rc, "_run_sandboxed", run_sandboxed)
    passed, evidence = await rc.tests_reliable(repo, {})
    assert passed is True
    assert seen["argv"][-1] == "tests/unit/test_stable.py"
    assert "seq 1 5" in seen["argv"][2] and "timeout 120" in seen["argv"][2]
    assert seen["timeout"] == 60 + 5 * rc.RELIABLE_RUN_TIMEOUT


async def test_tests_reliable_runs_bun_with_rerun_each(repo, monkeypatch):
    (repo / "src").mkdir()
    (repo / "src" / "a.test.ts").write_text("test('x', () => {})\n")
    seen = {}

    async def bun_plan(workdir, ctx):
        return "plan"

    async def run(argv, workdir, **kw):
        seen["argv"], seen["deps"] = argv, kw["deps"]
        return sandbox.SandboxResult(1, "", "(fail) x [run 4]")

    monkeypatch.setattr(sandbox, "enabled", lambda: True)
    monkeypatch.setattr(rc, "_bun_plan", bun_plan)
    monkeypatch.setattr(sandbox, "run", run)
    passed, evidence = await rc.tests_reliable(repo, {"sandbox_toolchain": "bun"})
    assert passed is False
    assert seen["argv"] == ["bun", "test", "--rerun-each=5", "./src/a.test.ts"]
    assert seen["deps"] == "plan"
    assert "run 4" in evidence["output"]


async def test_tests_reliable_fails_closed(repo, monkeypatch):
    _write_test(repo, "test_x.py", "def test_x():\n    assert 1\n")
    monkeypatch.setattr(sandbox, "enabled", lambda: False)
    monkeypatch.setattr(verifiers_mod.settings, "verifier_allow_host_execution", False)
    passed, evidence = await rc.tests_reliable(repo, {})
    assert passed is None and "refused" in evidence["note"]
    # A changed test outside the sandbox's test root cannot be run there: not checked.
    passed, evidence = await rc.tests_reliable(
        repo, {"sandbox_test_command": "pytest -q other/unit"}
    )
    assert passed is None and evidence["not_run"] == ["tests/unit/test_x.py"]
    passed, evidence = await rc.tests_reliable(repo, {"sandbox_toolchain": "jvm"})
    assert passed is True and evidence["skipped"] is True


# ── wiring: the chain, the kind checks, the gate, the causes ──


def test_the_gates_are_registered_and_in_the_default_chain():
    assert {"names_resolve", "fixtures_resolve", "tests_reliable"} <= verifier_chain.names
    assert "names_resolve" in DEFAULT_VERIFY_CHAIN and "fixtures_resolve" in DEFAULT_VERIFY_CHAIN


def test_a_tests_only_change_adds_the_tests_proof_checks(repo):
    chain = ["build_ok_diff"]
    assert with_kind_checks(chain, repo) == chain  # nothing changed
    _write_test(repo, "test_new.py", "def test_x():\n    assert 1\n")
    assert with_kind_checks(chain, repo) == ["build_ok_diff", *TESTS_PROOF_CHECKS]
    (repo / "life_graph" / "new.py").write_text("x = 1\n")
    assert with_kind_checks(chain, repo) == chain  # code: CODE_PROOF_CHECKS apply instead


async def test_auto_gate_refuses_a_tests_change_without_its_proof(monkeypatch):
    payload = {
        "change": {"kind": "tests", "files": ["tests/test_a.py"], "review_reasons": []},
        "checks": ["build_ok_diff", "tests_catch_mutants"],
    }
    allowed, reason, _ = await change_policy.auto_gate(None, "t", payload)
    assert allowed is False
    assert reason == "needs review: no proof checks ran for this tests change: tests_reliable"


def test_failure_causes_files_the_resolve_gates_under_their_own_cause():
    verification = [
        {
            "results": [
                {
                    "verifier": "names_resolve",
                    "passed": False,
                    "evidence": {"cause": "nonexistent_api", "errors": ["t.py:1: no attr"]},
                }
            ]
        }
    ]
    out = failure_causes.classify(
        status="failed", error="Verification failed", verification=verification
    )
    assert out["cause"] == "nonexistent_api"
    assert out["detail"] == "t.py:1: no attr"
    fixture = [
        {
            "results": [
                {
                    "verifier": "fixtures_resolve",
                    "passed": False,
                    "evidence": {
                        "cause": "missing_fixture",
                        "problems": [{"detail": "fixture 'x' not found"}],
                    },
                }
            ]
        }
    ]
    out = failure_causes.classify(status="failed", error=None, verification=fixture)
    assert out["cause"] == "missing_fixture" and out["label"] == failure_causes.CAUSES[out["cause"]]


# ── no_assertion smell ──


def test_a_test_that_asserts_nothing_is_a_smell():
    source = "from life_graph.x import f\n\ndef test_calls_only():\n    f()\n"
    smells = _test_smells(source, {"life_graph"})
    assert smells == [
        "line 3: test_calls_only asserts nothing, so it cannot fail for a wrong result"
    ]


def test_assertions_through_raises_mocks_and_helpers_count():
    source = """\
import pytest

def _check(x):
    assert x

def _check_twice(x):
    _check(x)
    _check(x)

def test_helper():
    _check_twice(1)

def test_raises():
    with pytest.raises(ValueError):
        int("x")

def test_mock(m):
    m.assert_called_once_with(1)

class TestCase:
    def test_unittest(self):
        self.assertEqual(1, 1)
"""
    assert _assertless_tests(ast.parse(source)) == []

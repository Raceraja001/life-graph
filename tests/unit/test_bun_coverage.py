"""Diff coverage of TypeScript in a Bun project (services/dev/bun_coverage.py)."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from life_graph.config import settings
from life_graph.drivers.dispatcher import _with_required_checks
from life_graph.services.dev import bun_coverage as bc
from life_graph.services.dev import proof_checks as pc
from life_graph.services.dev import sandbox, sandbox_deps
from life_graph.services.dev.verifiers import _is_test_path

CTX = {"sandbox_toolchain": "bun"}
LCOV = """TN:
SF:src/a.ts
FNF:1
DA:1,1
DA:2,3
DA:3,0
end_of_record
"""


@pytest.fixture
def run(monkeypatch, tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src/a.ts").write_text("const a = 1;\nexport const b = a;\nexport const c = 2;\n")
    (tmp_path / "src/new.ts").write_text("export const x = 1;\n\nexport const y = 2;\n")

    async def deps(*_a):
        return object()

    monkeypatch.setattr(sandbox, "enabled", lambda: True)
    monkeypatch.setattr(sandbox_deps, "deps_mounts", deps)

    async def go(changed, rc=0, lcov=LCOV, empty=(), stdout=None, floor=0.8):
        marks = "".join(f"@@EMPTY ./{f}\n" for f in empty)
        out = f"@@RC {rc}\n{marks}@@LOG\n(fail) it breaks\n\n@@LCOV\n{lcov}"

        async def fake(argv, *_a, **_k):
            go.argv = argv
            return SimpleNamespace(
                stdout=out if stdout is None else stdout, stderr="", returncode=0
            )

        monkeypatch.setattr(sandbox, "run", fake)
        return await bc.measure(tmp_path, CTX, changed, floor)

    return go


async def test_changed_lines_that_ran_pass(run):
    ok, ev = await run({"src/a.ts": {1, 2}})
    assert ok and ev["covered"] == 2
    assert run.argv[-1] == "./src/a.ts"


async def test_a_line_no_test_runs_fails_and_is_named(run):
    ok, ev = await run({"src/a.ts": {2, 3}})
    assert ok is False and ev["uncovered"] == {"src/a.ts": [3]} and "tests" in ev["hint"]


async def test_types_and_comments_do_not_count(run):
    assert (await run({"src/a.ts": {40, 41}}))[0] is True
    assert (await run({"src/types.ts": {1, 2}}, empty=["src/types.ts"]))[0] is True


async def test_a_file_no_test_loads_is_unproven(run):
    ok, ev = await run({"src/a.ts": {1}, "src/new.ts": {1, 2, 3}})
    assert ok is False and ev["uncovered"] == {"src/new.ts": [1, 3]}


async def test_what_cannot_be_measured_is_never_a_pass(run, monkeypatch):
    ok, ev = await run({"src/a.ts": {1}}, rc=1)
    assert ok is False and "it breaks" in ev["output"]
    assert (await run({"src/a.ts": {1}}, lcov=""))[0] is None
    assert (await run({"src/a.ts": {1}}, stdout="killed"))[0] is None
    monkeypatch.setattr(sandbox, "enabled", lambda: False)
    assert (await run({"src/a.ts": {1}}))[0] is None


async def test_a_failure_without_a_failing_test_is_not_blamed_on_the_tests(run):
    ok, ev = await run(
        {"src/a.ts": {1}}, stdout=f"@@RC 1\n@@NOFAIL\n@@LOG\n error: x\n\n@@LCOV\n{LCOV}"
    )
    assert ok is None and "bunfig" in ev["note"]


async def test_a_one_line_function_nobody_called_is_not_a_pass(run, tmp_path):
    (tmp_path / "src/a.ts").write_text("export const f = (n: number) => n * 2;\nconst b = 1;\n")
    some = LCOV.replace("FNF:1", "FNF:2\nFNH:1")
    ok, ev = await run({"src/a.ts": {1, 2}}, lcov=some)
    assert ok is None and ev["unsure"] == {"src/a.ts": [1]}
    assert (await run({"src/a.ts": {2}}, lcov=some))[0] is True
    every = LCOV.replace("FNF:1", "FNF:2\nFNH:2")
    assert (await run({"src/a.ts": {1, 2}}, lcov=every))[0] is True


@pytest.mark.parametrize(
    ("line", "inline"),
    [
        ("const f = (n) => n * 2;", True),
        ("  b: (n) => { return n; },", True),
        ("function f(n) { return n; }", True),
        ("  get(n: number): number { return n; }", True),
        ("const f = (n) => {", False),
        ("  if (n) { return 1; }", False),
        ("  } else if (n) { return 1; }", False),
        ("  return n;", False),
    ],
)
def test_which_lines_hold_a_whole_function(line, inline):
    assert bool(bc._INLINE.search(line)) is inline


async def test_a_file_named_twice_adds_up():
    twice = LCOV + LCOV.replace("DA:3,0", "DA:3,2").replace("SF:", "SF:/work/")
    assert bc.parse_lcov(twice) == {"src/a.ts": {1: 2, 2: 6, 3: 2}}


@pytest.mark.parametrize("name", ["a.test.jsx", "a.spec.tsx", "a.test.mts", "a_test.ts"])
def test_every_test_file_bun_runs_is_a_test(name):
    assert _is_test_path(f"src/{name}") and not _is_test_path("src/contest.ts")


def test_which_files_hold_code():
    assert all(map(bc.is_code, ["a.ts", "a.tsx", "a.mjs", "vite.config.ts"]))
    assert not any(map(bc.is_code, ["a.d.ts", "a.css", "a.json", "a.py"]))


async def test_diff_coverage_uses_it_only_in_a_bun_project(monkeypatch, tmp_path):
    seen = {}

    async def measure(_w, _ctx, changed, floor):
        seen.update(changed=changed, floor=floor)
        return True, {"covered": 1}

    monkeypatch.setattr(pc, "production_files", lambda _w: ["src/a.ts", "src/a.d.ts"])
    monkeypatch.setattr(pc, "changed_lines", lambda _w, _rel: {1})
    monkeypatch.setattr(bc, "measure", measure)
    assert await pc.diff_coverage(tmp_path, {**CTX, "diff_coverage_min": 0.9}) == (
        True,
        {"covered": 1},
    )
    assert seen == {"changed": {"src/a.ts": {1}}, "floor": 0.9}
    assert (await pc.diff_coverage(tmp_path, {}))[0] is None  # as before elsewhere
    monkeypatch.setattr(pc, "production_files", lambda _w: ["src/a.ts", "src/a.css"])
    ok, ev = await pc.diff_coverage(tmp_path, CTX)
    assert ok is None and "src/a.css" in ev["note"]  # nothing vouches for the stylesheet


def test_a_hands_free_project_always_runs_its_proof_checks(monkeypatch):
    proof = ["tests_pass", "diff_coverage", "change_explained"]
    assert not set(proof) & set(_with_required_checks([], {}, "p1"))
    monkeypatch.setattr(settings, "driver_hands_free_projects", "p1")
    assert set(proof) <= set(_with_required_checks([], {}, "p1"))
    assert not set(proof) & set(_with_required_checks([], {}, "p2"))

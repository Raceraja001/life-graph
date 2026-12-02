"""The skills benchmark's project checks, each judged against the run's base commit.

Three verifiers, registered in verifiers.VerifierChain and used by the
benchmark's chain (bench_suite.VERIFY_CHAIN):

- ``check_contrast`` -- race-app's token contrast matrix: the number of
  text/background token pairs below WCAG AA;
- ``check_label_in_name`` -- race-app's WCAG 2.5.3 scanner: the number of JSX
  elements whose aria-label does not contain their visible text;
- ``tests_no_new_failures`` -- the project's tests: the failing test names.

Each counts on the change and on the commit it started from (a real checkout,
ui_geometry.base_checkout) and passes when the change made nothing worse.
Absolute pass/fail did not work: the suite's base commits predate race-app's
checkers, and carry a test that already fails there -- so every run, with or
without a skill, "failed" (first live run, 2026-12-02).

The two checkers run from one pinned race-app commit (:data:`CHECKER_COMMIT`),
read with ``git show`` from the run's own repository and mounted read-only, so
every base is measured by the same code and the agent cannot edit the checker.
They run in the check-phase sandbox (no network, read-only root), like
``tests_pass``. A project without them (or not on Bun) is inconclusive.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from life_graph.services.dev import sandbox, ui_geometry
from life_graph.services.dev.verifiers import _HARDENED_GIT, _bun_plan, _sandboxed_tests

#: race-app 701fa4f: "token contrast matrix + label-in-name check".
CHECKER_COMMIT = "701fa4fd11db027468d86956fc31f3b98e5409f5"
KIT_FILES = (
    "scripts/check-contrast.ts",
    "scripts/contrast/color.ts",
    "scripts/contrast/matrix.ts",
    "scripts/contrast.config.json",
    "scripts/label-in-name/scan.ts",
)
_LABEL_COUNTER = Path(__file__).parent / "checker" / "label-count.ts"
_KIT = "/lgc"
_TIMEOUT = 180
_LABEL_RE = re.compile(r"LG_LABEL_OFFENDERS=(\d+)")
_FAIL_RE = re.compile(r"^\(fail\) (.+?)(?: \[[\d.]+m?s\])?$", re.M)
#: Kept in the verifier evidence (the counts and the first names are what the grade reads).
_MAX_NAMES = 20


class KitUnavailableError(sandbox.SandboxUnavailableError):
    """The pinned checker could not be read from the run's repository."""


def stage_kit(workdir: Path) -> Path:
    """The pinned checker files plus our label counter, in a fresh temp directory."""
    kit = Path(tempfile.mkdtemp(prefix="lg-skill-kit-"))
    try:
        for rel in KIT_FILES:
            proc = subprocess.run(
                [*_HARDENED_GIT, "show", f"{CHECKER_COMMIT}:{rel}"],
                cwd=str(workdir), capture_output=True, timeout=60, check=False,
            )  # fmt: skip
            if proc.returncode != 0:
                raise KitUnavailableError(f"race-app checker {rel} not at {CHECKER_COMMIT[:7]}")
            dest = kit / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(proc.stdout)
        shutil.copyfile(_LABEL_COUNTER, kit / "scripts" / "label-count.ts")
        for p in [kit, *kit.rglob("*")]:
            p.chmod(0o755 if p.is_dir() else 0o644)
    except Exception:
        shutil.rmtree(kit, ignore_errors=True)
        raise
    return kit


def _root_node_modules(plan: Any) -> Path | None:
    for m in getattr(plan, "mounts", ()):
        if m.target == f"{sandbox.WORK}/node_modules":
            return Path(m.source)
    return None


def parse_contrast(output: str) -> int | None:
    """Failing pairs from ``check-contrast.ts --json`` output (None when unreadable)."""
    m = re.search(r'"failures":\s*\[', output)
    if m is None:
        return None
    if re.match(r'"failures":\s*\[\s*\]', output[m.start() :]):
        return 0
    return len(re.findall(r'"pass":\s*false', output))


def parse_label(output: str) -> int | None:
    m = _LABEL_RE.search(output)
    return int(m.group(1)) if m else None


def failing_tests(output: str) -> list[str]:
    """``bun test``'s ``(fail) name [12ms]`` lines, as names."""
    return sorted({m.group(1).strip() for m in _FAIL_RE.finditer(output)})


async def _count(kind: str, tree: Path, ctx: dict, kit: Path) -> int | None:
    plan = await _bun_plan(tree, ctx)
    extra = {kit / "scripts": f"{_KIT}/scripts"}
    modules = _root_node_modules(plan)
    if modules is not None:
        extra[modules] = f"{_KIT}/node_modules"
    if kind == "contrast":
        argv = [
            "bun", f"{_KIT}/scripts/check-contrast.ts",
            "--config", f"{_KIT}/scripts/contrast.config.json", "--root", sandbox.WORK, "--json",
        ]  # fmt: skip
    else:
        argv = ["bun", f"{_KIT}/scripts/label-count.ts", sandbox.WORK]
    result = await sandbox.run(argv, tree, deps=plan, timeout=_TIMEOUT, extra_ro=extra)
    out = f"{result.stdout}\n{result.stderr}"
    return parse_contrast(out) if kind == "contrast" else parse_label(out)


def counted_verdict(name: str, head: int | None, base: int | None) -> tuple[bool | None, dict]:
    """Pass when the change left no more problems than its base had. Pure."""
    if head is None or base is None:
        return None, {"note": f"{name} could not be measured", "head": head, "base": base}
    return head <= base, {"head": head, "base": base, "fixed": max(0, base - head)}


def _verifier(kind: str):
    name = {"contrast": "check:contrast", "label": "check:label-in-name"}[kind]

    async def run(workdir: Path, ctx: dict) -> tuple[bool | None, dict]:
        if not sandbox.bun_toolchain(ctx):
            return None, {"note": f"{name} runs only for a Bun project"}
        try:
            kit = stage_kit(workdir)
        except (KitUnavailableError, OSError, subprocess.SubprocessError) as exc:
            return None, {"note": f"{name} not run: {exc}"}
        try:
            head = await _count(kind, workdir, ctx, kit)
            with ui_geometry.base_checkout(workdir) as base_tree:
                base = await _count(kind, base_tree, ctx, kit)
        except (sandbox.SandboxUnavailableError, ui_geometry.BaseUnavailableError) as exc:
            return None, {"note": f"{name} not run: {exc}"}
        finally:
            shutil.rmtree(kit, ignore_errors=True)
        passed, evidence = counted_verdict(name, head, base)
        return passed, {**evidence, "checker": CHECKER_COMMIT[:7], "sandbox": "docker"}

    run.__name__ = f"_verify_check_{kind}"
    return run


def tests_verdict(head: list[str], base: list[str] | None) -> tuple[bool | None, dict]:
    """Pass when every test failing on the change also failed on its base. Pure."""
    if not head:
        return True, {"failing": 0}
    if base is None:
        return None, {"note": "tests fail, and the base could not be tested", "failing": len(head)}
    new = sorted(set(head) - set(base))
    return not new, {
        "failing": len(head),
        "failing_on_base": len(base),
        "new_failures": new[:_MAX_NAMES],
    }


async def tests_no_new_failures(workdir: Path, ctx: dict) -> tuple[bool | None, dict]:
    """The project's tests on the change, and on its base only when some fail."""
    passed, evidence = await _sandboxed_tests(workdir, ctx)
    if passed is None:
        return None, evidence
    if passed:
        return True, {"failing": 0}
    head = failing_tests(str(evidence.get("stdout") or ""))
    if not head:
        return False, {"note": "tests failed without naming a test", **evidence}
    try:
        with ui_geometry.base_checkout(workdir) as base_tree:
            base_passed, base_ev = await _sandboxed_tests(base_tree, ctx)
    except ui_geometry.BaseUnavailableError as exc:
        return None, {"note": f"tests fail; base not tested: {exc}", "failing": len(head)}
    base = [] if base_passed else failing_tests(str(base_ev.get("stdout") or ""))
    return tests_verdict(head, base if base_passed is not None else None)


def verifier(name: str):
    """The verifier function for *name* (check_contrast, check_label_in_name,
    tests_no_new_failures)."""
    if name == "tests_no_new_failures":
        return tests_no_new_failures
    return _verifier({"check_contrast": "contrast", "check_label_in_name": "label"}[name])

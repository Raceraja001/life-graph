"""Diff coverage for TypeScript and JavaScript in a Bun project (proof_checks.diff_coverage).

Runs the project's whole suite once with Bun's own coverage, in the sandbox, and
compares the changed lines with its report. Bun reports a line only when it holds
code that runs, so types and comments do not count. A file no test loads is not in
the report at all: then every changed line of it is unproven, unless Bun compiles it
to nothing (types only).

Everything read back was made by code the agent wrote. Whatever is missing or cannot
be read is a failure or "could not measure", never a pass.
"""

from __future__ import annotations

import re
from pathlib import Path, PurePosixPath

from life_graph.services.dev import sandbox, sandbox_deps

_CODE = frozenset({".ts", ".tsx", ".js", ".jsx", ".mts", ".cts", ".mjs", ".cjs"})
_TIMEOUT = 600
_MAX_FILES = 60
HINT = (
    "Add or extend tests that run the lines you changed, so the change is proven, "
    "not just plausible."
)
# $@ = the changed files. EMPTY: compiles to nothing. rm: only this run's report counts.
_SCRIPT = (
    "rm -rf /tmp/lgcov; bun test --parallel=4 --coverage --coverage-reporter=lcov "
    '--coverage-dir=/tmp/lgcov > /tmp/lgcov.txt 2>&1; echo "@@RC $?"; '
    'for f in "$@"; do if js=$(bun build --no-bundle "$f" 2>/dev/null) && '
    '[ -z "$(printf %s "$js" | grep -vE \'^[[:space:]]*(//.*|export \\{ *\\};?)?$\')" ]; '
    'then echo "@@EMPTY $f"; fi; done; echo "@@LOG"; '
    "grep -E '^\\(fail\\)' /tmp/lgcov.txt | sort -u | head -c 1000; "
    "grep -B8 -A6 '^error:' /tmp/lgcov.txt | head -c 1800; "
    'echo; echo "@@LCOV"; cat /tmp/lgcov/lcov.info 2>/dev/null'
)


def is_code(rel: str) -> bool:
    """A TypeScript/JavaScript file that can hold running code (not ``.d.ts``)."""
    p = PurePosixPath(rel)
    return p.suffix.lower() in _CODE and not p.name.endswith((".d.ts", ".d.mts", ".d.cts"))


def parse_lcov(text: str) -> dict[str, dict[int, int]]:
    """``{file: {line: times run}}``; a file named twice adds up."""
    out: dict[str, dict[int, int]] = {}
    lines: dict[int, int] | None = None
    for row in text.splitlines():
        if row.startswith("SF:"):
            lines = out.setdefault(row[3:].strip().removeprefix("/work/"), {})
        elif row == "end_of_record":
            lines = None
        elif lines is not None and (m := re.match(r"DA:(\d+),(\d+)", row)):
            lines[int(m[1])] = lines.get(int(m[1]), 0) + int(m[2])
    return out


def _source_lines(workdir: Path, rel: str, changed: set[int]) -> set[int]:
    """The changed lines that are not blank: what counts in a file no test loads."""
    try:
        text = (workdir / rel).read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return set()  # deleted: nothing left to run
    return {n for n in changed if 0 < n <= len(text) and text[n - 1].strip()}


async def measure(
    workdir: Path, ctx: dict, changed: dict[str, set[int]], floor: float
) -> tuple[bool | None, dict]:
    """Whether at least *floor* of the *changed* lines (per file) ran in a test."""
    files = sorted(changed)
    if len(files) > _MAX_FILES:
        return None, {"note": f"{len(files)} files changed; too many to measure at once"}
    if not sandbox.enabled():
        return None, {"note": "diff coverage needs the docker sandbox"}
    try:
        plan = await sandbox_deps.deps_mounts(ctx, workdir)
        if plan is None:
            return None, {"note": "the project's packages could not be prepared"}
        res = await sandbox.run(
            ["sh", "-c", _SCRIPT, "sh", *(f"./{f}" for f in files)],
            workdir,
            deps=plan,
            timeout=int(ctx.get("sandbox_test_timeout") or _TIMEOUT),
        )
    except sandbox.SandboxUnavailableError as exc:
        return None, {"note": str(exc)}
    head, found, lcov = res.stdout.partition("\n@@LCOV\n")
    status, _, log = head.partition("\n@@LOG\n")
    rc = re.match(r"@@RC (\d+)", status)
    if rc is None or not found:
        return None, {"note": "the coverage run did not finish", "output": res.stderr[-500:]}
    if rc[1] != "0":
        return False, {
            "problems": [f"the test suite fails (exit {rc[1]})"],
            "output": log[:3000],
            "hint": "Make these tests pass first.",
        }
    report = parse_lcov(lcov)
    if not report:
        return None, {"note": "coverage report could not be read"}
    empty = set(re.findall(r"^@@EMPTY \./(.+)$", status, re.MULTILINE))
    total = covered = 0
    uncovered: dict[str, list[int]] = {}
    for rel in files:
        ran = report.get(rel)
        if ran is not None:
            lines = changed[rel] & set(ran)
            hit = {n for n in lines if ran[n] > 0}
        elif rel in empty:
            continue
        else:
            lines, hit = _source_lines(workdir, rel, changed[rel]), set()
        total += len(lines)
        covered += len(hit)
        if lines - hit:
            uncovered[rel] = sorted(lines - hit)[:30]
    if total == 0:
        return True, {"note": "no executable lines changed"}
    ratio = covered / total
    evidence: dict = {
        "covered": covered, "changed_lines": total, "ratio": round(ratio, 3), "required": floor,
    }  # fmt: skip
    if ratio < floor:
        evidence["uncovered"] = uncovered
        evidence["hint"] = HINT
    return ratio >= floor, evidence

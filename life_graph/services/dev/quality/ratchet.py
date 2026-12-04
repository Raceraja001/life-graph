"""What a change introduced: head vs base, per touched file (pure, no I/O).

Every function compares the probe's head and base results for the files a
change touched and returns only what got worse; what was already there is
debt, counted in the summary but never a failure. Findings are dicts with
``file``, ``line`` and ``message`` (:func:`render` turns them into the
``path:line: message`` lines the driver reads on a bounce).
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from life_graph.services.dev.quality.config import is_test_path

if TYPE_CHECKING:
    from life_graph.services.dev.quality.config import QualityConfig

MAX_FINDINGS = 20
#: Licence names osv-scanner reports when deps.dev has no SPDX id for a package.
UNKNOWN_LICENCES = frozenset({"non-standard", "unknown", ""})


@dataclass
class Verdict:
    findings: list[dict[str, Any]] = field(default_factory=list)
    summary: dict[str, Any] = field(default_factory=dict)

    @property
    def worse(self) -> bool:
        return bool(self.findings)


def render(findings: list[dict[str, Any]]) -> list[str]:
    out = []
    for f in findings[:MAX_FINDINGS]:
        where = f"{f['file']}:{f['line']}" if f.get("line") else f["file"]
        out.append(f"{where}: {f['message']}")
    if len(findings) > MAX_FINDINGS:
        out.append(f"... and {len(findings) - MAX_FINDINGS} more")
    return out


# ── security patterns ─────────────────────────────────────


def security(head: list[dict], base: list[dict]) -> Verdict:
    """Semgrep findings at head beyond those at base, matched by (rule, file,
    source fingerprint): a finding that only moved is not new. Test files are skipped."""
    head = [r for r in head if not is_test_path(r["path"])]
    base_count = Counter((r["rule"], r["path"], r["fp"]) for r in base)
    new = []
    for r in head:
        key = (r["rule"], r["path"], r["fp"])
        if base_count[key] > 0:
            base_count[key] -= 1
            continue
        new.append(
            {"file": r["path"], "line": r["line"], "message": f"{r['message']} [{r['rule']}]"}
        )
    return Verdict(new, {"new": len(new), "existing": len(base), "at_head": len(head)})


# ── complexity ────────────────────────────────────────────


def _by_file(rows: list[dict]) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for r in rows:
        out.setdefault(r["path"], []).append(r)
    return out


def _excess(rows: list[dict], limit: int, key: str) -> int:
    return sum(max(0, r[key] - limit) for r in rows)


def _previous(base_rows: list[dict], name: str, key: str) -> int | None:
    """The same-named function's value at base (the largest, if the name repeats)."""
    values = [r[key] for r in base_rows if r["name"] == name]
    return max(values) if values else None


def complexity(head: list[dict], base: list[dict], files: list[str], limit: int) -> Verdict:
    """Per touched file: the max per-function cyclomatic complexity may not rise
    above max(limit, base max), and the total over the limit may not grow.
    Findings name each function over the limit that is new or got worse."""
    h, b = _by_file(head), _by_file(base)
    findings, files_worse = [], []
    debt = 0
    for path in files:
        hr, br = h.get(path, []), b.get(path, [])
        h_max = max((r["ccn"] for r in hr), default=0)
        b_max = max((r["ccn"] for r in br), default=0)
        h_exc, b_exc = _excess(hr, limit, "ccn"), _excess(br, limit, "ccn")
        debt += b_exc
        if h_exc <= b_exc and h_max <= max(limit, b_max):
            continue
        files_worse.append(path)
        for r in hr:
            if r["ccn"] <= limit:
                continue
            before = _previous(br, r["name"], "ccn")
            if before is None or r["ccn"] > before:
                was = "new" if before is None else f"was {before}"
                findings.append(
                    {
                        "file": path,
                        "line": r["line"],
                        "message": f"{r['name']} has cyclomatic complexity {r['ccn']} "
                        f"(limit {limit}, {was}); split it into smaller functions",
                    }
                )
        if not any(f["file"] == path for f in findings):
            findings.append(
                {
                    "file": path,
                    "line": None,
                    "message": f"complexity over the limit grew from {b_exc} to {h_exc} "
                    f"(max {b_max} -> {h_max}, limit {limit})",
                }
            )
    return Verdict(findings, {"files_worse": files_worse, "existing_excess": debt})


# ── size ──────────────────────────────────────────────────


def size(
    head: list[dict],
    base: list[dict],
    head_lines: dict[str, int],
    base_lines: dict[str, int],
    files: list[str],
    cfg: QualityConfig,
) -> Verdict:
    """Function length and file length: over the limit is a finding only when
    the function or file is new or grew. A file already over its limit may shrink."""
    h, b = _by_file(head), _by_file(base)
    limit = cfg.function_lines
    findings: list[dict[str, Any]] = []
    debt_fn = debt_files = 0
    for path in files:
        br = b.get(path, [])
        debt_fn += sum(1 for r in br if r["length"] > limit)
        for r in h.get(path, []):
            if r["length"] <= limit:
                continue
            before = _previous(br, r["name"], "length")
            if before is None or r["length"] > before:
                was = "new" if before is None else f"was {before}"
                findings.append(
                    {
                        "file": path,
                        "line": r["line"],
                        "message": f"{r['name']} is {r['length']} lines "
                        f"(limit {limit}, {was}); extract helpers",
                    }
                )
        file_limit = cfg.file_limit(path)
        now, before_lines = head_lines.get(path), base_lines.get(path)
        if file_limit is None or now is None:
            continue
        if before_lines is not None and before_lines > file_limit:
            debt_files += 1
        if now > file_limit and (before_lines is None or now > before_lines):
            was = "new file" if before_lines is None else f"was {before_lines}"
            findings.append(
                {
                    "file": path,
                    "line": None,
                    "message": f"file is {now} lines (limit {file_limit}, {was}); "
                    "split it, and never grow a file that is already over the limit",
                }
            )
    return Verdict(
        findings, {"existing_long_functions": debt_fn, "existing_long_files": debt_files}
    )


# ── duplication ───────────────────────────────────────────


def _dup_lines(clones: list[dict], path: str) -> int:
    n = 0
    for c in clones:
        if c["a"] == path:
            n += c["lines"]
        if c["b"] == path:
            n += c["lines"]
    return n


def duplication(head: list[dict], base: list[dict], files: list[str]) -> Verdict:
    """Per touched file, duplicated lines (clones with any file) may not grow.
    Findings name each clone of a file that got worse, with both locations."""
    findings, worse = [], []
    for path in files:
        h_n, b_n = _dup_lines(head, path), _dup_lines(base, path)
        if h_n <= b_n:
            continue
        worse.append(path)
        for c in head:
            if path not in (c["a"], c["b"]):
                continue
            mine, other = ("a", "b") if c["a"] == path else ("b", "a")
            findings.append(
                {
                    "file": path,
                    "line": c[f"{mine}_start"],
                    "message": f"{c['lines']} lines duplicate {c[other]}:"
                    f"{c[f'{other}_start']}-{c[f'{other}_end']}; reuse or extract "
                    "the shared code instead of copying it",
                }
            )
    return Verdict(
        findings,
        {
            "files_worse": worse,
            "duplicated_lines_head": sum(_dup_lines(head, p) for p in files),
            "duplicated_lines_base": sum(_dup_lines(base, p) for p in files),
        },
    )


# ── architecture rules, dependencies ──────────────────────


def new_items(head: list[str], base: list[str]) -> list[str]:
    """Items at head beyond their count at base (a multiset difference)."""
    left = Counter(base)
    out = []
    for item in head:
        if left[item] > 0:
            left[item] -= 1
        else:
            out.append(item)
    return out


def architecture(head: list[str], base: list[str]) -> Verdict:
    new = new_items(head, base)
    findings = [
        {"file": item.split(": ", 1)[-1].split(" -> ")[0], "line": None,
         "message": f"breaks architecture rule {item}"}
        for item in new
    ]  # fmt: skip
    return Verdict(findings, {"new": len(new), "existing": len(base)})


def dependencies(head: dict, base: dict) -> Verdict:
    """New vulnerable packages and new licence violations (osv-scanner)."""

    def vkey(v: dict) -> str:
        return f"{v['package']}@{v['version']} {v['id']}"

    def lkey(v: dict) -> str:
        return f"{v['package']}@{v['version']} {v['licence']}"

    findings = []
    for v in head.get("vulns") or []:
        if vkey(v) not in {vkey(x) for x in base.get("vulns") or []}:
            findings.append(
                {"file": v.get("file") or "lockfile", "line": None,
                 "message": f"{v['package']} {v['version']} has known vulnerability {v['id']}; "
                 "use a fixed version"}
            )  # fmt: skip
    unknown = 0
    for v in head.get("licences") or []:
        if str(v.get("licence", "")).lower() in UNKNOWN_LICENCES:
            # deps.dev could not name it (e.g. idna, typing-extensions): counted, not failed.
            unknown += 1
            continue
        if lkey(v) not in {lkey(x) for x in base.get("licences") or []}:
            findings.append(
                {"file": v.get("file") or "lockfile", "line": None,
                 "message": f"{v['package']} {v['version']} is licensed {v['licence']}, "
                 "which is not on the project's allowed licence list"}
            )  # fmt: skip
    return Verdict(
        findings,
        {
            "vulns_head": len(head.get("vulns") or []),
            "vulns_base": len(base.get("vulns") or []),
            "licence_issues_head": len(head.get("licences") or []) - unknown,
            "licence_unknown_head": unknown,
        },
    )

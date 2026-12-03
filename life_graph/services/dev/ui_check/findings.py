"""What ``ui_check/check.cjs`` found: parse, compare with the base, format.

Shared by the ``ui_geometry`` verifier (services/dev/ui_geometry.py) and the
in-run ``ui-check`` CLI (ui_check/cli.py), which runs inside the agent's
container. So this module is standard library only: the task runtime mounts a
copy of it read-only next to ``cli.py``, where ``life_graph`` is not installed.
"""

from __future__ import annotations

import json
from collections import Counter
from typing import Any

try:  # in the repository
    from life_graph.services.dev.ui_check import quality
except ImportError:  # in the container: the staged copy next to this file
    import quality  # type: ignore[no-redef]

RESULT_MARK = "UI_CHECK_RESULT "
MAX_LINES = 40

CHECK_LABELS = {
    "overflow": "page scrolls sideways",
    "offscreen": "off-screen",
    "tap_target": "tap target too small",
    "clipped_text": "text cut off",
    "axe": "accessibility",
    "console": "console error",
    "render": "could not render",
}


def check_label(check: str) -> str:
    """The human label of a check; ``design:<rule>`` checks (ui_check/quality.py) read
    ``design: <what the rule names>``."""
    if check in CHECK_LABELS:
        return CHECK_LABELS[check]
    return quality.label(check) or check


def parse_result(stdout: str) -> dict[str, Any] | None:
    """The check's ``UI_CHECK_RESULT`` line as a dict, or None when absent or unreadable."""
    for line in reversed(stdout.splitlines()):
        if line.startswith(RESULT_MARK):
            try:
                data = json.loads(line[len(RESULT_MARK) :])
            except ValueError:
                return None
            return data if isinstance(data, dict) else None
    return None


def _key(f: dict[str, Any]) -> tuple[str, str, str, str]:
    """A finding's identity across before/after: route, viewport, check and the
    stable key check.cjs built (rule id, role, stable attributes; never text,
    labels, dates or positions). Older results without one fall back to the
    element description."""
    ident = f.get("key") or f.get("element")
    return (str(f.get("route")), str(f.get("viewport")), str(f.get("check")), str(ident))


def findings_of(result: dict[str, Any]) -> list[dict[str, Any]]:
    return [f for r in result.get("renders") or [] for f in r.get("findings") or []]


def dropped_of(result: dict[str, Any]) -> int:
    """Findings the check had to leave out (past its per-render cap)."""
    return sum(int(r.get("dropped") or 0) for r in result.get("renders") or [])


def _loose_key(f: dict[str, Any]) -> tuple[str, str, str, str]:
    """:func:`_key` without the landmark context (``main > `` in ``axe|rule|main > p``).

    Giving a landmark an id, or wrapping content in one, changes the context
    of every element inside it although none of their problems changed: race-
    app task 77cd6288 (2026-12-01) gave the sidebar's ``<aside>`` an id for
    aria-controls, its 56 known tap targets all read as new, and the agent
    went out of scope "fixing" them."""
    route, viewport, check, ident = _key(f)
    head, sep, tail = ident.rpartition("|")
    leaf = tail.rsplit(" > ", 1)[-1]
    return (route, viewport, check, f"{head}{sep}{leaf}")


def new_findings(after: list[dict], before: list[dict]) -> tuple[list[dict], list[dict]]:
    """``(introduced, known)`` by stable key *and count*: with three alike
    problems on the base and two after the change, both are known; with three
    and four, one is introduced. Matching by count keeps a partial fix from
    surfacing the untouched ones as new.

    Two passes: the full key first, then what is left on both sides by the key
    without its landmark context (:func:`_loose_key`), so a change to a
    landmark does not re-key everything inside it."""
    budget = Counter(_key(f) for f in before)
    unmatched: list[dict] = []
    known: list[dict] = []
    for f in after:
        k = _key(f)
        if budget[k] > 0:
            budget[k] -= 1
            known.append(f)
        else:
            unmatched.append(f)
    loose: Counter = Counter()
    for f in before:
        k = _key(f)
        if budget[k] > 0:
            budget[k] -= 1
            loose[_loose_key(f)] += 1
    introduced: list[dict] = []
    for f in unmatched:
        k = _loose_key(f)
        if loose[k] > 0:
            loose[k] -= 1
            known.append(f)
        else:
            introduced.append(f)
    return introduced, known


def counts_by_check(findings: list[dict[str, Any]]) -> dict[str, int]:
    return dict(sorted(Counter(str(f.get("check")) for f in findings).items()))


def format_findings(findings: list[dict[str, Any]], limit: int = MAX_LINES) -> str:
    """One line per problem, merged across the viewports it shows up in:
    ``- tap target too small: button.save "Save" (31x31px) on home at 390px dark,
    390px light: under 44x44px on a phone``."""
    merged: dict[tuple, dict[str, Any]] = {}
    for f in findings:
        k = (f.get("route"), f.get("check"), f.get("element"), f.get("size"), f.get("detail"))
        entry = merged.setdefault(k, {**f, "viewports": []})
        if str(f.get("viewport")) not in entry["viewports"]:
            entry["viewports"].append(str(f.get("viewport")))
    lines = []
    for f in list(merged.values())[:limit]:
        label = check_label(str(f.get("check")))
        size = f" ({f['size']})" if f.get("size") else ""
        lines.append(
            f"- {label}: {f.get('element')}{size} on {f.get('route')} at "
            f"{', '.join(f['viewports'])}: {f.get('detail')}"
        )
    if len(merged) > limit:
        lines.append(f"- ... and {len(merged) - limit} more")
    return "\n".join(lines)

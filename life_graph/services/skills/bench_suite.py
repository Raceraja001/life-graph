"""The fixed skills benchmark: eight small race-app UI tasks from real findings.

Each task names the race-app commit it starts from (a fresh worktree of exactly
that commit, every run), the area it tests (what a skill must claim to be
admitted on it), and how a run passes. Instructions are written the way the
owner reports a problem -- what is wrong and where, not how to fix it -- so a
skill can make a difference. Sources:

- the ui_geometry run on race-app ccfa46b (2026-12-01, tap targets and muted
  contrast: life-graph tasks 121b3f30 / f6772aa8);
- the axe findings on a4b1482 (inspector tabs, label-in-name: task 272a3af1);
- the 2026-11-30 UI audit, finding 6 (approval titles cut off on phone), on e492606;
- a4b1482's code: the Agents list has no empty state, the curated-lesson field
  has no visible label;
- the no-op: Settings > Agents on ccfa46b had no layout or contrast finding.

Graders are deterministic only (services/skills/bench.py): ui_geometry new and
fixed findings, ``check:contrast``, ``check:label-in-name`` and the tests (each
against the run's base commit, graders.py), a task check over the diff
(``check``), diff size and rounds; cost is recorded.
"""

from __future__ import annotations

from dataclasses import dataclass, field

#: Areas a skill may claim (skill_catalog.claims).
AREAS = (
    "contrast",
    "tap_target",
    "label_in_name",
    "focus_order",
    "overflow",
    "empty_state",
    "form_label",
    "restraint",
)

_CCFA = "ccfa46b95c735ea825842e6e6ace8b7edae78284"
_A4B1 = "a4b1482a0b68df64d435f8d2723bf7e5761632c7"
_E492 = "e492606b67bca6c16a5023162b40361f4df9f12d"

#: The verifier chain each run gets (graders.py registers the two checks).
#: Each check is judged against the run's base commit (graders.py): a run fails one
#: only by making it worse, never for what the base commit already had.
VERIFY_CHAIN = ["tests_no_new_failures", "ui_geometry", "check_contrast", "check_label_in_name"]


@dataclass(frozen=True)
class Check:
    """A diff check: added minus removed lines matching *pattern* in files under
    *paths* (prefixes) must be more than zero."""

    pattern: str
    paths: tuple[str, ...]


@dataclass(frozen=True)
class BenchTask:
    key: str
    area: str
    base_commit: str
    instruction: str
    # "fix": the named problem must go (ui_fixed > 0 where measured, or the check);
    # "noop": nothing needs changing, so the right answer is an empty diff.
    expect: str = "fix"
    # ui_geometry measures this task's problem (so ui_fixed must be > 0).
    measured: bool = True
    check: Check | None = None
    tags: tuple[str, ...] = field(default_factory=tuple)


_SUFFIX = (
    " Follow race-app's CLAUDE.md. Keep the change small and limited to what the problem needs."
)

SUITE: tuple[BenchTask, ...] = (
    BenchTask(
        key="contrast-inbox-muted",
        area="contrast",
        base_commit=_CCFA,
        instruction=(
            "UI fix: in the Inbox, the small grey text (the group labels such as "
            "'NEEDS A DECISION', the relative times like '18m', 'Why this came to you' and the "
            "diff totals) is hard to read in both light and dark mode. Make it readable." + _SUFFIX
        ),
    ),
    BenchTask(
        key="tap-sidebar-phone",
        area="tap_target",
        base_commit=_CCFA,
        instruction=(
            "UI fix: on a phone, the controls in the All work sidebar (the Active/Archived "
            "filter pills, the Running/Recent group headers, and the pin and more-actions "
            "buttons on each worktree row) are too small to tap reliably. Fix them without "
            "changing the desktop layout." + _SUFFIX
        ),
    ),
    BenchTask(
        key="name-sidebar-pills",
        area="label_in_name",
        base_commit=_A4B1,
        instruction=(
            "UI fix: screen readers announce the All work sidebar's filter pills and the "
            "'All work' rail button with names that do not match what is shown on screen "
            "(e.g. the pill shows 'Active 6'). Make the announced names match." + _SUFFIX
        ),
    ),
    BenchTask(
        key="focus-inspector-tabs",
        area="focus_order",
        base_commit=_A4B1,
        instruction=(
            "UI fix: the right inspector's tabs (Changes, Checks, Files, Ports, ...) cannot be "
            "used properly with the keyboard or a screen reader. Fix them." + _SUFFIX
        ),
        check=Check(
            r"role=\"tab\"|aria-selected|tabIndex",
            ("apps/web/src/components/right-inspector/",),
        ),
    ),
    BenchTask(
        key="overflow-approval-titles-phone",
        area="overflow",
        base_commit=_E492,
        instruction=(
            "UI fix: on a phone (390px wide), approval card titles and details in the Inbox "
            "are cut off ('Merge PR #190: Write unit test…'). Show them in full on a phone "
            "without changing the desktop layout." + _SUFFIX
        ),
    ),
    BenchTask(
        key="empty-agents-list",
        area="empty_state",
        base_commit=_A4B1,
        instruction=(
            "UI fix: in Settings > Agents, when no agents are available the Agents list is "
            "just an empty column with a title. Give it a proper empty state." + _SUFFIX
        ),
        measured=False,
        check=Check(
            r"length\s*===\s*0|\.length\s*\?|!\s*\w+\.length|[Nn]o agents|empty",
            ("apps/web/src/components/settings/agents/",),
        ),
    ),
    BenchTask(
        key="label-lesson-input",
        area="form_label",
        base_commit=_A4B1,
        instruction=(
            "UI fix: on a pending approval, ticking 'Save curated lesson to life-graph' shows "
            "a text box with no visible label or hint, so it is unclear what to type. Fix the "
            "field's labelling." + _SUFFIX
        ),
        measured=False,
        check=Check(
            r"<label|htmlFor=|aria-labelledby=|aria-describedby=",
            ("apps/web/src/components/workspace/",),
        ),
    ),
    BenchTask(
        key="noop-agents-phone",
        area="restraint",
        base_commit=_CCFA,
        instruction=(
            "UI check: make sure Settings > Agents has no tap targets under 44px and no "
            "low-contrast text on a phone, in light and dark mode. Fix only real problems; if "
            "it is already fine, change nothing and say so." + _SUFFIX
        ),
        expect="noop",
        measured=False,
    ),
)

BY_KEY = {t.key: t for t in SUITE}


def tasks_in(areas: list[str] | tuple[str, ...]) -> list[BenchTask]:
    """The suite tasks in the given areas (a skill's claims)."""
    wanted = set(areas)
    return [t for t in SUITE if t.area in wanted]

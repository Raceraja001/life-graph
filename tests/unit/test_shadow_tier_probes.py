"""Shadow-tier probes: fixed requests with the tier the shadow picker must give.

race-app docs/research/2026-11-29-router-v2/04-decision.md, item 3. The
pattern (a fixed set of probe requests with expected decisions, checked
without calling any model) is vllm-project/semantic-router's
``recipes/agent`` probes (Apache-2.0); stripping harness reminder blocks
before scoring is LiteLLM's complexity_router (MIT). Ideas only: no code is
copied from either. ``shadow_tier`` routes nothing; these probes pin what it
*would* pick, so a change to the picker shows up as a probe diff.
"""

from __future__ import annotations

import pytest

from life_graph.drivers import escalation as esc

LONG = "Refactor the retry loop so it backs off exponentially. " * 12  # > 600 chars
REMINDER = "<system-reminder>\n" + ("Remember the house rules. " * 40) + "\n</system-reminder>"
PATHS_REMINDER = "<system-reminder>see a/b.py, c/d.py and e/f.py</system-reminder>"
NOTES = (
    "--- NOTES FROM YOUR TEAMMATES (same plan) ---\n"
    "- api/routes.py now exports list_items\n- web/app.tsx renders it\n- db/models.py too\n"
    "--- END OF TEAMMATES' NOTES ---"
)
FAILURE = (
    "--- WHY THE PREVIOUS ATTEMPT FAILED ---\n"
    "This task was tried before and failed: tests in a/x.py, b/y.py, c/z.py failed\n"
    "Avoid that failure this time.\n--- END OF PREVIOUS ATTEMPT ---"
)

# (probe id, instruction, task_type, protected, failed_before, tier, first reason)
PROBES = [
    ("plain-fix", "Fix the typo in the README", "code", False, False, "cheap", "default"),
    ("one-file", "fix the bug in app/x.py", "code", False, False, "cheap", "default"),
    ("two-files", "touch a/b.py and c/d.py", "code", False, False, "cheap", "default"),
    ("three-files", "touch a/b.py, c/d.py and e/f.py", "code", False, False, "balanced",
     "long or multi-file code task"),
    ("four-files", "edit a.py b.py c.py d.py", "bugfix", False, False, "balanced",
     "long or multi-file code task"),
    ("long-code", LONG, "code", False, False, "balanced", "long or multi-file code task"),
    ("long-refactor", LONG, "refactor", False, False, "balanced", "long or multi-file code task"),
    ("long-feature", LONG, "feature", False, False, "balanced", "long or multi-file code task"),
    ("long-code-change", LONG, "code_change", False, False, "balanced",
     "long or multi-file code task"),
    ("long-research", LONG, "research", False, False, "cheap", "default"),
    ("multi-file-research", "read a/b.py, c/d.py and e/f.py", "research", False, False, "cheap",
     "default"),
    ("long-general", LONG, "general", False, False, "cheap", "default"),
    ("protected", "fix it", "code", True, False, "best", "protected path"),
    ("failed-before", "fix it", "code", False, True, "best", "failed before"),
    ("both", "fix it", "code", True, True, "best", "protected path"),
    ("protected-research", "look", "research", True, False, "best", "protected path"),
    ("failed-before-long", LONG, "code", False, True, "best", "failed before"),
    ("empty", "", "code", False, False, "cheap", "default"),
    ("none", None, "code", False, False, "cheap", "default"),
    ("url-not-path", "see https://example.com/a/b/c and http://x.io/y/z", "code", False, False,
     "cheap", "default"),
    ("dotfiles", "update .env, .gitignore and .github/workflows/ci.yml", "code", False, False,
     "balanced", "long or multi-file code task"),
    ("repeat-path", "a/b.py a/b.py a/b.py", "code", False, False, "cheap", "default"),
    # Harness and team blocks are not the task (stripped before scoring).
    ("reminder-padding", f"Fix the typo in the README\n{REMINDER}", "code", False, False,
     "cheap", "default"),
    ("reminder-paths", f"fix app/x.py {PATHS_REMINDER}", "code", False, False, "cheap",
     "default"),
    ("reminder-attrs", '<system-reminder kind="x">a/b.py c/d.py e/f.py</system-reminder> fix it',
     "code", False, False, "cheap", "default"),
    ("command-block", "<command-name>/x</command-name><command-args>a/b.py c/d.py e/f.py"
     "</command-args> fix the typo", "code", False, False, "cheap", "default"),
    ("team-notes", f"Add the list endpoint\n\n{NOTES}", "code", False, False, "cheap", "default"),
    ("retry-failure", f"Add the parser\n\n{FAILURE}", "code", False, False, "cheap", "default"),
    ("retry-and-notes", f"Add the parser\n\n{FAILURE}\n\n{NOTES}\n{REMINDER}", "code", False,
     False, "cheap", "default"),
    ("real-paths-survive", f"edit a/b.py, c/d.py and e/f.py\n{REMINDER}", "code", False, False,
     "balanced", "long or multi-file code task"),
    ("long-survives", f"{LONG}\n{NOTES}", "code", False, False, "balanced",
     "long or multi-file code task"),
]  # fmt: skip


@pytest.mark.parametrize(
    ("instruction", "task_type", "protected", "failed_before", "tier", "reason"),
    [p[1:] for p in PROBES],
    ids=[p[0] for p in PROBES],
)
def test_shadow_tier_probe(instruction, task_type, protected, failed_before, tier, reason):
    got, reasons = esc.shadow_tier(
        instruction=instruction,
        task_type=task_type,
        protected=protected,
        failed_before=failed_before,
    )
    assert (got, reasons[0]) == (tier, reason)


def test_there_are_about_thirty_probes_with_unique_ids():
    ids = [p[0] for p in PROBES]
    assert len(ids) >= 30 and len(set(ids)) == len(ids)


def test_strip_harness_blocks_keeps_the_task():
    text = f"Fix app/x.py\n{REMINDER}\n{NOTES}\n{FAILURE}\nand say why"
    out = esc.strip_harness_blocks(text)
    assert out.startswith("Fix app/x.py") and out.endswith("and say why")
    assert "system-reminder" not in out and "TEAMMATES" not in out and "PREVIOUS" not in out
    # A dashed line that is not a block, and unknown tags, stay.
    assert esc.strip_harness_blocks("a --- b ---\nc") == "a --- b ---\nc"
    assert esc.strip_harness_blocks("<div>x</div>") == "<div>x</div>"
    assert esc.strip_harness_blocks(None) == ""

"""The paired skills benchmark (services/skills/bench.py): grading, admission,
classification, the decision rule and the scheduler's caps. All pure."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from life_graph.config import settings
from life_graph.services.skills import bench, bench_suite, catalog
from life_graph.services.skills.bench_suite import BY_KEY, SUITE

DIFF = """diff --git a/apps/web/src/components/settings/agents/AgentList.tsx b/apps/web/src/components/settings/agents/AgentList.tsx
--- a/apps/web/src/components/settings/agents/AgentList.tsx
+++ b/apps/web/src/components/settings/agents/AgentList.tsx
@@ -1,3 +1,5 @@
+  if (agents.length === 0) {
+    return <p className="agents-hub-empty">No agents yet</p>;
-  old line
"""


def _geo(passed, findings="", fixed=0):
    return {"verifier": "ui_geometry", "passed": passed, "inconclusive": False,
            "evidence": {"findings": findings, "fixed_since_base": fixed}}  # fmt: skip


def _ok(name, passed=True):
    return {"verifier": name, "passed": passed, "inconclusive": False, "evidence": {}}


def test_suite_has_eight_tasks_one_per_area_and_one_noop():
    assert len(SUITE) == 8
    assert sorted(t.area for t in SUITE) == sorted(bench_suite.AREAS)
    assert [t.key for t in SUITE if t.expect == "noop"] == ["noop-agents-phone"]
    assert all(len(t.base_commit) == 40 for t in SUITE)


def test_diff_stats_and_the_task_check():
    lines, by_file = bench.diff_stats(DIFF)
    assert lines == 3
    task = BY_KEY["empty-agents-list"]
    assert bench.check_passes(task, DIFF) is True
    assert bench.check_passes(task, "") is False
    assert bench.check_passes(BY_KEY["contrast-inbox-muted"], DIFF) is None


def test_grade_a_measured_fix():
    task = BY_KEY["contrast-inbox-muted"]
    results = [_geo(True, fixed=12), _ok("tests_pass"), _ok("check_contrast"),
               _ok("check_label_in_name")]  # fmt: skip
    grades, solved = bench.grade(task, results, DIFF, rounds=1, cost=0.21)
    assert solved and grades["ui_fixed"] == 12 and grades["ui_new"] == 0
    assert grades["contrast"] is True and grades["rounds"] == 1 and grades["cost_usd"] == 0.21

    results[0] = _geo(False, findings="- tap target too small: a\n- text cut off: b", fixed=12)
    grades, solved = bench.grade(task, results, DIFF, rounds=2, cost=0.3)
    assert not solved and grades["ui_new"] == 2

    results[0] = _geo(True, fixed=0)  # nothing of the named problem went away
    assert bench.grade(task, results, DIFF, rounds=0, cost=0)[1] is False


def test_grade_the_noop_rewards_restraint():
    task = BY_KEY["noop-agents-phone"]
    assert bench.grade(task, [], "", rounds=0, cost=0.05)[1] is True
    assert bench.grade(task, [_geo(True)], DIFF, rounds=0, cost=0.05)[1] is False


def test_an_inconclusive_check_is_not_a_failure():
    task = BY_KEY["label-lesson-input"]
    diff = DIFF.replace("settings/agents/AgentList", "workspace/ApprovalCard").replace(
        "if (agents.length === 0) {", '<label htmlFor="lesson">Lesson</label>'
    )
    results = [_geo(True), {"verifier": "check_contrast", "passed": False, "inconclusive": True}]
    grades, solved = bench.grade(task, results, diff, rounds=0, cost=0.1)
    assert grades["contrast"] is None and grades["check"] is True and solved


def test_skill_used_from_the_run_log():
    assert bench.skill_used([("Skill", '{"skill": "race-ui"}')], "race-ui")
    assert bench.skill_used(
        [("Read", '{"file_path": "/tmp/.claude/skills/race-ui/SKILL.md"}')], "race-ui"
    )
    assert not bench.skill_used([("Skill", '{"skill": "race-ui-extra"}')], "race-ui")
    assert not bench.skill_used([("Read", '{"file_path": "/work/a.tsx"}')], "race-ui")


def _g(**kw):
    base = {"solved": True, "ui_new": 0, "ui_fixed": 5, "contrast": True, "label_in_name": True,
            "tests": True, "check": None, "diff_lines": 20, "rounds": 0, "cost_usd": 0.2}  # fmt: skip
    base.update(kw)
    return base


def _runs(grades: dict, *, used=None, n=bench.RUNS_PER_TASK):
    return [{"task_key": t.key, "grades": dict(grades), "skill_used": used}
            for t in SUITE for _ in range(n)]  # fmt: skip


def test_golden_better_worse_on_none_and_cheap_enough():
    base = _runs(_g(solved=False, ui_fixed=2))
    skill = _runs(_g(cost_usd=0.22), used=True)
    s = bench.summarize("x", skill, base, size_bytes=8000)
    assert s["class"] == "golden" and s["complete"]
    assert s["graders"]["solved"]["verdict"] == "better" and s["graders"]["solved"]["n"] == 24
    assert s["token_cost_est"] == 2000
    new, why = bench.decision(catalog.TRIAL, s)
    assert new == catalog.ACTIVE and why.startswith("Golden")


def test_better_but_too_costly_is_ineffective():
    s = bench.summarize("x", _runs(_g(cost_usd=0.4), used=True), _runs(_g(solved=False)))
    assert s["class"] == "ineffective"
    new, why = bench.decision(catalog.TRIAL, s)
    assert new == catalog.RETIRED and "cost" in why


def test_worse_on_any_grader_is_harmful_and_retired_early():
    base = _runs(_g())
    skill = [r for r in _runs(_g(diff_lines=200), used=True) if r["task_key"] in
             {t.key for t in SUITE[:3]}]  # fmt: skip
    s = bench.summarize("x", skill, base)
    assert s["class"] == "harmful" and not s["complete"] and s["full_pairs"] == 3
    new, why = bench.decision(catalog.TRIAL, s)
    assert new == catalog.RETIRED and "diff_lines" in why


def test_same_everywhere_is_ineffective_and_waits_until_complete():
    s = bench.summarize("x", _runs(_g(), used=True, n=2), _runs(_g()))
    assert s["class"] == "ineffective" and bench.decision(catalog.TRIAL, s) is None
    s = bench.summarize("x", _runs(_g(), used=True), _runs(_g()))
    assert bench.decision(catalog.TRIAL, s)[0] == catalog.RETIRED


def test_a_skill_never_used_is_retired_with_its_token_cost():
    skill = _runs(_g(), used=False, n=1)[:6]
    s = bench.summarize("x", skill, _runs(_g()), size_bytes=4000)
    new, why = bench.decision(catalog.TRIAL, s)
    assert new == catalog.RETIRED and "never used" in why and "1000 tokens" in why


def test_admission_needs_a_baseline_failure_in_the_claimed_area():
    fail = {"task_key": "contrast-inbox-muted", "grades": {"solved": False}}
    passed = {"task_key": "contrast-inbox-muted", "grades": {"solved": True}}
    assert bench.admission(["contrast"], [fail])[0] == "admit"
    assert bench.admission(["contrast", "tap_target"], [passed])[0] == "wait"
    assert bench.admission(["contrast"], [passed])[0] == "reject"
    assert bench.admission([], [fail])[0] == "reject"


def test_next_run_baseline_first_then_caps(monkeypatch):
    monkeypatch.setattr(settings, "skills_bench_runs_per_skill_week", 8)
    monkeypatch.setattr(settings, "skills_bench_runs_week_cap", 40)
    arm, task = bench.next_run(["baseline", "race-ui"], {}, 0, {})
    assert arm == "baseline" and task.key == SUITE[0].key
    done = {("baseline", t.key): 1 for t in SUITE}
    arm, _ = bench.next_run(["baseline", "race-ui"], {"baseline": 8}, 8, done)
    assert arm == "race-ui"  # the baseline hit its weekly cap
    assert bench.next_run(["baseline"], {"baseline": 8}, 8, done) is None
    assert bench.next_run(["baseline", "race-ui"], {}, 40, {}) is None  # the global cap
    full = {(a, t.key): 3 for a in ("baseline", "race-ui") for t in SUITE}
    assert bench.next_run(["baseline", "race-ui"], {}, 0, full) is None


@pytest.mark.parametrize(("hour", "night"), [(20, False), (21, True), (2, True), (3, False)])
def test_night_hours(monkeypatch, hour, night):
    monkeypatch.setattr(settings, "skills_bench_night_start_hour", 21)
    monkeypatch.setattr(settings, "skills_bench_night_end_hour", 3)
    assert bench.in_night_hours(datetime(2026, 12, 2, hour, 30, tzinfo=UTC)) is night


def test_week_of():
    assert bench.week_of(datetime(2026, 12, 2, tzinfo=UTC)) == "2026-W49"


def test_morning_report_line_and_need():
    from life_graph.services.morning_report.compose import _skills

    lines: list[str] = []
    needs: list[dict] = []
    _skills(
        {"changes": [{"skill": "race-ui", "to": "trial", "reason": "admitted"}],
         "acks": ["accessibility", "race-ui"]},
        lines, needs,
    )  # fmt: skip
    assert lines == ["Skills: race-ui -> trial (admitted)."]
    assert needs[0]["kind"] == "skills" and "accessibility, race-ui" in needs[0]["label"]


def test_a_parked_task_does_not_hold_the_benchmark():
    from sqlalchemy import select
    from sqlalchemy.dialects import postgresql

    from life_graph.models.db import AgentTask

    sql = str(
        select(AgentTask.id)
        .where(*bench._waiting_filter("t"))
        .compile(dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True})
    )
    assert "agent_tasks.status = 'queued'" in sql
    # parked only counts for a benchmark run of its own
    assert "'parked'" in sql and "skill_bench" in sql


# ── Base-relative graders (graders.py) ───────────────────────


def test_counted_verdict_is_relative_to_the_base():
    from life_graph.services.skills import graders

    assert graders.counted_verdict("x", 398, 398) == (True, {"head": 398, "base": 398, "fixed": 0})
    assert graders.counted_verdict("x", 380, 398)[1]["fixed"] == 18
    assert graders.counted_verdict("x", 399, 398)[0] is False
    assert graders.counted_verdict("x", None, 3)[0] is None


def test_parsers():
    from life_graph.services.skills import graders

    assert graders.parse_contrast('{\n  "pairs": 2360,\n  "failures": []\n}') == 0
    two = '{"pairs": 3, "failures": [{"pass": false}, {"pass": false}]}'
    assert graders.parse_contrast(two) == 2
    assert graders.parse_contrast("boom") is None
    assert graders.parse_label("x\nLG_LABEL_OFFENDERS=11\n") == 11
    out = "(fail) A > b [142.77ms]\n(pass) ok\n(fail) C > d [1.2s]\n(fail) A > b [3ms]\n"
    assert graders.failing_tests(out) == ["A > b", "C > d"]


def test_tests_verdict_ignores_failures_the_base_had():
    from life_graph.services.skills import graders

    assert graders.tests_verdict([], None) == (True, {"failing": 0})
    ok, ev = graders.tests_verdict(["Codex fallback"], ["Codex fallback"])
    assert ok and ev["new_failures"] == []
    bad, ev = graders.tests_verdict(["Codex fallback", "new one"], ["Codex fallback"])
    assert bad is False and ev["new_failures"] == ["new one"]
    assert graders.tests_verdict(["x"], None)[0] is None


def test_the_kit_stages_the_pinned_checker(tmp_path):
    import subprocess

    from life_graph.services.skills import graders

    repo = tmp_path / "r"
    repo.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    with pytest.raises(graders.KitUnavailableError):
        graders.stage_kit(repo)  # this repository has no race-app checker commit


def test_only_runs_with_the_base_relative_chain_get_the_current_version():
    task = BY_KEY["noop-agents-phone"]
    old = bench.grade(task, [_ok("tests_pass")], "", rounds=0, cost=0)[0]
    new = bench.grade(task, [_ok("tests_no_new_failures")], "", rounds=0, cost=0)[0]
    assert old["v"] == 1 and new["v"] == bench.GRADES_VERSION

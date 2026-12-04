"""Quality layers 3 and 4 and STANDARDS.md (services/dev/quality): pure parts."""

from __future__ import annotations

import json
import os
import subprocess
from datetime import UTC, datetime
from pathlib import Path

import pytest

from life_graph.services.dev.quality import audit, config, deps_age, standards, trends
from life_graph.services.morning_report.compose import compose

# ── trends ────────────────────────────────────────────────


def _snap(**metrics):
    return {"metrics": metrics, "debt": metrics.pop("debt", {})}


def test_regressions_name_what_got_worse():
    prev = _snap(complexity_max=30, duplication_pct=1.0, coverage_pct=80.0, debt={"secrets": 0})
    now = _snap(complexity_max=34, duplication_pct=1.02, coverage_pct=78.0, debt={"secrets": 2})
    worse = trends.regressions(now, prev)
    assert "max complexity 30 -> 34" in worse
    assert "coverage % 80.0 -> 78.0" in worse
    assert "secrets debt 0 -> 2" in worse
    assert not any("duplication" in w for w in worse)  # under the 0.05 threshold
    assert trends.regressions(now, None) == []


def test_summarise_probe_output():
    out = {
        "files": 2,
        "lizard": [
            {"path": "a.py", "name": "f", "ccn": 20, "length": 120, "nloc": 100, "line": 1},
            {"path": "a.py", "name": "g", "ccn": 2, "length": 5, "nloc": 5, "line": 130},
        ],
        "lines": {"a.py": 900, "b.ts": 100},
        "semgrep": [{}],
        "gitleaks": [],
        "jscpd": {"percentage": 1.234, "duplicated_lines": 12, "clones": 2},
    }
    metrics, debt = trends.summarise(out, config.QualityConfig())
    assert metrics["complexity_max"] == 20 and metrics["complexity_excess"] == 5
    assert metrics["functions_over_length"] == 1 and metrics["files_over_size"] == 1
    assert metrics["duplication_pct"] == 1.23
    assert debt == {
        "security_patterns": 1, "secrets": 0, "architecture": None, "complexity": 1,
        "size": 2, "duplication_clones": 2,
    }  # fmt: skip


def test_coverage_from_fresh_reports_only(tmp_path):
    assert trends.coverage_pct(tmp_path) is None
    (tmp_path / "coverage.xml").write_text('<coverage version="7" line-rate="0.8312">')
    assert trends.coverage_pct(tmp_path) == 83.12
    old = datetime(2020, 1, 1).timestamp()
    os.utime(tmp_path / "coverage.xml", (old, old))
    assert trends.coverage_pct(tmp_path) is None
    (tmp_path / "coverage").mkdir()
    (tmp_path / "coverage" / "lcov.info").write_text("LF:10\nLH:7\nLF:10\nLH:3\n")
    assert trends.coverage_pct(tmp_path) == 50.0


def test_dependency_pins(tmp_path):
    (tmp_path / "pyproject.toml").write_text('[project]\ndependencies = ["httpx>=0.27", "Foo_Bar"]')
    (tmp_path / "uv.lock").write_text(
        '[[package]]\nname = "httpx"\nversion = "0.28.1"\n\n'
        '[[package]]\nname = "foo-bar"\nversion = "1.0"\n\n'
        '[[package]]\nname = "transitive"\nversion = "9"\n'
    )
    assert deps_age.python_pins(tmp_path) == {"httpx": "0.28.1", "foo-bar": "1.0"}
    (tmp_path / "package.json").write_text(
        json.dumps({"dependencies": {"react": "^19", "@scope/pkg": "1", "local": "workspace:*"}})
    )
    (tmp_path / "bun.lock").write_text(
        '{"packages": {\n "react": ["react@19.1.0", "", {}],\n'
        ' "@scope/pkg": ["@scope/pkg@1.2.3", "", {}],\n}}'
    )
    assert deps_age.js_pins(tmp_path) == {"@scope/pkg": "1.2.3", "react": "19.1.0"}


# ── audit ─────────────────────────────────────────────────


def test_parse_report_ranks_by_severity():
    out = """Done.\n```json
{"findings": [
 {"rank": 1, "severity": "low", "category": "dead_code", "file": "a.py", "title": "unused"},
 {"rank": 2, "severity": "high", "category": "security", "file": "b.py", "line": 9,
  "title": "no tenant filter", "detail": "d", "fix": "f"},
 {"severity": "weird", "category": "?", "title": "x"}
], "summary": "ok"}
```"""
    findings, summary = audit.parse_report(out)
    assert summary == "ok"
    assert [f["title"] for f in findings] == ["no tenant filter", "unused", "x"]
    assert findings[0]["rank"] == 1 and findings[2]["category"] == "other"
    with pytest.raises(ValueError, match="no ```json"):
        audit.parse_report("no report")


def test_audit_timing_and_week(monkeypatch):
    from life_graph.config import settings

    monkeypatch.setattr(settings, "quality_audit_weekday", 5)
    monkeypatch.setattr(settings, "quality_audit_hour_utc", 8)
    sat = datetime(2026, 12, 5, 9, tzinfo=UTC)
    assert audit.due(sat)
    assert not audit.due(sat.replace(hour=7))
    assert not audit.due(sat.replace(hour=22))  # night shift
    assert audit.due(datetime(2026, 12, 6, 10, tzinfo=UTC))  # catch up on Sunday
    assert not audit.due(datetime(2026, 12, 4, 10, tzinfo=UTC))  # Friday: not yet
    assert audit.week_of(sat) == "2026-W49"


def test_sample_files_is_seeded_and_skips_tests(tmp_path):
    git = ["git", "-c", "user.email=t@example.invalid", "-c", "user.name=t"]
    subprocess.run([*git, "init", "-q"], cwd=tmp_path, check=True)
    for name in ("a.py", "b.py", "c.ts", "tests/test_a.py", "README.md"):
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("x = 1\n")
    subprocess.run([*git, "add", "-A"], cwd=tmp_path, check=True)
    subprocess.run([*git, "commit", "-qm", "c"], cwd=tmp_path, check=True)
    head = trends.git(tmp_path, "rev-parse", "HEAD").strip()
    one = audit.sample_files(tmp_path, head, None, "seed", 2)
    two = audit.sample_files(tmp_path, head, None, "seed", 2)
    assert one == two and len(one["files"]) == 2
    assert set(one["files"]) <= {"a.py", "b.py", "c.ts"}
    assert one["commits"] == 1
    instruction = audit.build_instruction("p", "main", one)
    assert "change NO files" in instruction and one["files"][0] in instruction


def test_fix_instruction_names_the_place():
    f = {"title": "T", "file": "a.py", "line": 3, "severity": "high", "category": "design",
         "detail": "D", "fix": "F"}  # fmt: skip
    text = audit.fix_instruction("proj", f)
    assert text.startswith("T (a.py:3)") and "Fix: F" in text


# ── STANDARDS.md ──────────────────────────────────────────


def test_standards_read_and_blocks(tmp_path):
    assert standards.read(tmp_path) == "" and standards.instruction_block("") == ""
    (tmp_path / "STANDARDS.md").write_text("# S\n\n- name things well\n")
    text = standards.read(tmp_path)
    assert "PROJECT STANDARDS" in standards.instruction_block(text)
    assert "name things well" in standards.review_block(text)
    long = "line\n" * 5000
    assert len(standards.instruction_block(long)) < standards.INSTRUCTION_CHARS + 200


def test_standards_template_covers_every_topic():
    text = standards.template("Demo")
    assert text.startswith("# Demo")
    for topic in (
        "Naming",
        "Structure",
        "Error handling",
        "Logging",
        "Tests",
        "Comments",
        "Commits",
    ):
        assert f"## {topic}" in text


def test_new_app_writes_standards():
    from life_graph.services.design import new_app

    assert "quality_standards.FILENAME" in Path(new_app.__file__).read_text()


# ── morning report ────────────────────────────────────────


def _facts(**extra):
    base = {
        "night_shift": dict.fromkeys(
            ("merged", "waiting", "failed", "dismissed", "no_changes", "queued"), 0
        ),
        "failed_tasks": [],
        "breakers": {"tripped": 0, "open": []},
        "health_checks": [],
        "releases": [],
        "images": {"status": "healthy", "missing": [], "total": 0},
        "keep_sample": {"due": False, "unanswered": 0},
    }
    return {**base, **extra}


def test_morning_report_quality_line():
    worse = [{"project": "race-app", "worse": ["max complexity 30 -> 34", "a", "b", "c"]}]
    lines = compose(_facts(quality=worse))["lines"]
    assert "Quality: race-app got worse: max complexity 30 -> 34; a; b and 1 more." in lines
    assert not any(ln.startswith("Quality") for ln in compose(_facts())["lines"])


def test_quality_tables_are_classified_for_tenant_moves():
    text = (Path(__file__).resolve().parents[2] / "scripts" / "move_tenant_data.py").read_text()
    assert '"quality_snapshots"' in text and '"quality_audits"' in text


def test_resolve_commit_prefers_the_newer_of_local_and_origin(tmp_path):
    git = ["git", "-c", "user.email=t@example.invalid", "-c", "user.name=t"]
    subprocess.run([*git, "init", "-q", "-b", "main"], cwd=tmp_path, check=True)
    (tmp_path / "a.py").write_text("x = 1\n")
    subprocess.run([*git, "add", "-A"], cwd=tmp_path, check=True)
    subprocess.run([*git, "commit", "-qm", "one"], cwd=tmp_path, check=True)
    first = trends.git(tmp_path, "rev-parse", "HEAD").strip()
    assert trends.resolve_commit(tmp_path, "main") == first
    subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "two"], cwd=tmp_path, check=True)
    second = trends.git(tmp_path, "rev-parse", "HEAD").strip()
    # origin ahead of a stale local branch
    subprocess.run(
        [*git, "update-ref", "refs/remotes/origin/main", second], cwd=tmp_path, check=True
    )
    subprocess.run([*git, "update-ref", "refs/heads/main", first], cwd=tmp_path, check=True)
    assert trends.resolve_commit(tmp_path, "main") == second
    # local ahead of a stale origin (local merges)
    subprocess.run([*git, "update-ref", "refs/heads/main", second], cwd=tmp_path, check=True)
    subprocess.run(
        [*git, "update-ref", "refs/remotes/origin/main", first], cwd=tmp_path, check=True
    )
    assert trends.resolve_commit(tmp_path, "main") == second
    with pytest.raises(RuntimeError, match="not found"):
        trends.resolve_commit(tmp_path, "nope")


def test_parse_report_keeps_the_complete_findings_of_a_cut_off_block():
    # The stored output keeps only the first 8000 characters (live run, 2026-12-04).
    out = (
        '```json\n{"findings": [\n'
        '{"rank": 1, "severity": "high", "category": "security", "file": "a.py", "line": 3,'
        ' "title": "first", "detail": "d", "fix": "f"},\n'
        '{"rank": 2, "severity": "medium", "category": "design", "file": "b.py",'
        ' "title": "second", "detail": "d", "fix": "f"},\n'
        '{"rank": 3, "severity": "low", "title": "cut he'
    )
    findings, summary = audit.parse_report(out)
    assert [f["title"] for f in findings] == ["first", "second"]
    assert "cut off" in summary
    with pytest.raises(ValueError, match=audit.PARSE_ERROR):
        audit.parse_report('```json\n{"summary": "x", "findings": [{"rank": 1, "ti')
    assert audit.parse_report('```json\n{"findings": [], "summary": "clean"}\n```')[1] == "clean"


def test_audit_instruction_asks_for_the_report_first():
    sample = {"files": ["a.py"], "commits": 1}
    text = audit.build_instruction("p", "main", sample)
    assert "start it with exactly one fenced ```json" in text

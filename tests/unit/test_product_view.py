"""Pure pieces of the product overview (services/dev/product_view.py)."""

from __future__ import annotations

import subprocess
from datetime import UTC, datetime

from life_graph.services.dev import product_view as pv


def _t(stage, **kw):
    return {"id": kw.pop("id", stage), "stage": stage, "task_type": "code_change", **kw}


def test_task_counts_buckets_every_stage_and_keeps_empty_buckets():
    tasks = [_t("queued"), _t("parked"), _t("running"), _t("awaiting_merge"), _t("merged"),
             _t("no_changes"), _t("pr_rejected"), _t("dismissed")]  # fmt: skip
    assert pv.task_counts(tasks) == {
        "open": 2, "running": 1, "waiting": 1, "landed": 2, "failed": 1, "other": 1,
    }  # fmt: skip
    assert pv.task_counts([]) == dict.fromkeys(pv.BUCKET_ORDER, 0)


def test_by_model_groups_driver_and_model_sums_cost_and_skips_plans():
    tasks = [
        _t("merged", driver="local", model="reap48", cost_usd=None),
        _t("failed", driver="local", model="reap48"),
        _t("merged", driver="claude_code", model="opus", cost_usd=0.5),
        _t("merged", driver="claude_code", model="opus", cost_usd="0.25"),
        _t("merged", driver="claude_code", model="opus", cost_usd=9, task_type="plan"),
        _t("running"),
    ]
    rows = pv.by_model(tasks)
    assert rows[0] == {"driver": "claude_code", "model": "opus", "tasks": 2, "landed": 2,
                       "cost_usd": 0.75}  # fmt: skip
    assert rows[1] == {"driver": "local", "model": "reap48", "tasks": 2, "landed": 1,
                       "cost_usd": 0.0}  # fmt: skip
    assert rows[2]["driver"] == "unknown"


def test_plan_progress_counts_children_per_bucket():
    plan = _t("merged", id="p1", task_type="plan", title="Plan")
    kids = [_t("merged", id="a", plan_task_id="p1"), _t("running", id="b", plan_task_id="p1")]
    [row] = pv.plan_progress([plan, *kids, _t("queued", id="c")])
    assert row["id"] == "p1" and row["total"] == 2
    assert row["by_bucket"]["landed"] == 1 and row["by_bucket"]["running"] == 1


def test_security_findings_keeps_the_newest_result_per_gate_without_raw_evidence():
    at = datetime(2026, 12, 4, tzinfo=UTC)
    newest = [
        {"verifier": "security_patterns_diff", "passed": False,
         "evidence": {"findings": [f"a.py:{i}: eval" for i in range(15)], "diff": "SECRET"}},
        {"verifier": "tests_pass", "passed": True, "evidence": {}},
    ]  # fmt: skip
    older = [
        {"verifier": "security_patterns_diff", "passed": True, "evidence": {}},
        {"verifier": "no_secrets_in_diff", "passed": False, "inconclusive": True,
         "evidence": {"error": "x" * 900}},
    ]  # fmt: skip
    rows = pv.security_findings([("t1", "New", at, newest), ("t0", "Old", at, older)])
    assert [r["gate"] for r in rows] == ["security_patterns_diff", "no_secrets_in_diff"]
    sec, secrets = rows
    assert sec["passed"] is False and sec["task_id"] == "t1" and sec["finding_count"] == 15
    assert len(sec["findings"]) == pv.MAX_FINDINGS and "SECRET" not in str(sec)
    assert secrets["inconclusive"] is True and len(secrets["note"]) == pv.MAX_TEXT
    assert sec["checked_at"] == at.isoformat()


def test_github_url_never_returns_credentials():
    assert pv.github_url("git@github.com:Raceraja001/race-app.git") == (
        "https://github.com/Raceraja001/race-app"
    )
    assert pv.github_url("https://user:tok123@github.com/o/r.git\n") == "https://github.com/o/r"
    assert pv.github_url("https://gitlab.com/o/r") is None
    assert pv.github_url(None) is None


def test_parse_tags_reads_name_date_and_label():
    text = "prod-20261204-0910\t2026-12-04T09:10:00+05:30\tReleased: X\nbad\n"
    assert pv.parse_tags(text) == [
        {"tag": "prod-20261204-0910", "at": "2026-12-04T09:10:00+05:30", "label": "Released: X"}
    ]
    assert pv.parse_tags(None) == []


def test_repo_url_and_prod_tags_read_a_real_repo(tmp_path):
    def git(*args):
        subprocess.run(["git", "-C", str(tmp_path), *args], check=True, capture_output=True)

    git("init", "-q")
    git("-c", "user.email=a@b", "-c", "user.name=a", "commit", "-q", "--allow-empty", "-m", "x")
    git("remote", "add", "origin", "https://tok@github.com/o/r.git")
    git("-c", "user.email=a@b", "-c", "user.name=a", "tag", "-a", "prod-1", "-m", "Released: one")
    git("tag", "other")
    assert pv.repo_url(str(tmp_path)) == "https://github.com/o/r"
    [tag] = pv.prod_tags(str(tmp_path))
    assert tag["tag"] == "prod-1" and tag["label"] == "Released: one"
    assert pv.prod_tags(str(tmp_path / "missing")) == []


def test_header_hides_commands_and_paths():
    h = pv.header({
        "id": "x", "name": "uzhavu", "path": "/secret/path",
        "scan_metadata": {"design_system": {"kind": "astryx", "package": "@a/b", "cli": "run"},
                          "deploy_command": "rm -rf /", "house_rules": "v3"},
    })  # fmt: skip
    assert h["design_system"] == {"kind": "astryx", "package": "@a/b"}
    assert h["deploy_configured"] is True and h["house_rules"] == "v3"
    assert "/secret/path" not in str(h) and "rm -rf" not in str(h)

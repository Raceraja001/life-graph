"""The stale agent-PR sweep (morning_report/stale_prs.py): warn only, never close."""

from __future__ import annotations

import json
from datetime import UTC, datetime

from life_graph.services.morning_report import stale_prs
from life_graph.services.morning_report.compose import compose
from life_graph.services.sandbox_images import RunResult

NOW = datetime(2026, 12, 1, 6, 30, tzinfo=UTC)


def pr(number, head, created, conclusions=("SUCCESS",)):
    return {
        "number": number,
        "title": f"PR {number}",
        "url": f"https://github.com/o/r/pull/{number}",
        "createdAt": created,
        "headRefName": head,
        "statusCheckRollup": [
            {"__typename": "CheckRun", "name": f"check{i}", "conclusion": c}
            for i, c in enumerate(conclusions)
        ],
    }


def test_repo_slug():
    assert stale_prs.repo_slug("https://github.com/Owner/repo.git") == "Owner/repo"
    assert stale_prs.repo_slug("git@github.com:Owner/my-repo.git\n") == "Owner/my-repo"
    assert stale_prs.repo_slug("https://gitlab.com/a/b") is None
    assert stale_prs.repo_slug("") is None


def test_only_old_or_red_agent_prs():
    listed = [
        pr(1, "lg/task-aaaa", "2026-11-25T00:00:00Z"),  # 6 days: old
        pr(2, "lg/task-bbbb", "2026-11-30T12:00:00Z"),  # fresh, green
        pr(3, "lg/revert-cccc", "2026-11-30T12:00:00Z", ("SUCCESS", "FAILURE")),  # red
        pr(4, "dependabot/x", "2026-10-01T00:00:00Z"),  # not an agent PR
        pr(5, "feat/mine", "2026-10-01T00:00:00Z", ("FAILURE",)),  # the owner's own
    ]
    out = stale_prs.stale_from_list("o/r", listed, NOW, 3)
    assert [p["number"] for p in out] == [1, 3]
    assert out[0]["old"] and out[0]["age_days"] == 6 and out[0]["red_ci"] == []
    assert not out[1]["old"] and out[1]["red_ci"] == ["check1"]


async def test_facts_list_each_github_repo_once_and_never_write():
    calls: list[list[str]] = []

    async def runner(argv, *, timeout, cwd=None):
        calls.append(argv)
        if argv[:2] == ["git", "-C"]:
            remote = {"/a": "https://github.com/o/r.git", "/b": "git@github.com:o/r.git"}
            return RunResult(0, remote.get(argv[2], "https://example.com/x"), "")
        return RunResult(0, json.dumps([pr(9, "lg/task-9", "2026-11-20T00:00:00Z")]), "")

    facts = await stale_prs.stale_pr_facts(runner, ["/a", "/b", "/c"], NOW, 3)
    assert [p["number"] for p in facts["prs"]] == [9]
    gh = [a for a in calls if a[0] == "gh"]
    assert len(gh) == 1 and gh[0][:3] == ["gh", "pr", "list"]
    assert not any(w in a for a in gh for w in ("close", "comment", "edit", "merge"))


def _facts(agent_prs):
    return {
        "night_shift": dict.fromkeys(
            ("merged", "waiting", "failed", "dismissed", "no_changes", "queued"), 0
        ),
        "failed_tasks": [],
        "breakers": {"tripped": 0, "open": []},
        "health_checks": [],
        "releases": [],
        "images": {"status": "healthy", "missing": [], "total": 4},
        "keep_sample": {"due": False},
        "agent_prs": agent_prs,
    }


def test_report_lists_stale_prs_as_needs():
    prs = stale_prs.stale_from_list(
        "o/r",
        [
            pr(1, "lg/task-a", "2026-11-25T00:00:00Z"),
            pr(3, "lg/task-c", "2026-11-30T12:00:00Z", ("FAILURE",)),
        ],
        NOW,
        3,
    )
    out = compose(_facts({"days": 3, "prs": prs}))
    assert "Agent PRs: 1 open over 3 days, 1 with red CI." in out["lines"]
    needs = [n for n in out["needs_you_items"] if n["kind"] == "pr"]
    assert [n["id"] for n in needs] == [
        "https://github.com/o/r/pull/1",
        "https://github.com/o/r/pull/3",
    ]
    assert "open 6 days" in needs[0]["label"] and "CI red (check0)" in needs[1]["label"]


def test_report_quiet_when_none_and_silent_when_off():
    assert (
        "Agent PRs: none open over 3 days or with red CI."
        in compose(_facts({"days": 3, "prs": []}))["lines"]
    )
    off = compose(_facts({"days": 0, "prs": []}))
    assert not any(line.startswith("Agent PRs") for line in off["lines"])

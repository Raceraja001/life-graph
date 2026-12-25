"""GET /approvals puts ``decision_hash`` on the pending PR / merge / deploy rows, so a card can
say which version of the change it showed (services/notifications/decision_hash.py)."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from life_graph.services.notifications import decision_hash as dh

COMMITS = {"repo_path": "/repo", "base_commit": "a" * 40, "head_commit": "b" * 40}


def row(**over):
    base = {"status": "pending", "kind": "driver_pr", "title": "t", "detail": "d"}
    return {**base, "payload": dict(COMMITS), **over}


@pytest.fixture
def git(monkeypatch):
    """landed_diff as a stub: ``git.diff`` is what it answers, ``git.calls`` what was asked."""
    stub = SimpleNamespace(diff="diff --git a/x b/x\n+1\n", calls=[])

    async def landed_diff(*args):
        stub.calls.append(args)
        return stub.diff

    monkeypatch.setattr(dh, "landed_diff", landed_diff)
    monkeypatch.setattr(dh, "_landed_hashes", {})
    return stub


async def test_the_hash_is_the_one_resolve_checks(git):
    rows = [row(kind=kind) for kind in dh.DIFF_DECISION_KINDS]
    await dh.add_decision_hashes(rows)
    for r in rows:
        assert r["decision_hash"] == await dh.decision_hash(SimpleNamespace(**r))


async def test_other_kinds_and_decided_rows_get_none(git):
    rows = [row(kind="driver_plan"), row(kind="merge"), row(status="approved")]
    await dh.add_decision_hashes(rows)
    assert not any("decision_hash" in r for r in rows)
    assert git.calls == []


async def test_a_polled_list_asks_git_once_per_change(git):
    await dh.add_decision_hashes([row(), row(kind="driver_merge")])
    await dh.add_decision_hashes([row()])
    assert len(git.calls) == 1

    git.diff = "diff --git a/x b/x\n+2\n"
    newer = row(payload={**COMMITS, "head_commit": "c" * 40})
    await dh.add_decision_hashes([newer])
    assert len(git.calls) == 2
    assert newer["decision_hash"] == dh.diff_hash(git.diff)


async def test_an_unreadable_diff_is_asked_for_again(git):
    git.diff = ""
    first = row()
    await dh.add_decision_hashes([first])
    assert first["decision_hash"] == dh.content_hash("driver_pr", "t", "d", first["payload"])

    git.diff = "diff --git a/x b/x\n+1\n"
    second = row()
    await dh.add_decision_hashes([second])
    assert second["decision_hash"] == dh.diff_hash(git.diff)


async def test_without_commits_the_content_is_hashed_and_the_memory_stays_bounded(git, monkeypatch):
    bare = row(kind="driver_deploy", payload={"pr_number": 3})
    await dh.add_decision_hashes([bare])
    assert bare["decision_hash"] == await dh.decision_hash(SimpleNamespace(**bare))

    monkeypatch.setattr(dh, "_LANDED_HASHES_MAX", 2)
    await dh.add_decision_hashes([row(payload={**COMMITS, "head_commit": c * 40}) for c in "cdef"])
    assert len(dh._landed_hashes) == 2

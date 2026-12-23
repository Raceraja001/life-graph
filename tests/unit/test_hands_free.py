"""Hands-free projects (docs/specs/hands-free-projects.md): what lands, what still waits."""

from __future__ import annotations

import pytest

from life_graph.config import settings
from life_graph.services.dev import change_policy as cp
from life_graph.services.dev import github_pr, hands_free
from tests.unit.fakes import FakeSession
from tests.unit.test_change_policy import PROOF, _records

PROJECT = "18c3f713-9bc7-42c1-b984-9af086661a31"


def _diff(*lines: str, header: str = "") -> str:
    head = (
        f"diff --git a/src/a.py b/src/a.py\n{header}--- a/src/a.py\n+++ b/src/a.py\n@@ -1 +1 @@\n"
    )
    return head + "\n".join(lines) + "\n"


GOOD = _diff("-    return 1", "+    return 2")


def _payload(**over):
    return {
        "driver": "qwen_code",
        "project_id": PROJECT,
        "verified": True,
        "checks": PROOF,
        "autonomy": {"second_opinion": {"verdict": "approved"}},
        "change": {"files": ["src/a.py"], "lines": 2, "kind": "code", "review_reasons": []},
        **over,
    }


@pytest.fixture
def gate(monkeypatch):
    _records(monkeypatch, {})  # no track record at all
    monkeypatch.setattr(settings, "driver_hands_free_projects", f" {PROJECT.upper()} ,")

    async def no_policy(*_a):
        return []

    monkeypatch.setattr(cp, "owner_policy_reasons", no_policy)

    async def ask(diff=GOOD, **over):
        async def landed(*_a):
            return diff

        monkeypatch.setattr(github_pr, "landed_diff", landed)
        ok, why, _ = await cp.auto_gate(FakeSession(), "raja", _payload(**over))
        return ok, why

    return ask


async def test_lands_without_a_track_record_only_where_the_owner_said_so(gate, monkeypatch):
    ok, why = await gate()
    assert ok and why.startswith("hands-free project")
    ok, why = await gate(project_id="another")
    assert not ok and why.startswith("not yet trusted")
    ok, why = await gate(project_id=None)
    assert not ok
    monkeypatch.setattr(settings, "driver_hands_free_projects", "")
    assert not (await gate())[0]


@pytest.mark.parametrize(
    ("over", "why"),
    [
        ({"checks": ["tests_pass"]}, "no proof checks ran"),
        ({"verified": False}, "not every check could run"),
        ({"unverifiable_checks": ["tests_pass"]}, "not every check could run"),
        ({"autonomy": {}}, "no reviewer looked"),
        ({"autonomy": {"second_opinion": {"verdict": "objection"}}}, "no reviewer looked"),
        ({"continuation": {"kind": "conflict_fix", "deleted": ["a.py"]}}, "had removed a file"),
        ({"change": {"files": ["a.py"], "lines": 200, "kind": "code",
                     "review_reasons": ["200 changed lines"]}}, "200 changed lines"),
        ({"change": {"files": ["src/login.py"], "lines": 2, "kind": "code",
                     "review_reasons": []}}, "touches passwords"),
    ],
)  # fmt: skip
async def test_everything_but_trust_still_stops_it(gate, over, why):
    ok, said = await gate(**over)
    assert not ok and why in said


async def test_the_owners_policy_still_has_the_last_word(gate, monkeypatch):
    async def paused(*_a):
        return ["autonomy is paused (kill switch)"]

    monkeypatch.setattr(cp, "owner_policy_reasons", paused)
    ok, why = await gate()
    assert not ok and "paused" in why


@pytest.mark.parametrize(
    ("diff", "why"),
    [
        ("", "could not be read"),
        (_diff("+    password = ask()"), "passwords"),
        (_diff("-    check(api_key)"), "passwords"),  # taking a check away counts too
        (_diff("+    shutil.rmtree(path)"), "deletes data"),
        (_diff('+    db.execute("DELETE FROM loans")'), "deletes data"),
        (_diff("+    path.unlink()"), "deletes data"),
        (_diff("-old", header="deleted file mode 100644\n"), "deletes a file"),
        ("diff --git a/x b/x\nBinary files a/x and b/x differ\n", "nobody can read"),
        (_diff("+/etc", header="new file mode 120000\n"), "nobody can read"),
    ],
)
def test_what_the_owner_looks_at(diff, why):
    assert any(why in r for r in hands_free.reasons({}, ["src/a.py"], diff))


def test_ordinary_work_is_let_through():
    diff = _diff(
        "-    def delete_line(self): ...",
        "+    # the author's loans, dropped off late",
        "+    return dropped, removed",
        "-    shutil.rmtree(old)",  # deleting less is fine
    )
    assert hands_free.reasons({}, ["src/authors.py", "tests/test_desk.py"], diff) == []

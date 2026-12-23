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

        async def moved(payload):
            return payload.get("base_commit") == "old"

        monkeypatch.setattr(github_pr, "landed_diff", landed)
        monkeypatch.setattr(github_pr, "base_moved", moved)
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
        (_diff("+    session.execute(delete(Loan))"), "deletes data"),
        (_diff("+    fs.rmSync(path)"), "deletes data"),
        (_diff("+x = 1\x0cos.remove(p)"), "deletes data"),
        (_diff("-    if not user.is_authenticated:"), "passwords"),
        (_diff("-def login(user):"), "passwords"),
        (_diff("+    token = 'abc'"), "passwords"),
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
        '+    r = client.delete("/loans/1")',  # a test of a route
    )
    assert hands_free.reasons({}, ["src/authors.py", "tests/test_desk.py"], diff) == []


async def test_a_merge_waits_when_newer_code_landed_after_the_checks(gate):
    merge = {"pr_url": "https://github.com/raja/app/pull/3"}
    ok, why = await gate(**merge, base_commit="old")
    assert not ok and why == f"needs review: {hands_free.STALE}"
    assert (await gate(**merge, base_commit="new"))[0]
    assert (await gate(base_commit="old"))[0]  # only opening it


async def test_base_moved_reads_git(tmp_path):
    from tests.unit.test_pr_conflict_fix import both_add_tests, git

    repo = both_add_tests(tmp_path)
    payload = {"repo_path": str(repo.work), "base_branch": "main", "base_commit": repo.base}
    assert not await github_pr.base_moved(payload)
    old = git(repo.work, "rev-parse", f"{repo.base}~1")
    assert await github_pr.base_moved({**payload, "base_commit": old})
    assert await github_pr.base_moved({**payload, "base_branch": "gone"})
    assert await github_pr.base_moved({})


async def test_a_waiting_merge_on_older_code_is_checked_again(monkeypatch):
    from types import SimpleNamespace

    from life_graph.services.dev import pr_watch

    def merge(note, auto=True):
        payload = {"auto_merge": auto, "autonomy": {"policy_note": note}}
        return SimpleNamespace(kind="driver_merge", status="pending", payload=payload)

    stale = f"needs review: {hands_free.STALE}"
    task = SimpleNamespace(project_id=PROJECT)
    assert not pr_watch._untested_with_base(task, [merge(stale)])
    monkeypatch.setattr(settings, "driver_hands_free_projects", PROJECT)
    assert pr_watch._untested_with_base(task, [merge(stale)])
    # Anything else that stops it is the owner's to look at: no endless updates.
    assert not pr_watch._untested_with_base(task, [merge("needs review: deletes a file")])
    assert not pr_watch._untested_with_base(task, [merge(stale, auto=False)])


def test_an_agent_key_cannot_change_what_tests_pass_means_there(monkeypatch):
    from life_graph.kernel import project_registry as reg

    change = {"sandbox_test_command": "true"}
    reg.check_setting_changes({}, change, None, PROJECT)
    monkeypatch.setattr(settings, "driver_hands_free_projects", PROJECT)
    with pytest.raises(reg.SettingApprovalError):
        reg.check_setting_changes({}, change, None, PROJECT)
    reg.check_setting_changes({}, change, "owner:api_key", PROJECT)
    reg.check_setting_changes({}, change, None, "another")


@pytest.mark.parametrize(
    ("project", "hold", "resumed", "flags"),
    [
        (PROJECT, False, None, (True, True)),
        ("another", False, None, (False, False)),
        (PROJECT, True, None, (False, False)),  # an arena racer, a review stage
        (PROJECT, False, "land_only", (False, False)),  # after a restart
    ],
)
async def test_who_may_open_and_merge_alone(monkeypatch, project, hold, resumed, flags):
    from types import SimpleNamespace

    from life_graph.drivers.dispatcher import TaskDispatcher

    monkeypatch.setattr(settings, "driver_hands_free_projects", PROJECT)
    seen = {}

    async def file(**kw):
        seen.update(kw)

    dispatcher = TaskDispatcher.__new__(TaskDispatcher)
    dispatcher._create_pr_approval = file
    dispatcher._autonomy_payload = lambda _run: {}
    run = SimpleNamespace(
        packet=SimpleNamespace(project_context={}), project_uuid=project, hold_auto=hold,
        result=SimpleNamespace(metadata={"resumed": resumed}), verify_chain=[],
        verifier_results=[], unverifiable=[], tenant_id="t", task_id="x", instruction="i",
        driver=SimpleNamespace(name="d"), worktree_origin="/x", session=None, continuation_round=0,
    )  # fmt: skip
    await dispatcher._file_landed_approval(run, "lg/task-x", None)
    assert (seen["auto_open_pr"], seen["auto_merge"]) == flags


@pytest.mark.parametrize(
    ("props", "payload", "held"),
    [
        ({}, {"auto_merge": True}, False),
        ({}, None, False),  # continued before it ever landed
        ({}, {"auto_merge": False}, True),
        ({"arena_id": "a"}, {"auto_merge": True}, True),
    ],
)
async def test_a_continued_task_keeps_its_hold(props, payload, held):
    import uuid
    from types import SimpleNamespace

    from life_graph.drivers.dispatcher import TaskDispatcher

    class Session:
        async def get(self, *_a):
            return SimpleNamespace(properties=props, tenant_id="t")

        async def scalar(self, *_a):
            return payload

    run = SimpleNamespace(session=Session(), task_id=str(uuid.uuid4()), tenant_id="t")
    assert await TaskDispatcher._was_held(run) is held


def test_code_removed_with_nothing_in_its_place_waits():
    def why(*lines, path="src/a.py"):
        diff = _diff(*lines).replace("src/a.py", path)
        return hands_free.reasons({}, [path], diff)

    guard = [" x = 1", "-    if not allowed:", "-        return", " y = 2"]
    assert any("nothing in its place" in r for r in why(*guard, "+    z = 3"))
    assert any("nothing in its place" in r for r in why(*guard, path="src/a.ts"))
    assert any("nothing in its place" in r for r in why(*guard[:3], "+    # checked above"))
    assert any("nothing in its place" in r for r in why(*guard[:3], "+"))
    assert why(*guard, path="tests/test_a.py") == []
    assert why(" x = 1", "-import os", "-", "-# old", " y = 2") == []
    assert why("-    return 1", "+    return 2") == []


@pytest.mark.parametrize(
    ("files", "waits"),
    [
        (["src/a.py", "tests/test_a.py", "README.md"], False),
        (["src/a.ts", "src/a.d.ts", "src/a.test.tsx"], False),
        (["src/a.py", "db/fix.sql"], True),
        (["src/a.ts", "src/a.css"], True),
        (["src/a.py", "web/a.ts"], True),
    ],
)
def test_a_file_coverage_does_not_look_at_waits(files, waits):
    assert any("coverage" in r for r in hands_free.reasons({}, files, GOOD)) is waits

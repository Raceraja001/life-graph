"""A change that failed its checks: a card with the task's name and answers that do something."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from starlette.requests import Request

from life_graph.api import push as push_api
from life_graph.api import questions as api
from life_graph.services.dev import failed_change as fc
from life_graph.services.dev import questions as q
from life_graph.services.dev.continuation import ContinueError
from life_graph.services.morning_report import compose
from life_graph.services.night_shift import lines

TASK = str(uuid.uuid4())


def _entry(**kw):
    base = {
        "id": "e1",
        "agent_id": "claude_code",
        "action_name": fc.ACTION,
        "action_command": f"review task {TASK}",
        "trigger_detail": f"Driver 'claude_code' failed verification for task {TASK} after one "
        "bounce. Failures: tests_pass, odd_check. Also not run: diff_coverage",
        "created_at": datetime(2026, 12, 25, tzinfo=UTC),
    }
    return SimpleNamespace(**{**base, **kw})


def _task(worktree=None):
    record = {"session_id": "s", "worktree": str(worktree)} if worktree else None
    return SimpleNamespace(
        id=uuid.UUID(TASK),
        title="Fix the title cut",
        status="failed",
        properties={"continuation": record},
    )


def test_the_card_names_the_task_and_what_failed(tmp_path):
    card = q._item(**fc.card(_entry(), _task(tmp_path)))
    assert card["title"] == "Failed its checks: Fix the title cut"
    assert "the tests and odd check" in card["text"]
    assert TASK not in card["text"]
    assert card["task_id"] == TASK
    assert [o["id"] for o in card["options"]] == ["retry", "drop"]


def test_without_its_workspace_it_can_only_be_dropped(tmp_path):
    for task in (_task(), _task(tmp_path / "gone")):
        card = fc.card(_entry(), task)
        assert [o["id"] for o in card["options"]] == ["drop"]
        assert card["allows_text"] is False


class _Session:
    def __init__(self, entry):
        self.entry = entry

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def execute(self, _stmt):
        return SimpleNamespace(scalar_one_or_none=lambda: self.entry)


@pytest.fixture
def wired(monkeypatch):
    seen: dict = {"entry": _entry(), "closed": [], "continued": [], "dismissed": []}

    async def cont(_sf, _tenant, task_id, feedback, reason=None):
        if seen.get("refuse"):
            raise ContinueError("no_workdir", "This task's worktree is gone; start a new task")
        seen["continued"].append((task_id, feedback))

    async def dismiss(_sf, _tenant, task_id, **kw):
        seen["dismissed"].append((task_id, kw["note"], kw["decided_by"]))
        return {"dismissed": True}

    async def close(closures):
        seen["closed"] += closures

    monkeypatch.setattr(fc, "continue_task", cont)
    monkeypatch.setattr(fc.dev_tasks, "dismiss_task", dismiss)
    monkeypatch.setattr(fc, "get_approval_service", lambda: SimpleNamespace(close_obsolete=close))
    monkeypatch.setattr(fc.task_events, "emit", lambda *a, **k: None)
    seen["sf"] = lambda: _Session(seen["entry"])
    return seen


async def _answer(wired, option=None, text=None):
    return await q.answer_failed_change(
        wired["sf"], "t1", "e1", option=option, text=text, by="owner", decided_by="owner"
    )


@pytest.mark.asyncio
async def test_try_again_continues_the_task_and_closes_the_card(wired):
    assert (await _answer(wired, "retry"))["outcome"] == "continued"
    assert (await _answer(wired, text="Use slice by code points"))["outcome"] == "continued"
    assert wired["continued"] == [(TASK, fc.RETRY_TEXT), (TASK, "Use slice by code points")]
    assert [c[1] for c in wired["closed"]] == ["e1", "e1"]


@pytest.mark.asyncio
async def test_drop_dismisses_the_task(wired):
    assert (await _answer(wired, "drop"))["outcome"] == "dismissed"
    assert wired["dismissed"] == [(TASK, "dropped after failing its checks", "owner")]
    assert wired["continued"] == []


@pytest.mark.asyncio
async def test_a_refused_retry_keeps_the_card(wired):
    wired["refuse"] = True
    with pytest.raises(q.QuestionError) as exc:
        await _answer(wired, "retry")
    assert exc.value.code == "no_workdir"
    assert wired["closed"] == []


@pytest.mark.asyncio
@pytest.mark.parametrize("option,code", [("allow_once", "bad_option"), (None, "empty")])
async def test_other_answers_are_refused(wired, option, code):
    with pytest.raises(q.QuestionError) as exc:
        await _answer(wired, option)
    assert exc.value.code == code


@pytest.mark.asyncio
async def test_a_card_is_answered_once(wired):
    wired["entry"] = None
    with pytest.raises(q.QuestionError) as exc:
        await _answer(wired, "drop")
    assert exc.value.http_status == 404


@pytest.mark.asyncio
async def test_only_the_owner_decides(monkeypatch):
    def refuse(_request, _what):
        raise HTTPException(status_code=403, detail="owner")

    monkeypatch.setattr(api, "owner_only", refuse)
    monkeypatch.setattr(api, "get_current_tenant_id", lambda: "t1")
    monkeypatch.setattr(api, "decided_by", lambda *_: "owner")
    request = Request({"type": "http", "method": "POST", "path": "/", "headers": []})
    with pytest.raises(HTTPException) as exc:
        await api.answer_question("failed:e1", api.AnswerBody(option="drop"), request)
    assert exc.value.status_code == 403


def test_the_counts_say_that_waiting_changes_failed():
    rep = {
        "merged": [],
        "waiting": [
            {"title": "a", "reason": "r", "pr_url": None, "failed_checks": True},
            {"title": "b", "reason": "r", "pr_url": None},
        ],
        "failed": [],
        "queued": 0,
    }
    assert lines(rep)[0] == "0 merged, 2 waiting for you (1 failed its checks), 0 failed, 0 queued"
    out: list[str] = []
    counts = {"merged": 0, "waiting": 5, "failed": 0, "dismissed": 0, "failed_checks": 4}
    compose._night_shift({"night_shift": counts}, out, [])
    assert out == [
        "Night shift: 0 merged, 5 waiting (4 failed their checks), 0 failed, 0 dismissed."
    ]


@pytest.mark.asyncio
async def test_a_notice_goes_to_devices_and_telegram(monkeypatch):
    sent = []

    class Push:
        async def send_to_tenant(self, tenant, title, body, url, *, kind):
            sent.append(("push", tenant, title, url, kind))
            return 0

    class Telegram:
        def __init__(self, session_factory=None):
            pass

        async def send(self, **kw):
            sent.append(("telegram", kw["tenant_id"], kw["title"], kw["details"]))
            return True

    monkeypatch.setattr(push_api, "_service", Push)
    monkeypatch.setattr(push_api, "TelegramChannel", Telegram)
    out = await push_api.notice(push_api.NoticeBody(title="Not live", body="why"), "t1")
    assert out["data"] == {"delivered": 0, "telegram": True}
    assert sent == [
        ("push", "t1", "Not live", "/", "report"),
        ("telegram", "t1", "Not live", "why"),
    ]

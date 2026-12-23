"""compose_daily: section gathering, weekday gating, silence and storage."""

from __future__ import annotations

from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock

import pytest

from life_graph.services import brief as brief_mod
from life_graph.services.brief import BriefComposer

MONDAY = datetime(2026, 12, 14, 9, tzinfo=UTC)
SUNDAY = datetime(2026, 12, 13, 9, tzinfo=UTC)
TUESDAY = datetime(2026, 12, 15, 9, tzinfo=UTC)


class _Session:
    async def __aenter__(self) -> _Session:
        return self

    async def __aexit__(self, *exc: object) -> None:
        return None

    async def commit(self) -> None:
        return None


def _composer(monkeypatch: pytest.MonkeyPatch, now: datetime, **over: Any) -> BriefComposer:
    class _DT(datetime):
        @classmethod
        def now(cls, tz: Any = None) -> datetime:  # type: ignore[override]
            return now

    monkeypatch.setattr(brief_mod, "datetime", _DT)
    interview = AsyncMock()
    interview.generate_daily.return_value = []
    monkeypatch.setattr(brief_mod, "InterviewService", lambda *a, **k: interview)
    c = BriefComposer(lambda: _Session())  # type: ignore[arg-type]
    values: dict[str, Any] = {
        "_collect_held_notifications": [],
        "_capture_summary": {"captures": 0, "memories": 0, "decisions": 0, "total": 0},
        "_watcher_summary": {},
        "_big_decisions": [],
        "_decision_revisit_lines": [],
        "_connector_sections": None,
        "_assistant_lines": [],
        "_night_shift_lines": [],
        "_tech_watch_lines": ["Tech item"],
        "_money_checkin_lines": ["Money item"],
        "_memory_review_line": None,
        "_memory_yield_lines": [],
        "_map_week_line": "Map line",
        "_approvals_line": None,
    }
    values.update(over)
    for name, value in values.items():
        monkeypatch.setattr(c, name, AsyncMock(return_value=value))
    monkeypatch.setattr(c, "_store_brief", AsyncMock(side_effect=lambda t, ti, b, m: {"body": b}))
    return c


@pytest.mark.asyncio
async def test_store_brief_persists_and_emits() -> None:
    added: list[Any] = []

    class _S(_Session):
        def add(self, obj: Any) -> None:
            added.append(obj)

    bus = AsyncMock()
    c = BriefComposer(lambda: _S(), bus)  # type: ignore[arg-type]
    meta = {"questions": [1], "evidence": {"e": 1}}
    out = await c._store_brief("t", "Title", "Body", meta)
    assert added[0].tenant_id == "t"
    assert added[0].body == "Body"
    assert added[0].source_type == "brief"
    assert out["id"] == str(added[0].id)
    assert (out["title"], out["body"]) == ("Title", "Body")
    assert out["questions"] == [1]
    assert out["evidence"] == {"e": 1}
    payload = bus.emit.call_args.args[1]
    assert payload["notification_id"] == out["id"]
    assert payload["title"] == "Title"


@pytest.mark.asyncio
async def test_silent_when_nothing_to_say(monkeypatch: pytest.MonkeyPatch) -> None:
    c = _composer(monkeypatch, TUESDAY)
    assert await c.compose_daily("t") is None
    c._store_brief.assert_not_called()  # type: ignore[attr-defined]


@pytest.mark.asyncio
async def test_monday_sections_only_on_monday(monkeypatch: pytest.MonkeyPatch) -> None:
    res = await _composer(monkeypatch, MONDAY).compose_daily("t")
    assert res is not None
    assert "## Tech watch" in res["body"]
    assert "## Money this week" in res["body"]
    assert "Map line" not in res["body"]

    res = await _composer(monkeypatch, TUESDAY).compose_daily("t")
    assert res is None


@pytest.mark.asyncio
async def test_sunday_adds_map_week_line(monkeypatch: pytest.MonkeyPatch) -> None:
    res = await _composer(monkeypatch, SUNDAY).compose_daily("t")
    assert res is not None
    assert "- Map line" in res["body"]
    assert "## Memory" in res["body"]

    c = _composer(monkeypatch, SUNDAY, _map_week_line=None)
    assert await c.compose_daily("t") is None


@pytest.mark.asyncio
async def test_core_only_and_metadata_stored(monkeypatch: pytest.MonkeyPatch) -> None:
    c = _composer(
        monkeypatch,
        TUESDAY,
        _collect_held_notifications=[{"id": "n1", "title": "Fire", "priority": "critical"}],
    )
    res = await c.compose_daily("t")
    assert res is not None
    assert "[critical] Fire" in res["body"]
    tenant, title, _body, meta = c._store_brief.call_args.args  # type: ignore[attr-defined]
    assert tenant == "t"
    assert title == "Daily Brief — 2026-12-15"
    assert meta["held_notification_ids"] == ["n1"]
    assert meta["connectors"] is None


class _ScalarSession(_Session):
    def __init__(self, values: list[Any]) -> None:
        self._values = list(values)

    async def scalar(self, _stmt: Any) -> Any:
        return self._values.pop(0)


@pytest.mark.asyncio
async def test_capture_summary_counts_and_defaults() -> None:
    since = datetime(2026, 12, 14, tzinfo=UTC)
    c = BriefComposer(lambda: _ScalarSession([3, 4, 5, 2]))  # type: ignore[arg-type]
    assert await c._capture_summary("t", since) == {
        "captures": 3,
        "memories": 4,
        "decisions": 5,
        "total": 12,
        "pending_approval": 2,
    }
    c = BriefComposer(lambda: _ScalarSession([None, None, None, None]))  # type: ignore[arg-type]
    assert await c._capture_summary("t", since) == {
        "captures": 0,
        "memories": 0,
        "decisions": 0,
        "total": 0,
        "pending_approval": 0,
    }


class _GetTodaySession(_Session):
    def __init__(self, notif: Any) -> None:
        self._notif = notif

    async def execute(self, _stmt: Any) -> Any:
        notif = self._notif

        class _Scalars:
            def first(self) -> Any:
                return notif

        class _Result:
            def scalars(self) -> _Scalars:
                return _Scalars()

        return _Result()


@pytest.mark.asyncio
async def test_get_today_returns_none_or_dict() -> None:
    c = BriefComposer(lambda: _GetTodaySession(None))  # type: ignore[arg-type]
    assert await c.get_today("t") is None

    notif = SimpleNamespace(
        id="abc",
        title="T",
        body="B",
        created_at=SUNDAY,
        extra_metadata={"k": 1},
        is_read=False,
    )
    c = BriefComposer(lambda: _GetTodaySession(notif))  # type: ignore[arg-type]
    out = await c.get_today("t")
    assert out == {
        "id": "abc",
        "title": "T",
        "body": "B",
        "created_at": SUNDAY.isoformat(),
        "metadata": {"k": 1},
        "is_read": False,
    }


def test_format_approvals_line_age() -> None:
    first = datetime(2026, 12, 10, tzinfo=UTC)
    line = BriefComposer.format_approvals_line([("pr", 2, first), ("plan", 1, None)], MONDAY)
    assert line == "3 approvals waiting (oldest 4 days): pr 2, plan 1."
    line = BriefComposer.format_approvals_line([("pr", 1, None)], MONDAY)
    assert line == "1 approval waiting: pr 1."
    assert BriefComposer.format_approvals_line([("pr", 0, first)], MONDAY) is None


@pytest.mark.asyncio
async def test_extra_section_alone_is_not_silent(monkeypatch: pytest.MonkeyPatch) -> None:
    c = _composer(monkeypatch, TUESDAY, _approvals_line="2 approvals pending")
    res = await c.compose_daily("t")
    assert res is not None
    assert "## Waiting for you\n- 2 approvals pending" in res["body"]

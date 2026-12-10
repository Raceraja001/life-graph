"""Still true? answers and who is due (AC-9), and the Sunday map line (AC-10)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from types import SimpleNamespace

from life_graph.services import memory_map, still_true


def test_read_answer() -> None:
    assert still_true.read_answer("Yes") == ("yes", None, "")
    assert still_true.read_answer(" still true ") == ("yes", None, "")
    assert still_true.read_answer("ended") == ("ended", None, "")
    assert still_true.read_answer("No") == ("ended", None, "")
    assert still_true.read_answer("ended 2026-03") == ("ended", date(2026, 3, 1), "")
    assert still_true.read_answer("not anymore since 2025") == ("ended", date(2025, 1, 1), "")
    kind, _, new = still_true.read_answer("No, now works at Zoho")
    assert kind == "changed" and new == "No, now works at Zoho"


def _mem(days_ago: int, **props):
    return SimpleNamespace(
        properties={"map_changes": True, **props},
        valid_until=None,
        created_at=datetime.now(UTC) - timedelta(days=days_ago),
    )


def test_due() -> None:
    today = datetime.now(UTC).date()
    assert still_true._due(_mem(40), today)
    assert not still_true._due(_mem(10), today)  # saved too recently
    assert not still_true._due(_mem(40, map_changes=False), today)  # a fixed fact
    assert not still_true._due(
        _mem(40, map_checked=(today - timedelta(days=30)).isoformat()), today
    )
    assert still_true._due(_mem(400, map_checked=(today - timedelta(days=200)).isoformat()), today)
    assert not still_true._due(_mem(40, owner_until="2026-01-01"), today)  # already ended
    future = (today + timedelta(days=90)).isoformat()
    assert not still_true._due(_mem(40, map_when={"from": future}), today)  # a plan
    assert not still_true._due(_mem(40, map_check_asked=today.isoformat()), today)


def test_map_week_line_counts_only() -> None:
    """AC-10: the Sunday brief line carries counts, never memory words."""
    assert memory_map.week_line({"memories": 0, "links": 0, "areas": 0}) is None
    line = memory_map.week_line({"memories": 12, "links": 3, "areas": 2})
    assert line and "12 new memories" in line and "Map → New" in line

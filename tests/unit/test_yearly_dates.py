"""Yearly dates: validity, next occurrence, wording (services/yearly_dates.py, AC-11)."""

from __future__ import annotations

from datetime import date

from life_graph.services import yearly_dates
from life_graph.services.notifications import due


def test_valid() -> None:
    assert yearly_dates.valid(3, 12) == (3, 12, None)
    assert yearly_dates.valid("2", "29", "1992") == (2, 29, 1992)
    assert yearly_dates.valid(2, 30) is None
    assert yearly_dates.valid(13, 1) is None
    assert yearly_dates.valid(4, 31) is None
    assert yearly_dates.valid(5, 1, 1800) == (5, 1, None)  # an odd year is dropped, not the date


def test_next_on() -> None:
    today = date(2026, 12, 10)
    assert yearly_dates.next_on(12, 10, today) == today
    assert yearly_dates.next_on(12, 9, today) == date(2027, 12, 9)
    assert yearly_dates.next_on(3, 12, today) == date(2027, 3, 12)
    assert yearly_dates.next_on(2, 29, date(2027, 1, 1)) == date(2027, 2, 28)
    assert yearly_dates.next_on(2, 29, date(2028, 1, 1)) == date(2028, 2, 29)


def test_describe() -> None:
    row = {"name": "wife", "kind": "birthday", "turns": 32, "label": None}
    assert yearly_dates.describe(row) == "wife's birthday (turns 32)"
    assert yearly_dates.describe({**row, "name": "Raja", "turns": None}) == "Your birthday"
    ann = {"name": "wife", "kind": "anniversary", "turns": 10, "label": "Wedding anniversary"}
    assert yearly_dates.describe(ann) == "Wedding anniversary — wife (10 years)"


def test_phone_notification_on_the_day_only() -> None:
    rows = [
        {
            "id": "a",
            "name": "son",
            "kind": "birthday",
            "turns": 6,
            "label": None,
            "next": "2026-12-10",
            "in_days": 0,
        },
        {
            "id": "b",
            "name": "wife",
            "kind": "birthday",
            "turns": None,
            "label": None,
            "next": "2026-12-13",
            "in_days": 3,
        },
    ]
    items = due.date_items(rows, date(2026, 12, 10), hour=9)
    assert [i.title for i in items] == ["son's birthday (turns 6)"]
    assert items[0].key == "date:a:2026-12-10:today"
    assert due.date_items(rows, date(2026, 12, 10), hour=6) == []  # before the morning

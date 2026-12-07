"""Unit tests for _titles and _plural helpers in the morning report compose module."""

from __future__ import annotations

from life_graph.services.morning_report.compose import _plural, _titles


class TestPlural:
    """_plural formats a count with singular or plural word."""

    def test_plural_singular(self):
        assert _plural(1, "task") == "1 task"

    def test_plural_plural(self):
        assert _plural(2, "task") == "2 tasks"

    def test_plural_zero(self):
        assert _plural(0, "task") == "0 tasks"

    def test_plural_with_different_word(self):
        assert _plural(1, "night-shift task") == "1 night-shift task"
        assert _plural(5, "night-shift task") == "5 night-shift tasks"


class TestTitles:
    """_titles joins items with commas and adds \"and N more\" when truncated."""

    def test_titles_empty(self):
        assert _titles([]) == ""

    def test_titles_one(self):
        assert _titles(["Deploy"]) == "Deploy"

    def test_titles_two(self):
        assert _titles(["Deploy", "Review"]) == "Deploy, Review"

    def test_titles_three(self):
        assert _titles(["Deploy", "Review", "Test"]) == "Deploy, Review, Test"

    def test_titles_four_shows_three_and_one_more(self):
        assert _titles(["A", "B", "C", "D"]) == "A, B, C and 1 more"

    def test_titles_five_shows_three_and_two_more(self):
        assert _titles(["A", "B", "C", "D", "E"]) == "A, B, C and 2 more"

    def test_titles_many_shows_correct_more_count(self):
        items = [f"item-{i}" for i in range(10)]
        result = _titles(items)
        assert result == "item-0, item-1, item-2 and 7 more"

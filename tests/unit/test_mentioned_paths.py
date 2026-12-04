"""mentioned_paths: repository paths named in an instruction (escalation ladder scope check)."""

from __future__ import annotations

from life_graph.drivers.escalation import mentioned_paths


def test_directory_path_and_trailing_slash_directory():
    text = "change life_graph/drivers/escalation.py and everything under app/api/"
    assert mentioned_paths(text) == ["life_graph/drivers/escalation.py", "app/api/"]


def test_bare_file_name():
    assert mentioned_paths("bump the version in pyproject.toml now") == ["pyproject.toml"]


def test_dot_file():
    assert mentioned_paths("never touch .env please") == [".env"]


def test_url_scheme_is_not_a_path():
    found = mentioned_paths("see https://example.com/docs for details")
    assert all("://" not in p for p in found)
    assert "https" not in found


def test_duplicates_are_removed_keeping_first_order():
    text = "edit src/a.py, then b.py, then ./src/a.py and src/a.py again"
    assert mentioned_paths(text) == ["src/a.py", "b.py"]


def test_empty_and_none():
    assert mentioned_paths("") == []
    assert mentioned_paths(None) == []

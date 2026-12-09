"""The v2 library as reference data (services/tool_library, scripts/import_v2_library.py)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

from life_graph.services import tool_library
from life_graph.services.tool_library import features_brief, find_tool, load, parse

ROOT = Path(__file__).resolve().parents[2]


def _import_script():
    spec = importlib.util.spec_from_file_location(
        "import_v2_library", ROOT / "scripts" / "import_v2_library.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


LIB = parse(
    {
        "tools": [
            {
                "id": "opencode",
                "name": "OpenCode",
                "repo": "anomalyco/opencode",
                "url": "https://opencode.ai",
                "features": ["plan-first"],
            },
            {
                "id": "claude-code",
                "name": "Claude Code",
                "repo": "anthropics/claude-code",
                "url": "https://code.claude.com/docs",
            },
            {
                "id": "claude-desktop",
                "name": "Claude desktop app",
                "repo": None,
                "url": "https://claude.ai/download",
            },
            {
                "id": "cursor",
                "name": "Cursor (now Grok Build)",
                "repo": None,
                "url": "https://cursor.com",
            },
            {"id": "orca", "name": "Orca", "repo": "stablyai/orca", "url": "https://orca.dev"},
            {
                "id": "forge",
                "name": "Forge",
                "repo": "antoinezambelli/forge",
                "url": "https://github.com/antoinezambelli/forge",
            },
            {
                "id": "weave-router",
                "name": "Weave Router (workweave/router)",
                "repo": "weave-os/router",
                "url": "https://github.com/weave-os/router",
            },
            {
                "id": "agent-memory",
                "name": "agent-memory",
                "repo": "tigerless-labs/agent-memory",
                "url": None,
            },
        ],
        "features": [
            {
                "id": "plan-first",
                "name": "Approve a plan first",
                "what": "You approve a plan.",
                "ours": "works",
            },
            {
                "id": "memory-files",
                "name": "Memory as readable files",
                "what": "Plain files.",
                "ours": "no",
            },
        ],
    }
)


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        ("OpenCode adds plan mode", "opencode"),
        ("opencode 1.4 released", "opencode"),  # CamelCase names match in any case
        ("Claude Code 2.5 adds hooks", "claude-code"),  # the longest name wins
        ("Grok Build gets background agents", "cursor"),  # the new name
        ("Cursor 3 ships an agents window", "cursor"),
        ("Orca ships worktree review", "orca"),
        ("orca whales seen off the coast", None),  # a plain word keeps its capital
        ("A forge for agents", None),  # ordinary words: repository or site only
        ("Open source LLM router with fallback", None),  # a repo's bare name is not a name
        ("agent memory for coding agents", None),  # written as it is, hyphen and all
        ("Frobnicator 1.0, a new coding agent", None),
    ],
)
def test_find_tool_by_title(title, expected):
    tool = find_tool(title, library=LIB)
    assert (tool.id if tool else None) == expected


def test_find_tool_by_source_then_by_summary():
    assert (
        find_tool(
            "v1.2 released",
            source_url="https://github.com/antoinezambelli/forge/releases",
            library=LIB,
        ).id
        == "forge"
    )
    assert (
        find_tool("What's new", source_url="https://opencode.ai/changelog", library=LIB).id
        == "opencode"
    )
    # A shared host says nothing about the tool.
    assert (
        find_tool("What's new", source_url="https://github.com/someone/else", library=LIB) is None
    )
    assert find_tool("A new release", "OpenCode now plans first.", library=LIB).id == "opencode"
    # A summary naming two tools is a comparison, not news about one of them.
    assert find_tool("Agents compared", "OpenCode against Orca.", library=LIB) is None


def test_features_brief_lists_each_feature_with_ours():
    text = features_brief(LIB)
    assert "- plan-first: Approve a plan first — You approve a plan. (ours: works)" in text
    assert "(ours: no)" in text
    assert features_brief(parse({})) == ""


def test_imported_file_loads_and_is_consistent():
    library = load()
    counts = library.counts()
    assert counts["tools"] >= 100 and counts["features"] >= 40 and counts["debates"] >= 10
    assert len({t.id for t in library.tools}) == counts["tools"]
    feature_ids = set(library.feature_by_id)
    assert all(f in feature_ids for t in library.tools for f in t.features)
    assert library.by_id["orca"].repo == "stablyai/orca"
    assert library.source.get("path") == "race-app/docs/v2/content"


def test_missing_file_is_an_empty_library(monkeypatch, tmp_path):
    load.cache_clear()
    monkeypatch.setattr(tool_library, "LIBRARY_FILE", tmp_path / "missing.json")
    try:
        assert load().tools == ()
        assert find_tool("OpenCode adds plan mode") is None
    finally:
        load.cache_clear()


def _write(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def test_import_script_builds_a_stable_library(tmp_path):
    script = _import_script()
    src = tmp_path / "content"
    _write(
        src / "tools" / "terminal.json",
        [
            {
                "id": "opencode",
                "name": "OpenCode",
                "repo": "anomalyco/opencode",
                "type": "terminal",
                "features": {"plan-first": "https://opencode.ai/docs"},
                "sources": ["x"],
                "checked": "2026-12-08",
            },
        ],
    )
    _write(src / "tools" / "x.example.json", [{"id": "skipped", "name": "Skipped"}])
    _write(src / "apps" / "opencode.json", {"id": "opencode"})
    _write(
        src / "features.json",
        [{"id": "plan-first", "name": "Approve a plan first", "oursWhy": "built"}],
    )
    _write(
        src / "debates" / "a.json",
        {
            "id": "a",
            "order": 1,
            "title": "T",
            "status": "decided",
            "decision": {"choice": "C", "date": "2026-12-08", "why": "W"},
            "options": [],
        },
    )
    _write(
        src / "best.json",
        [{"piece": "tasks", "picks": [{"tool": "opencode", "why": "w", "source": "s"}]}],
    )
    _write(src / "watch.json", {"tools": [{"name": "OpenCode", "tool": "opencode", "feed": None}]})
    _write(
        src / "live-facts.json",
        {
            "anomalyco/opencode": {
                "stars": 10,
                "licence": "MIT",
                "release": "v1",
                "releaseDate": "2026-12-01",
                "archived": False,
                "codeKB": 5,
                "checked": "2026-12-08",
            }
        },
    )
    library = script.build(src)
    assert script.check(library) == []
    tool = library["tools"][0]
    assert [t["id"] for t in library["tools"]] == ["opencode"]
    assert tool["features"] == ["plan-first"] and tool["deep_card"] is True
    assert tool["facts"]["release"] == "v1" and "codeKB" not in tool["facts"]
    assert library["features"][0]["ours_why"] == "built"
    assert library["debates"][0]["decision"]["choice"] == "C"
    assert library["counts"] == {
        "tools": 1,
        "with_repo": 1,
        "deep_cards": 1,
        "features": 1,
        "debates": 1,
        "decided": 1,
        "watched": 1,
    }
    assert script.render(script.build(src)) == script.render(library)  # stable output


def test_import_script_reports_a_link_to_nothing(tmp_path):
    script = _import_script()
    library = {
        "tools": [{"id": "a", "features": ["nope"]}, {"id": "a", "features": []}],
        "features": [],
        "best": [{"piece": "p", "picks": [{"tool": "ghost"}]}],
    }
    assert script.check(library) == [
        "tool id 'a' appears twice",
        "tool a: unknown feature 'nope'",
        "best.json: no tool 'ghost'",
    ]

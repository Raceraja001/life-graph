"""The tech watch with the v2 library, without a database (AC-10.15 to AC-10.17):
findings about a known tool read as a change, unknown tools as new, and what the
library already records is not news."""

from __future__ import annotations

from types import SimpleNamespace

from life_graph.services import feature_ideas
from life_graph.services.tool_library import parse
from life_graph.services.web_research import digest_text, library_already_knows

LIB = parse(
    {
        "tools": [
            {
                "id": "opencode",
                "name": "OpenCode",
                "repo": "anomalyco/opencode",
                "features": ["plan-first"],
            },
        ],
        "features": [
            {"id": "plan-first", "name": "Approve a plan first", "ours": "works"},
            {"id": "memory-files", "name": "Memory as readable files", "ours": "no"},
        ],
    }
)


def _row(**kw):
    base = {
        "title": "Plan mode",
        "source_url": "https://opencode.ai/changelog",
        "fit": None,
        "suggestion": None,
        "library_tool": None,
        "library_feature": None,
    }
    return SimpleNamespace(**{**base, **kw})


def test_a_known_tool_reads_as_a_change_with_what_we_have():
    row = _row(
        title="Memory files added",
        library_tool="opencode",
        library_feature="memory-files",
        fit="new",
        suggestion="Keep memories as files.",
    )
    assert digest_text(row, LIB) == (
        "OpenCode (in the library): Memory files added [we don't have this; library feature:"
        " Memory as readable files, ours: no; idea: Keep memories as files.]"
        " — https://opencode.ai/changelog"
    )


def test_an_unknown_tool_is_new_not_yet_looked_at_on_tools_topics_only():
    row = _row(title="Frobnicator 1.0 released", source_url="https://f.example/1")
    assert digest_text(row, LIB) == (
        "New, not yet looked at: Frobnicator 1.0 released — https://f.example/1"
    )
    # A models topic, or no library at all, reads as before.
    assert (
        digest_text(row, LIB, tools_topic=False) == "Frobnicator 1.0 released — https://f.example/1"
    )
    assert digest_text(row, parse({})) == "Frobnicator 1.0 released — https://f.example/1"


def test_what_the_library_already_records_is_not_news():
    assert library_already_knows(_row(library_tool="opencode", library_feature="plan-first"), LIB)
    assert not library_already_knows(
        _row(library_tool="opencode", library_feature="memory-files"), LIB
    )
    assert not library_already_knows(_row(library_tool="opencode"), LIB)
    assert not library_already_knows(_row(library_feature="plan-first"), LIB)


def test_the_assessor_names_only_a_library_feature():
    ids = {"a"}
    features = {"plan-first"}
    item = {"id": "a", "is_feature": True, "fit": "have", "library_feature": "plan-first"}
    assert (
        feature_ideas.validate(item, ids, library_features=features)["library_feature"]
        == "plan-first"
    )
    made_up = {**item, "library_feature": "time-travel"}
    assert (
        feature_ideas.validate(made_up, ids, library_features=features)["library_feature"] is None
    )
    not_feature = {**item, "is_feature": False}
    assert (
        feature_ideas.validate(not_feature, ids, library_features=features)["library_feature"]
        is None
    )


def test_the_assessor_brief_carries_the_library_features(monkeypatch):
    from life_graph.services import tool_library

    monkeypatch.setattr(tool_library, "load", lambda: LIB)
    brief = feature_ideas.assessor_brief()
    assert brief.startswith(feature_ideas.ASSESSOR_BRIEF)
    assert feature_ideas.LIBRARY_HEADING in brief
    assert "- memory-files: Memory as readable files" in brief and "(ours: no)" in brief
    monkeypatch.setattr(tool_library, "load", lambda: parse({}))
    assert feature_ideas.LIBRARY_HEADING not in feature_ideas.assessor_brief()

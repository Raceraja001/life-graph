"""query_type_filter (services/memory/snapshot_experiments.py): which items B keeps."""

from __future__ import annotations

from types import SimpleNamespace

from life_graph.services.memory.snapshot_experiments import query_type_filter

QUERY = "postgres queue"
MATCHING = "we run the postgres queue"
UNRELATED = "banana smoothie recipe"


def _item(kind, ident, reason="search_hit", content=MATCHING):
    ref = SimpleNamespace(kind=kind, key=lambda: f"{kind}:{ident}")
    return SimpleNamespace(source_ref=ref, reason=reason, content=content)


def _run(items, types, support=None, protected=None, query=QUERY):
    return query_type_filter(
        query, items, support or {}, frozenset(types), protected or set()
    )


def test_pulled_reason_is_kept_even_when_unrelated():
    item = _item("memory", "1", reason="goal_record", content=UNRELATED)
    kept, out, asked = _run([item], {"goal"})
    assert kept == [item] and out == [] and asked == set()


def test_standing_kind_asked_for_is_kept_without_support():
    item = _item("decision", "d", reason="current_decision", content=UNRELATED)
    kept, out, asked = _run([item], {"decision"})
    assert kept == [item] and out == []
    assert asked == {"decision:d"}


def test_standing_kind_not_asked_but_supported_is_kept():
    item = _item("decision", "d", reason="search_hit", content=MATCHING)
    kept, out, asked = _run([item], {"fact"})
    assert kept == [item] and out == [] and asked == set()


def test_standing_kind_not_asked_and_unsupported_is_left_out():
    item = _item("intention", "i", reason="search_hit", content=UNRELATED)
    kept, out, asked = _run([item], {"decision"})
    assert kept == [] and out == [item] and asked == set()


def test_support_text_overrides_item_content():
    item = _item("decision", "d", content=UNRELATED)
    kept, out, _ = _run([item], {"fact"}, support={"decision:d": MATCHING})
    assert kept == [item] and out == []


def test_protected_key_is_kept_despite_failing_filter():
    item = _item("intention", "i", content=UNRELATED)
    kept, out, _ = _run([item], {"decision"}, protected={"intention:i"})
    assert kept == [item] and out == []


def test_wanted_reason_is_recorded_even_when_left_out():
    # Reason is a wanted standing set, but the item's own kind is not asked for.
    item = _item("intention", "i", reason="current_decision", content=UNRELATED)
    kept, out, asked = _run([item], {"decision"})
    assert out == [item] and kept == []
    assert asked == {"intention:i"}


def test_narrow_query_keeps_memory_that_supports_a_term():
    item = _item("memory", "m", content=MATCHING)
    kept, out, _ = _run([item], {"goal"})
    assert kept == [item] and out == []


def test_narrow_query_keeps_memory_naming_the_kind():
    item = _item("memory", "m", content="my goal is banana smoothies")
    kept, out, _ = _run([item], {"goal"})
    assert kept == [item] and out == []


def test_narrow_query_drops_unrelated_memory():
    item = _item("memory", "m", content=UNRELATED)
    kept, out, _ = _run([item], {"goal"})
    assert kept == [] and out == [item]


def test_wide_type_makes_query_not_narrow():
    item = _item("memory", "m", content=UNRELATED)
    kept, out, _ = _run([item], {"goal", "fact"})
    assert kept == [item] and out == []


def test_other_kinds_are_kept_under_narrow_query():
    item = _item("document", "x", content=UNRELATED)
    kept, out, _ = _run([item], {"goal"})
    assert kept == [item] and out == []


def test_empty_items_and_unmapped_types():
    assert _run([], {"goal", "history"}) == ([], [], set())


def test_order_is_preserved_across_kept_and_left_out():
    a = _item("memory", "a", content=UNRELATED)
    b = _item("document", "b", content=UNRELATED)
    c = _item("memory", "c", content=UNRELATED)
    d = _item("document", "d", content=UNRELATED)
    kept, out, _ = _run([a, b, c, d], {"goal"})
    assert kept == [b, d] and out == [a, c]

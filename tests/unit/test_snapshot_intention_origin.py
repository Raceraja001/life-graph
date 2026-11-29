import types

from life_graph.services.memory.snapshot import (
    EXTRACTED,
    IMPORTED,
    MODEL_PROPOSED,
    intention_origin,
)


def test_intention_origin_nudge_returns_extracted():
    i = types.SimpleNamespace(trigger_type="nudge", context_match=None)
    assert intention_origin(i) == EXTRACTED


def test_intention_origin_jarvis_returns_model_proposed():
    i = types.SimpleNamespace(trigger_type="other", context_match={"set_by": "jarvis"})
    assert intention_origin(i) == MODEL_PROPOSED


def test_intention_origin_default_imported_when_empty_context_match():
    i = types.SimpleNamespace(trigger_type="other", context_match={})
    assert intention_origin(i) == IMPORTED


def test_intention_origin_default_imported_when_context_match_not_dict():
    i = types.SimpleNamespace(trigger_type="other", context_match=[1, 2, 3])
    assert intention_origin(i) == IMPORTED

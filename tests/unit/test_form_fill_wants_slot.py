import pytest

from life_graph.services.form_fill import wants_slot

class DummyMemory:
    def __init__(self, *, properties=None, source_type="x", trust_tier="y"):
        self.properties = properties or {}
        self.source_type = source_type
        self.trust_tier = trust_tier

# Helper to patch evidence_of

def _patch_evidence(monkeypatch, return_value):
    monkeypatch.setattr(
        "life_graph.core.evidence.evidence_of",
        lambda source_type, trust_tier, props: return_value,
    )

# 1. slot present

def test_wants_slot_has_slot(monkeypatch):
    _patch_evidence(monkeypatch, "said")
    mem = DummyMemory(properties={"slot": "work.employer"})
    assert not wants_slot(mem)

# 2. slot_checked present

def test_wants_slot_slot_checked(monkeypatch):
    _patch_evidence(monkeypatch, "said")
    mem = DummyMemory(properties={"slot_checked": True})
    assert not wants_slot(mem)

# 3. kind == "episode"

def test_wants_slot_kind_episode(monkeypatch):
    _patch_evidence(monkeypatch, "said")
    mem = DummyMemory(properties={"kind": "episode"})
    assert not wants_slot(mem)

# 4. certainty == "hedged"

def test_wants_slot_certainty_hedged(monkeypatch):
    _patch_evidence(monkeypatch, "said")
    mem = DummyMemory(properties={"certainty": "hedged"})
    assert not wants_slot(mem)

# 5. polarity == "negate"

def test_wants_slot_polarity_negate(monkeypatch):
    _patch_evidence(monkeypatch, "said")
    mem = DummyMemory(properties={"polarity": "negate"})
    assert not wants_slot(mem)

# 6. evidence_of decision point: true and false

def test_wants_slot_evidence_of(monkeypatch):
    # When evidence_of returns "said" -> True
    _patch_evidence(monkeypatch, "said")
    mem = DummyMemory(properties={})
    assert wants_slot(mem)
    # When evidence_of returns something else -> False
    _patch_evidence(monkeypatch, "unknown")
    assert not wants_slot(mem)


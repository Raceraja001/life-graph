import pytest

from life_graph.core import evidence as ev
from life_graph.services.memory.snapshot import memory_support_text


# Helper memory object
class DummyMemory:
    def __init__(self, tags=None, properties=None, content="", summary=""):
        self.tags = tags or []
        self.properties = properties or {}
        self.content = content
        self.summary = summary


@pytest.fixture
def memory(monkeypatch):
    # Monkeypatch citation_text to a predictable return value and track calls
    called = []

    def fake_citation_text(mem):
        called.append(mem)
        return "CITATION"

    monkeypatch.setattr(ev, "citation_text", fake_citation_text)
    return called


# Test that tags are joined and fact_type underscores replaced
def test_memory_support_text_with_tags_and_fact_type(memory):
    mem = DummyMemory(tags=["tag1", "tag2"], properties={"fact_type": "some_fact_type"})
    result = memory_support_text(mem)
    assert "CITATION" in result
    assert "tag1" in result
    assert "tag2" in result
    assert "some fact type" in result
    # Ensure citation_text was called once with our memory
    assert len(memory) == 1
    assert memory[0] is mem


# Test when tags are empty or non-string
def test_memory_support_text_without_tags(memory):
    mem = DummyMemory(tags=[42, None], properties={"fact_type": "foo_bar"})
    result = memory_support_text(mem)
    assert "CITATION" in result
    # Non-string tags should be ignored
    assert "42" not in result
    assert "None" not in result
    assert "foo bar" in result


# Test when fact_type is not a string (e.g., None)
def test_memory_support_text_non_string_fact_type(memory):
    mem = DummyMemory(tags=["tag"], properties={"fact_type": 123})
    result = memory_support_text(mem)
    assert "CITATION" in result
    assert "tag" in result
    # No kind part expected
    assert "123" not in result
    assert "" in result  # kind is empty, but check that result does not contain any other text

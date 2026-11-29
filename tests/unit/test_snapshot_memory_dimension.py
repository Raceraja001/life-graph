from life_graph.services.memory.snapshot import memory_dimension


class Dummy:
    def __init__(self, properties=None, tags=None):
        self.properties = properties
        self.tags = tags


def test_memory_dimension_fact_type_non_empty_and_trimmed():
    # fact_type longer than 40 characters should be trimmed and lowercased
    fact_type = "A" * 50
    m = Dummy(properties={"fact_type": fact_type})
    result = memory_dimension(m)
    assert result == fact_type.lower()[:40]


def test_memory_dimension_fact_type_non_string_uses_tags():
    # fact_type is non-string, so the function should fall back to tags
    m = Dummy(properties={"fact_type": 123}, tags=["TagOne"])
    result = memory_dimension(m)
    assert result == "tagone"


def test_memory_dimension_fact_type_empty_uses_tags():
    # fact_type is empty string, tags provide the dimension
    m = Dummy(properties={"fact_type": "   "}, tags=["TagTwo"])
    result = memory_dimension(m)
    assert result == "tagtwo"


def test_memory_dimension_no_tags_returns_memory():
    # No tags and empty fact_type should return default "memory"
    m = Dummy(properties={"fact_type": ""}, tags=None)
    result = memory_dimension(m)
    assert result == "memory"


def test_memory_dimension_tags_with_non_empty_string():
    # tags list contains a non-empty string, should be used
    m = Dummy(properties={"fact_type": ""}, tags=["TagThree", 123])
    result = memory_dimension(m)
    assert result == "tagthree"


def test_memory_dimension_tags_only_empty_or_non_string_returns_memory():
    # tags list contains only empty string or non-string, default to "memory"
    m = Dummy(properties={"fact_type": ""}, tags=["", "", 456])
    result = memory_dimension(m)
    assert result == "memory"

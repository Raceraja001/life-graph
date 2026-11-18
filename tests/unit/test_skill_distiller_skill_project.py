from life_graph.services.skill_distiller import skill_project



def test_skill_project_with_project_property_returns_project():
    assert skill_project(tags=["foo"], properties={"project": "Alpha"}) == "Alpha"


def test_skill_project_unknown_project_uses_tags():
    assert skill_project(tags=["ProjectX"], properties={"project": "unknown"}) == "ProjectX"


def test_skill_project_empty_project_and_base_tags_returns_none():
    assert skill_project(tags=["skill", "dev-agent"], properties={"project": ""}) is None


def test_skill_project_no_tags_no_properties_returns_none():
    assert skill_project(tags=None, properties=None) is None


def test_skill_project_multiple_tags_first_non_base():
    assert skill_project(tags=["skill", "ProjectY", "dev-agent"], properties={}) == "ProjectY"


def test_skill_project_project_property_whitespace_trimmed():
    assert skill_project(tags=["foo"], properties={"project": "  Beta  "}) == "Beta"

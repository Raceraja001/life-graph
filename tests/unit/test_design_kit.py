"""The design-kit generator through kit.py: every pair AA, same seed -> same files.

Runs the real Node generator; skipped when design-kit's node_modules is not
installed (CI's design-kit job runs the generator's own tests with Node).
"""

from __future__ import annotations

import pytest

from life_graph.services.design import contrast, kit

pytestmark = pytest.mark.skipif(bool(kit.availability()), reason=kit.availability() or "")

SEEDS = [
    {"brand": "#3b82f6"},
    {"brand": ["#e11d48", "#22c55e"], "feel": "vivid", "radius": "full"},
    {"brand": "#fde047", "feel": "calm", "density": "spacious"},
    {"brand": "#000000", "feel": "mono", "radius": "none"},
    {"brand": "#7c3aed", "feel": "playful", "fonts": {"heading": "Helvetica", "body": "Lora"}},
]


@pytest.fixture(autouse=True)
def fresh_cache():
    kit._cache.clear()
    yield
    kit._cache.clear()


@pytest.mark.parametrize("seed", SEEDS)
async def test_every_generated_pair_meets_aa(seed):
    import json

    out = await kit.generate(seed)
    tokens = json.loads(out["files"]["tokens.json"])
    result = contrast.check_tokens(tokens)  # life-graph's own check, not the generator's
    assert result["passed"], result["failing"]
    assert sorted(result["modes"]) == ["dark", "light"]
    assert set(out["files"]) == set(kit.FILES)


async def test_same_seed_same_files():
    seed = {"name": "Habit", "brand": "#16a34a", "feel": "calm"}
    first = await kit.generate(seed)
    kit._cache.clear()
    second = await kit.generate(dict(seed))
    assert first["files"] == second["files"]


async def test_house_rules_are_in_skill_md():
    from life_graph.services.design import house_rules

    out = await kit.generate({"brand": "#3b82f6"})
    assert house_rules.current().text in out["files"]["SKILL.md"]


async def test_bad_seed_is_a_seed_error_and_fonts_are_noted():
    with pytest.raises(kit.SeedError):
        await kit.generate({"brand": "blue"})
    out = await kit.normalise({"brand": "#123456", "fonts": {"heading": "Helvetica"}})
    assert out["seed"]["fonts"]["heading"] == "Inter"
    assert out["notes"][0]["from"] == "Helvetica"

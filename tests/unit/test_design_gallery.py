"""The style gallery data and describe-a-style -> seed."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from life_graph.services.design import gallery

ROOT = Path(__file__).resolve().parents[2]
FONTS = json.loads((ROOT / "design-kit" / "data" / "google-fonts.json").read_text())
GOOGLE = {s for slugs in FONTS["licences"].values() for s in slugs}


def _slug(family: str) -> str:
    return re.sub(r"[^a-z0-9]", "", family.lower())


def test_gallery_counts_match_its_entries():
    data = gallery.load()
    styles, excluded = data["styles"], data["excluded"]
    assert data["counts"]["imported"] == len(styles) > 50
    assert data["counts"]["adjusted"] == sum(s["status"] == "adjusted" for s in styles)
    assert data["counts"]["excluded"] == len(excluded)
    assert len({s["id"] for s in styles}) == len(styles)
    assert not {e["id"] for e in excluded} & {s["id"] for s in styles}
    assert all(e["reason"] for e in excluded)


def test_every_style_is_licensed_seeded_and_on_google_fonts():
    for style in gallery.load()["styles"]:
        assert style["licence"] in ("MIT", "Apache-2.0"), style["id"]
        seed = style["seed"]
        assert all(re.fullmatch(r"#[0-9a-f]{6}", c) for c in seed["brand"]), style["id"]
        for family in seed["fonts"].values():
            assert _slug(family) in GOOGLE, (style["id"], family)
        assert (style["status"] == "adjusted") == bool(style["adjusted"]), style["id"]
        if style["preview"]:
            assert style["preview"]["url"].startswith("https://raw.githubusercontent.com/bergside/")


def test_no_real_brand_clones():
    names = " ".join(s["id"] + " " + s["name"] for s in gallery.load()["styles"]).lower()
    for brand in (
        "claude",
        "codex",
        "twitter",
        "vercel",
        "supabase",
        "roku",
        "sega",
        "tetris",
        "pacman",
    ):
        assert brand not in names, brand


def test_list_filters():
    everything = gallery.list_styles()
    assert len(everything) == len(gallery.load()["styles"])
    assert all(s["source"] == "tweakcn" for s in gallery.list_styles(source="tweakcn"))
    assert all(s["status"] == "adjusted" for s in gallery.list_styles(status="adjusted"))
    clean = gallery.list_styles(query="clean")
    assert clean and all(
        "clean" in (s["id"] + s["name"] + s["description"]).lower() + " ".join(s["tags"])
        for s in clean
    )
    assert gallery.get_style("bergside/clean")["source_palette"]
    assert gallery.get_style("nope/nothing") is None


def test_rule_seed_reads_colour_mood_shape_and_type():
    seed, _ = gallery.rule_seed("A calm green habit app, rounded, serif headings, airy")
    assert seed["brand"] == [gallery.COLOURS["green"]]
    assert seed["feel"] == "calm"
    assert seed["radius"] == "lg"
    assert seed["density"] == "spacious"
    assert seed["fonts"]["heading"] == "Source Serif 4"


def test_rule_seed_takes_a_hex_and_falls_back_to_the_closest_style():
    seed, _ = gallery.rule_seed("brand #FF6600 and #003366, sharp corners")
    assert seed["brand"] == ["#ff6600", "#003366"] and seed["radius"] == "none"
    seed, matches = gallery.rule_seed("brutalism")
    assert matches and matches[0]["id"] == "bergside/brutalism"
    assert seed["brand"] == matches[0]["seed"]["brand"]
    seed, matches = gallery.rule_seed("zzz qqq")
    assert matches == [] and seed["brand"] == ["#2563eb"]


async def test_describe_without_the_model_is_rules_only():
    out = await gallery.describe("vibrant purple dashboard", use_model=False)
    assert out["source"] == "rules" and out["model_fields"] == []
    assert out["seed"]["feel"] == "vivid" and out["seed"]["density"] == "compact"
    assert out["seed"]["brand"][0] == gallery.COLOURS["purple"]


async def test_describe_takes_only_the_models_valid_fields(monkeypatch):
    async def ask(text):
        return {"brand": "#12ab34", "feel": "loud", "density": "spacious", "radius": "full",
                "heading_font": "Lora", "body_font": ""}  # fmt: skip

    monkeypatch.setattr(gallery, "_ask_model", ask)
    out = await gallery.describe("calm blue", use_model=True)
    assert out["source"] == "model"
    assert out["model_fields"] == ["brand", "density", "radius", "heading_font"]
    seed = out["seed"]
    assert seed["brand"] == ["#12ab34"] and seed["feel"] == "calm"  # "loud" is not a feel
    assert seed["fonts"]["heading"] == "Lora" and seed["fonts"]["body"] != ""


async def test_describe_survives_a_failing_model(monkeypatch):
    async def ask(text):
        raise ConnectionError("no local model")

    monkeypatch.setattr(gallery, "_ask_model", ask)
    out = await gallery.describe("red and bold", use_model=True)
    assert out["source"] == "rules" and out["seed"]["brand"] == [gallery.COLOURS["red"]]


@pytest.mark.parametrize(
    ("family", "package"),
    [
        ("Inter", "@fontsource/inter"),
        ("Source Serif 4", "@fontsource/source-serif-4"),
        ("JetBrains Mono", "@fontsource/jetbrains-mono"),
    ],  # fmt: skip
)
def test_fontsource_package(family, package):
    assert gallery.fontsource_package(family) == package

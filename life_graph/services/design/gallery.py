"""The style gallery: seeds imported from permissive style packs, and describe-a-style -> seed.

The data is ``data/gallery.json``, built by scripts/import_design_gallery.py from
pinned sources (bergside/awesome-design-skills, MIT; jnsahaj/tweakcn presets,
Apache-2.0). Each style carries its seed, its source and licence, a preview image
where the source's licence covers one, and ``status``: ``adjusted`` when the
source palette fails WCAG AA (the kit generated from the seed is contrast-solved,
so it differs from the source there). Styles that clone a real brand are left out
and listed with the reason.

:func:`describe` turns a sentence ("calm green, rounded, serif headings") into a
seed. The rule-based reading always runs (colour words, mood words, the closest
gallery styles); with ``design_describe_llm`` the local resident model is asked
first, in JSON-only mode, and anything it returns is checked field by field --
a bad field falls back to the rule-based value (LLM as advisor, CHARTER). Only the
sentence goes to the model, and only to the local one.
"""

from __future__ import annotations

import json
import logging
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from life_graph.config import settings
from life_graph.services.design.kit import DENSITIES, FEELS, RADII

logger = logging.getLogger(__name__)

_DATA = Path(__file__).with_name("data") / "gallery.json"
_HEX = re.compile(r"#[0-9a-fA-F]{6}\b")
_WORD = re.compile(r"[a-z]+")

COLOURS: dict[str, str] = {
    "red": "#dc2626", "crimson": "#be123c", "orange": "#ea580c", "coral": "#f97316",
    "amber": "#d97706", "gold": "#ca8a04", "yellow": "#eab308", "lime": "#65a30d",
    "green": "#16a34a", "forest": "#166534", "sage": "#5f7f63", "olive": "#6b7f2a",
    "emerald": "#059669", "mint": "#10b981", "teal": "#0d9488", "cyan": "#0891b2",
    "turquoise": "#0e9fa8", "sky": "#0284c7", "blue": "#2563eb", "navy": "#1e3a8a",
    "indigo": "#4f46e5", "violet": "#7c3aed", "purple": "#9333ea", "lavender": "#8b7fd6",
    "fuchsia": "#c026d3", "magenta": "#c026d3", "pink": "#db2777", "rose": "#e11d48",
    "brown": "#92400e", "terracotta": "#c2562f", "coffee": "#6f4e37", "beige": "#a8906b",
    "slate": "#475569", "grey": "#525252", "gray": "#525252", "black": "#171717",
    "charcoal": "#36393f",
}  # fmt: skip
_MOOD: tuple[tuple[str, frozenset[str]], ...] = (
    ("mono", frozenset({"monochrome", "mono", "greyscale", "grayscale", "black", "white"})),
    ("playful", frozenset({"playful", "fun", "friendly", "kids", "cheerful", "whimsical", "cute"})),
    ("vivid", frozenset({"bold", "vibrant", "vivid", "energetic", "bright", "neon", "loud", "punchy"})),
    ("calm", frozenset({"calm", "soft", "gentle", "relaxed", "quiet", "soothing", "peaceful", "warm"})),
    ("muted", frozenset({"muted", "serious", "corporate", "sober", "professional", "subdued", "business"})),
)  # fmt: skip
_DENSITY = (
    ("compact", frozenset({"dense", "compact", "data", "dashboard", "tight", "busy"})),
    ("spacious", frozenset({"airy", "spacious", "roomy", "generous", "breathing", "whitespace"})),
)
_RADIUS = (
    ("none", frozenset({"sharp", "square", "brutal", "brutalist", "angular", "boxy"})),
    ("full", frozenset({"pill", "pills", "bubbly", "round", "circular"})),
    ("lg", frozenset({"rounded", "soft", "friendly", "smooth", "curvy"})),
    ("sm", frozenset({"crisp", "precise", "technical"})),
)
_FONTS = (
    (frozenset({"mono", "monospace", "terminal", "code", "hacker", "technical"}),
     {"heading": "JetBrains Mono", "body": "Inter", "mono": "JetBrains Mono"}),
    (frozenset({"serif", "editorial", "classic", "elegant", "literary", "magazine", "luxury"}),
     {"heading": "Source Serif 4", "body": "Inter", "mono": "JetBrains Mono"}),
    (frozenset({"geometric", "modern", "startup"}),
     {"heading": "Poppins", "body": "Inter", "mono": "JetBrains Mono"}),
    (frozenset({"friendly", "playful", "rounded", "kids", "cheerful"}),
     {"heading": "Nunito", "body": "Nunito", "mono": "JetBrains Mono"}),
)  # fmt: skip
DEFAULT_FONTS = {"heading": "Inter", "body": "Inter", "mono": "JetBrains Mono"}

DESCRIBE_SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "style_seed",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "brand": {"type": "string", "description": "main brand colour as #rrggbb"},
                "feel": {"type": "string", "enum": list(FEELS)},
                "density": {"type": "string", "enum": list(DENSITIES)},
                "radius": {"type": "string", "enum": list(RADII)},
                "heading_font": {"type": "string", "description": "a Google Fonts family"},
                "body_font": {"type": "string", "description": "a Google Fonts family"},
            },
            "required": ["brand", "feel", "density", "radius", "heading_font", "body_font"],
            "additionalProperties": False,
        },
    },
}
_SYSTEM = (
    "You turn a short description of an app's visual style into design settings. Answer with JSON "
    "only. brand: one #rrggbb colour that fits the description. feel: balanced, calm, vivid, muted, "
    "playful or mono. density: compact, comfortable or spacious. radius: none, sm, md, lg or full. "
    "heading_font and body_font: Google Fonts families (e.g. Inter, Poppins, Nunito, Lora, Source "
    "Serif 4, JetBrains Mono). Never name or imitate a real brand."
)


@lru_cache(maxsize=1)
def load() -> dict[str, Any]:
    """The gallery file (empty when it is missing)."""
    try:
        return json.loads(_DATA.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        logger.warning("design gallery: %s could not be read", _DATA, exc_info=True)
        return {"styles": [], "excluded": [], "sources": [], "counts": {}}


def fontsource_package(family: str) -> str:
    """The @fontsource package for a family ("Source Serif 4" -> "@fontsource/source-serif-4")."""
    return "@fontsource/" + re.sub(r"[^a-z0-9]+", "-", family.lower()).strip("-")


def summary(style: dict[str, Any]) -> dict[str, Any]:
    """A style as the list shows it."""
    return {
        "id": style["id"],
        "name": style["name"],
        "source": style["source"],
        "licence": style["licence"],
        "description": style.get("description") or "",
        "tags": style.get("tags") or [],
        "preview": style.get("preview"),
        "status": style["status"],
        "seed": style["seed"],
    }


def list_styles(
    *, query: str | None = None, source: str | None = None, status: str | None = None
) -> list[dict[str, Any]]:
    words = set(_WORD.findall((query or "").lower()))
    out = []
    for style in load().get("styles") or []:
        if source and style["source"] != source:
            continue
        if status and style["status"] != status:
            continue
        if words and not words & _style_words(style):
            continue
        out.append(summary(style))
    return out


def get_style(style_id: str) -> dict[str, Any] | None:
    return next((s for s in load().get("styles") or [] if s["id"] == style_id), None)


def _style_words(style: dict[str, Any]) -> set[str]:
    text = " ".join(
        [style["id"], style["name"], style.get("description") or "", *(style.get("tags") or [])]
    )
    return set(_WORD.findall(text.lower()))


def closest(words: set[str], limit: int = 3) -> list[dict[str, Any]]:
    """Gallery styles sharing the most words with the description (ties: gallery order)."""
    scored = []
    for i, style in enumerate(load().get("styles") or []):
        score = len(words & _style_words(style))
        if score:
            scored.append((-score, i, style))
    return [s for _, _, s in sorted(scored, key=lambda t: (t[0], t[1]))[:limit]]


def _pick(words: set[str], table: tuple[tuple[str, frozenset[str]], ...], default: str) -> str:
    for value, keys in table:
        if words & keys:
            return value
    return default


def rule_seed(text: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """The deterministic reading of *text*: (seed, the closest gallery styles)."""
    lowered = text.lower()
    words = set(_WORD.findall(lowered))
    matches = closest(words)
    brand: list[str] = [h.lower() for h in _HEX.findall(text)][:2]
    if not brand:
        # Colour words in the order they appear.
        for word in _WORD.findall(lowered):
            if word in COLOURS and COLOURS[word] not in brand:
                brand.append(COLOURS[word])
        brand = brand[:2]
    base = matches[0]["seed"] if matches else None
    if not brand:
        brand = list(base["brand"]) if base else ["#2563eb"]
    feel = _pick(words, _MOOD, base["feel"] if base else "balanced")
    fonts = next((f for keys, f in _FONTS if words & keys), None)
    seed = {
        "brand": brand,
        "feel": feel,
        "density": _pick(words, _DENSITY, base["density"] if base else "comfortable"),
        "radius": _pick(words, _RADIUS, base["radius"] if base else "md"),
        "fonts": dict(fonts or (base["fonts"] if base else DEFAULT_FONTS)),
    }
    return seed, matches


def _merge_llm(seed: dict[str, Any], answer: Any) -> tuple[dict[str, Any], list[str]]:
    """*seed* with each valid field of the model's *answer*; the fields taken."""
    if not isinstance(answer, dict):
        return seed, []
    out, taken = dict(seed), []
    brand = answer.get("brand")
    if isinstance(brand, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", brand.strip()):
        out["brand"] = [brand.strip().lower(), *seed["brand"][1:2]]
        taken.append("brand")
    for key, allowed in (("feel", FEELS), ("density", DENSITIES), ("radius", RADII)):
        if answer.get(key) in allowed:
            out[key] = answer[key]
            taken.append(key)
    fonts = dict(seed["fonts"])
    for role in ("heading", "body"):
        value = answer.get(f"{role}_font")
        if isinstance(value, str) and 0 < len(value.strip()) <= 60:
            fonts[role] = value.strip()  # the kit replaces a non-Google font and says so
            taken.append(f"{role}_font")
    out["fonts"] = fonts
    return out, taken


async def _ask_model(text: str) -> Any:
    from life_graph.runtime import get_lm_client

    raw = await get_lm_client().chat_local_only(
        messages=[{"role": "system", "content": _SYSTEM}, {"role": "user", "content": text[:500]}],
        model=settings.lm_extraction_model or None,
        temperature=0.0,
        max_tokens=200,
        response_format=DESCRIBE_SCHEMA,
    )
    return json.loads(raw) if raw else None


async def describe(text: str, *, use_model: bool | None = None) -> dict[str, Any]:
    """A seed for a description: ``{seed, source, model_fields, matches}``.

    ``source`` is ``model`` when the local model supplied at least one field,
    else ``rules``.
    """
    text = (text or "").strip()
    seed, matches = rule_seed(text)
    taken: list[str] = []
    if use_model if use_model is not None else settings.design_describe_llm:
        try:
            seed, taken = _merge_llm(seed, await _ask_model(text))
        except Exception:  # noqa: BLE001 -- the rules already gave a seed
            logger.info("design describe: the local model gave no usable seed", exc_info=True)
    return {
        "seed": seed,
        "source": "model" if taken else "rules",
        "model_fields": taken,
        "matches": [summary(s) for s in matches],
    }

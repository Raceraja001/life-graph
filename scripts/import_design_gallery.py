"""Build the style gallery (life_graph/services/design/data/gallery.json) from pinned sources.

race-app docs/research/2026-12-03-new-app-design-decision.md, wave 1 item 3. Run by
hand when a source pin moves; the output is committed. Data only: the sources'
files are read as text (YAML front matter, a TypeScript object literal parsed as
data), nothing from them runs.

Sources (licences checked 2026-12-03, see THIRD_PARTY_NOTICES.md):

* bergside/awesome-design-skills (MIT): skills/<style>/DESIGN.md front matter
  (colours, fonts, radius, spacing) and the overview line; the
  registry-examples/<style>-marketing.png preview where one exists (MIT, linked at
  the pinned sha, not copied).
* jnsahaj/tweakcn (Apache-2.0): utils/theme-presets.ts, shadcn CSS-variable
  presets with light and dark palettes.

For each style the script extracts a seed (brand colour, feel, density, radius,
fonts), then:

* checks the SOURCE palette's text/background pairs against WCAG AA; a style whose
  palette fails is kept but marked ``adjusted`` (the kit generated from its seed
  is contrast-solved, so it differs from the source where the source failed);
* checks each font against the Google Fonts list (design-kit/data/google-fonts.json);
  any other font is replaced by the kit default for its category and noted;
* excludes styles that clone a real brand or product (:data:`EXCLUDED`), with the
  reason.

Usage::

    python scripts/import_design_gallery.py            # fetch at the pins, write gallery.json
    python scripts/import_design_gallery.py --check    # exit 1 if gallery.json would change
"""

from __future__ import annotations

import argparse
import colorsys
import json
import math
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from life_graph.services.design.contrast import contrast_ratio  # noqa: E402

OUT = ROOT / "life_graph" / "services" / "design" / "data" / "gallery.json"
FONTS = json.loads((ROOT / "design-kit" / "data" / "google-fonts.json").read_text())
FONT_LICENCE = {s: lic for lic, slugs in FONTS["licences"].items() for s in slugs}
DEFAULT_FONT = {"sans": "Inter", "serif": "Source Serif 4", "mono": "JetBrains Mono"}

BERGSIDE = {
    "id": "bergside",
    "repo": "bergside/awesome-design-skills",
    "sha": "f631a09b4fcc0166f2e2c1a8c81906ef680c57e8",
    "licence": "MIT",
}
TWEAKCN = {
    "id": "tweakcn",
    "repo": "jnsahaj/tweakcn",
    "sha": "a3b47b37cba97dd637de517aab52c45ec0f83456",
    "licence": "Apache-2.0",
    "path": "utils/theme-presets.ts",
}

#: Styles left out because they recreate a real brand's or product's look (trade dress).
EXCLUDED = {
    "bergside/claude": "recreates a real product's look (Anthropic Claude)",
    "bergside/codex": "recreates a real product's look (OpenAI Codex)",
    "bergside/roku": "named after and styled on a real brand (Roku)",
    "bergside/sega": "named after a real brand (Sega)",
    "bergside/pacman": "named after a trademarked game (Pac-Man)",
    "bergside/tetris": "named after a trademarked game (Tetris)",
    "bergside/material": "recreates Google's Material Design",
    "bergside/ant": "recreates a company's design system (Ant Design)",
    "bergside/stitch": "named after a real product (Google Stitch)",
    "bergside/shadcn": "recreates a named product's look (shadcn/ui)",
    "bergside/impeccable": "named after a real product (Impeccable)",
    "bergside/lingo": "styled on a real product (Duolingo's look)",
    "tweakcn/t3-chat": "recreates a real product's look (T3 Chat)",
    "tweakcn/twitter": "recreates a real brand's look (Twitter)",
    "tweakcn/supabase": "recreates a real brand's look (Supabase)",
    "tweakcn/claude": "recreates a real product's look (Anthropic Claude)",
    "tweakcn/vercel": "recreates a real brand's look (Vercel)",
    "tweakcn/doom-64": "named after a trademarked game (Doom 64)",
    "tweakcn/catppuccin": "recreates a named third-party theme (Catppuccin)",
}

_SERIF = re.compile(
    r"serif|slab|garamond|baskerville|georgia|times|lora|merriweather|playfair", re.I
)


# ── Fetching (pinned, read as text) ──────────────────────


CACHE = Path.home() / ".cache" / "lg-design-gallery"


def fetch(repo: str, sha: str, path: str) -> str:
    """A file's text at *sha*: raw.githubusercontent.com, then ``gh api`` as a fallback.

    Pinned shas never change, so each file is cached on disk (~/.cache/lg-design-gallery)."""
    cached = CACHE / repo / sha / path
    if cached.is_file():
        return cached.read_text(encoding="utf-8")
    text = _fetch(repo, sha, path)
    cached.parent.mkdir(parents=True, exist_ok=True)
    cached.write_text(text, encoding="utf-8")
    return text


def _fetch(repo: str, sha: str, path: str) -> str:
    url = f"https://raw.githubusercontent.com/{repo}/{sha}/{path}"
    last: Exception | None = None
    for attempt in range(6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "design-gallery-import"})
            with urllib.request.urlopen(req, timeout=15) as resp:  # noqa: S310 -- fixed https host
                return resp.read().decode("utf-8")
        except Exception as exc:  # noqa: BLE001
            last = exc
        try:
            proc = subprocess.run(
                ["gh", "api", f"repos/{repo}/contents/{path}?ref={sha}",
                 "-H", "Accept: application/vnd.github.raw"],
                capture_output=True, text=True, timeout=60, check=False,
            )  # fmt: skip
            if proc.returncode == 0:
                return proc.stdout
            last = RuntimeError(proc.stderr.strip())
        except (OSError, subprocess.SubprocessError) as exc:
            last = exc
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"could not fetch {repo}@{sha[:10]}:{path}: {last}")


def list_dir(repo: str, sha: str, path: str) -> list[str]:
    cached = CACHE / repo / sha / (path + ".listing")
    if cached.is_file():
        return cached.read_text(encoding="utf-8").split()
    for attempt in range(6):
        proc = subprocess.run(
            ["gh", "api", f"repos/{repo}/contents/{path}?ref={sha}", "-q", ".[].name"],
            capture_output=True, text=True, timeout=60, check=False,
        )  # fmt: skip
        if proc.returncode == 0:
            names = [n for n in proc.stdout.split() if n]
            cached.parent.mkdir(parents=True, exist_ok=True)
            cached.write_text("\n".join(names), encoding="utf-8")
            return names
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"could not list {repo}@{sha[:10]}:{path}: {proc.stderr.strip()}")


# ── Colour parsing ───────────────────────────────────────


def _hex(rgb: tuple[float, float, float]) -> str:
    return "#" + "".join(f"{max(0, min(255, round(c * 255))):02x}" for c in rgb)


def _gamma(x: float) -> float:
    return 12.92 * x if x <= 0.0031308 else 1.055 * (max(x, 0) ** (1 / 2.4)) - 0.055


def oklch_hex(lightness: float, chroma: float, hue: float) -> str:
    """OKLCH -> sRGB hex (Björn Ottosson's published OKLab matrices), clamped to gamut."""
    a, b = chroma * math.cos(math.radians(hue)), chroma * math.sin(math.radians(hue))
    l_ = lightness + 0.3963377774 * a + 0.2158037573 * b
    m_ = lightness - 0.1055613458 * a - 0.0638541728 * b
    s_ = lightness - 0.0894841775 * a - 1.2914855480 * b
    lc, mc, sc = l_**3, m_**3, s_**3
    r = 4.0767416621 * lc - 3.3077115913 * mc + 0.2309699292 * sc
    g = -1.2684380046 * lc + 2.6097574011 * mc - 0.3413193965 * sc
    bl = -0.0041960863 * lc - 0.7034186147 * mc + 1.7076147010 * sc
    return _hex((_gamma(r), _gamma(g), _gamma(bl)))


def _num(text: str, scale: float = 1.0) -> float:
    text = text.strip()
    if text.endswith("%"):
        return float(text[:-1]) / 100 * scale
    if text.endswith("deg"):
        return float(text[:-3])
    return float(text)


def to_hex(value: Any) -> str | None:
    """A CSS colour (hex, oklch(), hsl(), rgb()) as #rrggbb, or None (alpha is ignored)."""
    if not isinstance(value, str):
        return None
    v = value.strip().lower()
    if re.fullmatch(r"#[0-9a-f]{6}", v):
        return v
    if re.fullmatch(r"#[0-9a-f]{3}", v):
        return "#" + "".join(c * 2 for c in v[1:])
    m = re.fullmatch(r"(oklch|hsla?|rgba?)\(([^)]*)\)", v)
    if not m:
        return None
    parts = [p for p in re.split(r"[\s,/]+", m.group(2).strip()) if p]
    try:
        if m.group(1) == "oklch":
            return oklch_hex(_num(parts[0]), _num(parts[1], 0.4), _num(parts[2]))
        if m.group(1).startswith("hsl"):
            h, s, li = _num(parts[0]), _num(parts[1]), _num(parts[2])
            return _hex(colorsys.hls_to_rgb(h / 360, li, s))
        r, g, b = (_num(p, 255) / 255 for p in parts[:3])
        return _hex((r, g, b))
    except (IndexError, ValueError):
        return None


def lightness(hex_: str) -> float:
    r, g, b = (int(hex_[i : i + 2], 16) / 255 for i in (1, 3, 5))
    return colorsys.rgb_to_hls(r, g, b)[1]


def saturation(hex_: str) -> float:
    r, g, b = (int(hex_[i : i + 2], 16) / 255 for i in (1, 3, 5))
    return colorsys.rgb_to_hls(r, g, b)[2]


# ── Seed extraction ──────────────────────────────────────


def font_check(name: str | None, role: str) -> tuple[str, dict | None]:
    """(allowed family, a note when it was replaced)."""
    family = (name or "").split(",")[0].strip().strip("'\"")
    slug = re.sub(r"[^a-z0-9]", "", family.lower())
    if family and slug in FONT_LICENCE:
        return family, None
    if role == "mono" or re.search(r"mono|code|courier|consol", family, re.I):
        cat = "mono"
    elif _SERIF.search(family) and not re.search(r"sans", family, re.I):
        cat = "serif"
    else:
        cat = "sans"
    fallback = DEFAULT_FONT[cat]
    if not family:
        return fallback, None
    return fallback, {"role": role, "from": family, "to": fallback,
                      "why": "not a Google Fonts (OFL / Apache / UFL) family"}  # fmt: skip


_PLAYFUL = re.compile(r"playful|fun|cartoon|doodle|fiction|candy|fantasy|bubble|pop|kid|toy", re.I)
_VIVID = re.compile(
    r"neon|vibrant|vivid|bold|colou?rful|cosmic|gradient|cyber|electric|dramatic", re.I
)
_CALM = re.compile(
    r"calm|soft|paper|vintage|cafe|riso|sketch|terracotta|pastel|sage|gentle|warm", re.I
)


def feel_of(primary: str, words: str) -> str:
    if saturation(primary) < 0.12:
        return "mono"
    for feel, pat in (("playful", _PLAYFUL), ("vivid", _VIVID), ("calm", _CALM)):
        if pat.search(words):
            return feel
    return "balanced"


def radius_of(px: float | None) -> str:
    if px is None:
        return "md"
    if px <= 0:
        return "none"
    if px <= 3:
        return "sm"
    if px <= 8:
        return "md"
    if px <= 20:
        return "lg"
    return "full"


def px_of(value: Any) -> float | None:
    m = re.fullmatch(r"\s*(-?[\d.]+)\s*(px|rem|em)?\s*", str(value or ""))
    if not m:
        return None
    n = float(m.group(1))
    return n * 16 if m.group(2) in ("rem", "em") else n


def density_of(spacing_px: float | None, words: str) -> str:
    if re.search(r"spacious|airy|generous", words, re.I):
        return "spacious"
    if re.search(r"compact|dense|data", words, re.I):
        return "compact"
    if spacing_px is None:
        return "comfortable"
    return "compact" if spacing_px < 12 else "spacious" if spacing_px > 20 else "comfortable"


def on_colour(bg: str) -> str:
    """The better of white and black text on *bg*."""
    return max(("#ffffff", "#000000"), key=lambda fg: contrast_ratio(fg, bg))


def failing_pairs(mode: str, colours: dict[str, str], pairs: list[tuple[str, str, float]]) -> list:
    out = []
    for fg, bg, minimum in pairs:
        a, b = colours.get(fg), colours.get(bg)
        if not a or not b:
            continue
        ratio = contrast_ratio(a, b)
        if ratio < minimum:
            out.append({"mode": mode, "fg": fg, "bg": bg, "ratio": ratio, "min": minimum})
    return out


# ── bergside ─────────────────────────────────────────────


def front_matter(text: str) -> tuple[dict, str]:
    m = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, text
    return yaml.safe_load(m.group(1)) or {}, text[m.end() :]


def bergside_styles() -> tuple[list[dict], list[dict]]:
    repo, sha = BERGSIDE["repo"], BERGSIDE["sha"]
    index = json.loads(fetch(repo, sha, "skills/index.json"))
    previews = set(list_dir(repo, sha, "registry-examples"))
    styles, excluded = [], []
    names = sorted(
        n for n in list_dir(repo, sha, "skills") if not n.startswith(".") and "." not in n
    )
    for slug in names:
        sid = f"bergside/{slug}"
        if sid in EXCLUDED:
            excluded.append({"id": sid, "reason": EXCLUDED[sid]})
            continue
        path = f"skills/{slug}/DESIGN.md"
        meta, body = front_matter(fetch(repo, sha, path))  # a failed fetch stops the import
        colours = {k: to_hex(v) for k, v in (meta.get("colors") or {}).items()}
        colours = {k: v for k, v in colours.items() if v}
        primary = colours.get("primary")
        if not primary:
            excluded.append({"id": sid, "reason": "its DESIGN.md has no primary colour"})
            continue
        overview = ""
        m = re.search(r"## Overview\s*\n\s*\n(.+)", body)
        if m:
            overview = m.group(1).strip()
        vs = re.search(r"\*\*Visual style:\*\*\s*(.+)", body)
        tags = [t.strip() for t in vs.group(1).split(",")] if vs else []
        typo = meta.get("typography") or {}
        heading = (typo.get("h1") or typo.get("headline-lg") or {}).get("fontFamily")
        body_font = (typo.get("body-md") or typo.get("body") or {}).get("fontFamily")
        mono = next(
            (v.get("fontFamily") for v in typo.values()
             if isinstance(v, dict) and re.search(r"mono|code|consol", str(v.get("fontFamily")), re.I)),
            None,
        )  # fmt: skip
        notes, fonts = [], {}
        for role, name in (("heading", heading or body_font), ("body", body_font), ("mono", mono)):
            fonts[role], note = font_check(name, role)
            if note:
                notes.append(note)
        words = " ".join([slug, overview, *tags])
        brand = [primary]
        second = colours.get("secondary")
        if (
            second
            and second != primary
            and saturation(second) >= 0.25
            and 0.15 <= lightness(second) <= 0.85
        ):
            brand.append(
                second
            )  # a near-white or grey "secondary" is a surface, not a brand colour
        surface = colours.get("surface") or colours.get("neutral") or "#ffffff"
        text = colours.get("text") or on_colour(surface)
        source = {
            "surface": surface,
            "text": text,
            "primary": primary,
            "on-primary": on_colour(primary),
        }
        failing = failing_pairs(
            "source", source,
            [("text", "surface", 4.5), ("on-primary", "primary", 4.5), ("primary", "surface", 3.0)],
        )  # fmt: skip
        name = (index.get(slug) or {}).get("name") or meta.get("name") or slug.title()
        styles.append(
            {
                "id": sid,
                "name": str(name),
                "source": "bergside",
                "source_path": path,
                "licence": BERGSIDE["licence"],
                "description": overview,
                "tags": tags,
                "preview": (
                    {
                        "url": f"https://raw.githubusercontent.com/{repo}/{sha}/registry-examples/{slug}-marketing.png",
                        "licence": BERGSIDE["licence"],
                    }
                    if f"{slug}-marketing.png" in previews
                    else None
                ),
                "seed": {
                    "name": str(name),
                    "brand": brand,
                    "feel": feel_of(primary, words),
                    "density": density_of(px_of((meta.get("spacing") or {}).get("md")), words),
                    "radius": radius_of(px_of((meta.get("rounded") or {}).get("md"))),
                    "fonts": fonts,
                },
                "source_palette": {"light": source},
                "status": "adjusted" if failing else "ok",
                "adjusted": failing,
                "font_notes": notes,
            }
        )
    return styles, excluded


# ── tweakcn ──────────────────────────────────────────────


def _requote(src: str) -> str:
    """Single-quoted TS string literals as JSON double-quoted ones (double-quoted ones untouched)."""
    out, i, n = [], 0, len(src)
    while i < n:
        c = src[i]
        if c in "\"'":
            j, buf = i + 1, []
            while j < n and src[j] != c:
                if src[j] == "\\" and j + 1 < n:
                    buf.append(src[j : j + 2])
                    j += 2
                    continue
                buf.append(src[j])
                j += 1
            text = "".join(buf)
            out.append(f'"{text}"' if c == '"' else json.dumps(text.replace("\\'", "'")))
            i = j + 1
        else:
            out.append(c)
            i += 1
    return "".join(out)


def parse_presets(ts: str) -> dict[str, Any]:
    """The ``defaultPresets`` object literal as data (keys quoted, trailing commas dropped)."""
    start = ts.index("defaultPresets")
    body = ts[ts.index("{", ts.index("=", start)) :]
    body = body[: body.rindex("}") + 1]
    body = re.sub(r"//[^\n]*", "", body)
    body = re.sub(r"(?m)^(\s*)([A-Za-z_][\w]*)\s*:", r'\1"\2":', body)
    body = re.sub(r",(\s*[}\]])", r"\1", body)
    return json.loads(_requote(body))


_TEXT_PAIRS = [
    ("foreground", "background", 4.5), ("card-foreground", "card", 4.5),
    ("popover-foreground", "popover", 4.5), ("primary-foreground", "primary", 4.5),
    ("secondary-foreground", "secondary", 4.5), ("muted-foreground", "muted", 4.5),
    ("muted-foreground", "background", 4.5), ("accent-foreground", "accent", 4.5),
    ("destructive-foreground", "destructive", 4.5), ("ring", "background", 3.0),
]  # fmt: skip


def tweakcn_styles() -> tuple[list[dict], list[dict]]:
    presets = parse_presets(fetch(TWEAKCN["repo"], TWEAKCN["sha"], TWEAKCN["path"]))
    styles, excluded = [], []
    for key in sorted(presets):
        sid = f"tweakcn/{key}"
        if sid in EXCLUDED:
            excluded.append({"id": sid, "reason": EXCLUDED[sid]})
            continue
        preset = presets[key]
        modes = preset.get("styles") or {}
        palettes: dict[str, dict[str, str]] = {}
        for mode in ("light", "dark"):
            raw = modes.get(mode) or {}
            palettes[mode] = {
                k: h for k, h in ((k, to_hex(v)) for k, v in raw.items() if not k.startswith(("font-", "shadow", "radius", "spacing", "letter"))) if h
            }  # fmt: skip
        light = {**(modes.get("dark") or {}), **(modes.get("light") or {})}
        primary = palettes["light"].get("primary") or palettes["dark"].get("primary")
        if not primary:
            excluded.append({"id": sid, "reason": "the preset has no primary colour"})
            continue
        notes, fonts = [], {}
        sans = light.get("font-sans")
        for role, name in (("heading", sans), ("body", sans), ("mono", light.get("font-mono"))):
            fonts[role], note = font_check(name, role)
            if note and not any(n["from"] == note["from"] and n["role"] != role for n in notes):
                notes.append(note)
        failing = []
        for mode in ("light", "dark"):
            failing += failing_pairs(mode, palettes[mode], _TEXT_PAIRS)
        name = str(preset.get("label") or key)
        styles.append(
            {
                "id": sid,
                "name": name,
                "source": "tweakcn",
                "source_path": f"{TWEAKCN['path']}#{key}",
                "licence": TWEAKCN["licence"],
                "description": "",
                "tags": [],
                "preview": None,
                "seed": {
                    "name": name,
                    "brand": [primary],
                    "feel": feel_of(primary, f"{key} {name}"),
                    "density": "comfortable",
                    "radius": radius_of(px_of(light.get("radius"))),
                    "fonts": fonts,
                },
                "source_palette": palettes,
                "status": "adjusted" if failing else "ok",
                "adjusted": failing,
                "font_notes": notes,
            }
        )
    return styles, excluded


def build() -> dict[str, Any]:
    b_styles, b_excluded = bergside_styles()
    t_styles, t_excluded = tweakcn_styles()
    styles = b_styles + t_styles
    excluded = b_excluded + t_excluded
    return {
        "$comment": "Generated by scripts/import_design_gallery.py from the pinned sources; do not edit by hand.",
        "version": 1,
        "sources": [BERGSIDE, TWEAKCN],
        "fonts": {"source": FONTS["source"], "sha": FONTS["sha"]},
        "counts": {
            "imported": len(styles),
            "adjusted": sum(s["status"] == "adjusted" for s in styles),
            "excluded": len(excluded),
            "fonts_replaced": sum(bool(s["font_notes"]) for s in styles),
            "with_preview": sum(bool(s["preview"]) for s in styles),
        },
        "styles": styles,
        "excluded": excluded,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true", help="exit 1 if gallery.json would change")
    args = parser.parse_args()
    text = json.dumps(build(), indent=1, ensure_ascii=False) + "\n"
    if args.check:
        same = OUT.is_file() and OUT.read_text(encoding="utf-8") == text
        print("gallery.json is up to date" if same else "gallery.json is stale")
        return 0 if same else 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    data = json.loads(text)
    print(json.dumps(data["counts"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

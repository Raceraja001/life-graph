"""WCAG contrast for design-kit tokens, and the two verifiers that hold a project to its kit.

* ``token_contrast``: every text/background role pair of the project's DTCG token
  file (``design_system.tokens_json``) meets WCAG AA in every mode. The pairs are
  :data:`PAIRS`, fixed here, never read from the worktree (the agent could delete
  them there). This is the per-project contrast-matrix hook of race-app
  docs/research/2026-12-02-ui-capability-r2/04-decision.md (wave 1 item 1).
* ``no_raw_colors``: no colour literal (hex, rgb(), hsl(), oklch(), ...) and no
  Tailwind palette class (``bg-blue-500``, ``text-white``) on an added line of a UI
  file, outside the generated design folder. The starter template carries the same
  rule as ``npm run check`` (design-kit/template/scripts/check-colors.mjs).

Both only read files; nothing in the worktree runs. The formula is WCAG 2.2's
(mirrored in design-kit/src/contrast.mjs; ratios are rounded down, so a fail
never rounds up to a pass).
"""

from __future__ import annotations

import json
import re
from pathlib import Path, PurePosixPath
from typing import Any

TEXT_AA = 4.5
UI_AA = 3.0
THRESHOLDS = {"text": TEXT_AA, "ui": UI_AA}
#: (foreground role, background role, kind) -- design-kit/src/pairs.json (a test keeps them equal).
PAIRS: tuple[tuple[str, str, str], ...] = (
    ("foreground", "background", "text"),
    ("foreground", "card", "text"),
    ("card-foreground", "card", "text"),
    ("popover-foreground", "popover", "text"),
    ("primary-foreground", "primary", "text"),
    ("primary", "background", "text"),
    ("primary", "card", "text"),
    ("secondary-foreground", "secondary", "text"),
    ("muted-foreground", "muted", "text"),
    ("muted-foreground", "background", "text"),
    ("muted-foreground", "card", "text"),
    ("accent-foreground", "accent", "text"),
    ("destructive-foreground", "destructive", "text"),
    ("destructive", "background", "text"),
    ("destructive", "card", "text"),
    ("success-foreground", "success", "text"),
    ("warning-foreground", "warning", "text"),
    ("link", "background", "text"),
    ("link", "card", "text"),
    ("sidebar-foreground", "sidebar", "text"),
    ("sidebar-primary-foreground", "sidebar-primary", "text"),
    ("sidebar-accent-foreground", "sidebar-accent", "text"),
    ("input", "background", "ui"),
    ("ring", "background", "ui"),
    ("ring", "card", "ui"),
)
_HEX = re.compile(r"^#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
_MAX_TOKENS_BYTES = 400_000


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    """``#rgb`` / ``#rrggbb`` -> (r, g, b). Raises ValueError on anything else."""
    m = _HEX.match(str(value).strip())
    if not m:
        raise ValueError(f"not a hex colour: {value!r}")
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _channel(v: int) -> float:
    s = v / 255
    return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4


def luminance(value: str) -> float:
    r, g, b = hex_to_rgb(value)
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)


def contrast_ratio(a: str, b: str) -> float:
    """WCAG contrast ratio of two hex colours (1-21), rounded DOWN to 2 decimals."""
    la, lb = luminance(a), luminance(b)
    ratio = (max(la, lb) + 0.05) / (min(la, lb) + 0.05)
    return int(ratio * 100) / 100


def _value(token: Any) -> str | None:
    if isinstance(token, dict):
        token = token.get("$value", token.get("value"))
    return token if isinstance(token, str) else None


def check_pairs(colours: dict[str, str]) -> list[dict[str, Any]]:
    """Each pair of :data:`PAIRS` over role -> hex: ratio, threshold, pass (missing roles fail)."""
    out = []
    for fg, bg, kind in PAIRS:
        a, b = colours.get(fg), colours.get(bg)
        row: dict[str, Any] = {"fg": fg, "bg": bg, "kind": kind, "min": THRESHOLDS[kind]}
        try:
            ratio = contrast_ratio(a or "", b or "")
        except ValueError:
            row.update(ratio=None, passed=False, problem="missing or not a hex colour")
        else:
            row.update(ratio=ratio, passed=ratio >= THRESHOLDS[kind])
        out.append(row)
    return out


def check_tokens(tokens: Any) -> dict[str, Any]:
    """A DTCG design-kit token file -> ``{"passed", "modes": {mode: [pairs]}, "failing": [...]}``."""
    colour = tokens.get("color") if isinstance(tokens, dict) else None
    if not isinstance(colour, dict) or not colour:
        return {"passed": False, "modes": {}, "failing": [], "problem": "no color group"}
    modes: dict[str, list[dict[str, Any]]] = {}
    failing = []
    for mode, group in sorted(colour.items()):
        if mode.startswith("$") or not isinstance(group, dict):
            continue
        roles = {k: v for k, v in ((k, _value(t)) for k, t in group.items()) if v}
        pairs = check_pairs(roles)
        modes[mode] = pairs
        failing += [{"mode": mode, **p} for p in pairs if not p["passed"]]
    if not modes:
        return {"passed": False, "modes": {}, "failing": [], "problem": "no colour modes"}
    return {"passed": not failing, "modes": modes, "failing": failing}


# ── Raw colour literals ───────────────────────────────────

_PALETTE = (
    "slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|"
    "indigo|violet|purple|fuchsia|pink|rose"
)
_UTIL = (
    "bg|text|border|border-[trblxy]|ring|ring-offset|fill|stroke|from|via|to|outline|decoration|"
    "divide|placeholder|caret|accent|shadow|inset-shadow"
)
#: (name, pattern) -- kept equal to design-kit/template/scripts/check-colors.mjs.
RAW_COLOUR_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("hex", re.compile(r"(?<![&\w])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b")),
    ("colour function", re.compile(r"\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color-mix)\(")),
    (
        "tailwind palette class",
        re.compile(rf"\b(?:{_UTIL})-(?:(?:{_PALETTE})-(?:50|[1-9]00|950)|white|black)\b"),
    ),
)
UI_SUFFIXES = (".tsx", ".jsx", ".ts", ".js", ".css", ".scss", ".html", ".vue", ".svelte", ".astro")
_COMMENT = re.compile(r"^\s*(//|/\*|\*|<!--)")


def raw_colours(line: str) -> list[str]:
    """Names of the raw-colour patterns *line* matches ([] for a comment line)."""
    if _COMMENT.match(line):
        return []
    return [name for name, pattern in RAW_COLOUR_PATTERNS if pattern.search(line)]


def exempt_dir(design_system: dict[str, str] | None) -> str | None:
    """The generated design folder (the tokens file's folder), exempt from the rule."""
    path = (design_system or {}).get("tokens_json")
    if not path:
        return None
    parent = PurePosixPath(path).parent.as_posix()
    return None if parent in ("", ".") else parent.strip("/")


def raw_colour_findings(
    added: dict[str, list[tuple[int, str]]], exempt: str | None
) -> list[dict[str, Any]]:
    """``{file, line, kind}`` for each added UI line holding a colour literal."""
    findings: list[dict[str, Any]] = []
    for rel, lines in sorted(added.items()):
        if not rel.endswith(UI_SUFFIXES) or ".test." in rel or ".spec." in rel:
            continue
        if exempt and (rel == exempt or rel.startswith(exempt + "/")):
            continue
        for lineno, text in lines:
            findings += [{"file": rel, "line": lineno, "kind": k} for k in raw_colours(text)]
    return findings


# ── Verifiers (registered in services/dev/verifiers.py) ───


def _design_system(ctx: dict) -> dict[str, str] | None:
    from life_graph.services.dev.ui_target import clean_design_system

    try:
        return clean_design_system(ctx.get("design_system"))
    except ValueError:
        return None


def read_tokens(root: Path, rel: str) -> tuple[Any, str]:
    """``(parsed tokens, "")`` or ``(None, why)``; the file must sit inside *root*."""
    path = root / rel
    try:
        resolved = path.resolve()
        resolved.relative_to(root.resolve())
    except (OSError, ValueError):
        return None, f"{rel} is outside the project"
    try:
        if not resolved.is_file():
            return None, f"{rel} does not exist"
        if resolved.stat().st_size > _MAX_TOKENS_BYTES:
            return None, f"{rel} is larger than {_MAX_TOKENS_BYTES} bytes"
        return json.loads(resolved.read_text(encoding="utf-8")), ""
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return None, f"{rel} could not be read as JSON: {exc}"


async def verify_token_contrast(workdir: Path, ctx: dict) -> tuple[bool | None, dict]:
    """Every role pair of the project's token file meets AA; inconclusive without one."""
    ds = _design_system(ctx)
    rel = (ds or {}).get("tokens_json")
    if not rel:
        return None, {"error": "the project's design_system names no tokens_json"}
    tokens, why = read_tokens(Path(workdir), rel)
    if tokens is None:
        return False, {"error": why, "file": rel}
    result = check_tokens(tokens)
    evidence: dict[str, Any] = {
        "file": rel,
        "modes": sorted(result["modes"]),
        "pairs_checked": sum(len(p) for p in result["modes"].values()),
        "failing": result["failing"][:20],
    }
    if result.get("problem"):
        evidence["error"] = result["problem"]
    if result["modes"]:
        evidence["lowest"] = min(
            (p["ratio"] for ps in result["modes"].values() for p in ps if p["ratio"] is not None),
            default=None,
        )
    if result["failing"]:
        evidence["hint"] = (
            "A text/background pair is below WCAG AA. Do not edit the generated tokens by hand: "
            "change the seed and regenerate the kit, or use the role's own -foreground colour."
        )
    return result["passed"], evidence


async def verify_no_raw_colors(workdir: Path, ctx: dict) -> tuple[bool, dict]:
    """No colour literal or Tailwind palette class on an added UI line."""
    from life_graph.services.dev import risk_report
    from life_graph.services.dev.verifiers import diff_base, git_diff_query, in_git_worktree

    if not in_git_worktree(workdir):
        return True, {"note": "not a git worktree: nothing to scan"}
    base = diff_base(workdir)
    diff = git_diff_query(workdir, "diff", "--no-color", "--no-ext-diff", "--no-textconv", base)
    added = {path: info["added"] for path, info in risk_report.parse_unified_diff(diff).items()}
    for rel in git_diff_query(workdir, "ls-files", "--others", "--exclude-standard").splitlines():
        rel = rel.strip()
        path = Path(workdir) / rel
        try:
            if not rel or not path.is_file() or path.stat().st_size > _MAX_TOKENS_BYTES:
                continue
            added[rel] = list(enumerate(path.read_text(encoding="utf-8").splitlines(), start=1))
        except (UnicodeDecodeError, OSError):
            continue
    findings = raw_colour_findings(added, exempt_dir(_design_system(ctx)))
    evidence: dict[str, Any] = {"findings": findings[:30], "checked": len(added)}
    if findings:
        evidence["hint"] = (
            "Use the design kit's tokens (Tailwind classes such as bg-primary, text-muted-foreground, "
            "or var(--role) in CSS), never a colour literal or a Tailwind palette class."
        )
    return not findings, evidence

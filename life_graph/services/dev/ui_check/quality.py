"""Design-quality rules for ``ui_geometry`` and ``ui-check``: which run, and which fail.

race-app docs/research/2026-12-03-new-app-design-decision.md, wave 2 item 1. The
rules are measured on the rendered page by ``quality.cjs`` (ported from
pbakaus/impeccable@33b3a1724d, Apache-2.0; see that file's header and
``IMPECCABLE-NOTICE.md``); this module decides, per project, what each one does:

* ``enforce`` -- a finding the change introduced fails ui_geometry (and ui-check
  lists it under "fix these");
* ``report``  -- measured and shown, never fails;
* ``off``     -- not measured.

Defaults: a new app from the design kit (its registry entry names ``house_rules``
or a ``design_system.tokens_json``) enforces every rule except the advisory and
the noisy ones (:data:`RULES`); every other project reports only. A project's
``ui_recipe.quality`` overrides that (``{"default": mode, "rules": {id: mode}}``).
The token rules (spacing, radius, type ramp, fonts) need the kit's
``tokens.json`` and are off without one.

Standard library only: the task runtime mounts a copy next to ``cli.py``.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pathlib import Path

MODES = ("enforce", "report", "off")
PREFIX = "design:"
MAX_TOKENS_BYTES = 1_000_000

#: id -> (label, origin, flags). Flags: "tokens" needs the kit's scale; "advisory"
#: is a review prompt (Impeccable's own severity), report-only by default; "noisy"
#: fired on good UI in the race-app main measurement (2026-12-03), report-only by
#: default -- the reason is in NOISY.
RULES: dict[str, tuple[str, str, frozenset[str]]] = {
    # type
    "flat-type-hierarchy": ("flat type scale", "impeccable", frozenset()),
    "line-length": ("lines too long", "impeccable", frozenset()),
    "tight-leading": ("line height too tight", "impeccable", frozenset()),
    "tiny-text": ("body text under 12px", "impeccable", frozenset()),
    "undersized-ui-text": ("UI text under 11px", "impeccable", frozenset()),
    "all-caps-body": ("all-caps body text", "impeccable", frozenset()),
    "wide-tracking": ("wide letter spacing", "impeccable", frozenset()),
    "extreme-negative-tracking": ("crushed letter spacing", "impeccable", frozenset()),
    "justified-text": ("justified narrow text", "impeccable", frozenset()),
    "skipped-heading": ("skipped heading level", "impeccable", frozenset()),
    # layout and spacing
    "cramped-padding": ("cramped padding", "impeccable", frozenset()),
    "body-text-viewport-edge": ("text at the window edge", "impeccable", frozenset()),
    "heading-rhythm": ("heading spacing rhythm", "impeccable", frozenset()),
    "monotonous-spacing": ("monotonous spacing", "impeccable", frozenset()),
    "nested-cards": ("card inside a card", "impeccable", frozenset()),
    # decoration
    "side-tab": ("side accent bar", "impeccable", frozenset()),
    "border-accent-on-rounded": ("accent border on a rounded box", "impeccable", frozenset()),
    "gradient-text": ("gradient text", "impeccable", frozenset()),
    "dark-glow": ("glow shadow", "impeccable", frozenset()),
    "hard-offset-shadow": ("hard offset shadow", "impeccable", frozenset({"advisory"})),
    "repeating-stripes-gradient": ("stripe gradient", "impeccable", frozenset({"advisory"})),
    "gray-on-color": ("grey text on colour", "impeccable", frozenset()),
    "broken-image": ("broken image", "impeccable", frozenset()),
    "bounce-easing": ("bounce easing", "impeccable", frozenset({"advisory"})),
    # the kit's tokens
    "design-system-font": ("font outside the kit", "impeccable", frozenset({"tokens"})),
    "design-system-font-size": (
        "font size off the kit's ramp",
        "impeccable",
        frozenset({"tokens", "advisory"}),
    ),
    "design-system-radius": (
        "radius off the kit's scale",
        "impeccable",
        frozenset({"tokens", "advisory"}),
    ),
    "off-scale-spacing": ("spacing off the kit's scale", "life-graph", frozenset({"tokens"})),
    # life-graph's own
    "focus-not-visible": ("keyboard focus not visible", "life-graph", frozenset()),
    "motion-without-reduced-motion": (
        "motion without reduced-motion",
        "life-graph",
        frozenset(),
    ),
}

#: Rules that stay report-only by default everywhere, and why (race-app main,
#: report-only run of 2026-12-03; docs/specs or the PR record the counts).
NOISY: dict[str, str] = {
    "tiny-text": (
        "106 findings (27 elements) on race-app main: dense dashboards set meta and hint "
        "text at 11-11.5px on purpose"
    ),
    "undersized-ui-text": (
        "86 findings (37 elements) on race-app main: 10-10.5px nav labels, filter chips "
        "and badges across every route"
    ),
    "flat-type-hierarchy": (
        "fired on 4 of 5 race-app routes: app screens set small, close headings by design; "
        "the rule targets content pages"
    ),
}


#: Token rules enforced by default only on a kit from this design-kit version up
#: (tokens.json ``$extensions["dev.lifegraph.design-kit"].version``); an older kit
#: reports them, and why. Projects whose kit predates the fix keep working.
KIT_SINCE: dict[str, tuple[int, str]] = {
    "off-scale-spacing": (
        2,
        "design-kit v1's starter components (design-kit/template, shadcn) used Tailwind's "
        "12px and 10px steps (px-3, gap-x-3, px-2.5), which are not on the kit's Open Props "
        "spacing scale; v2's components use only scale steps",
    ),
}
KIT_EXTENSION = "dev.lifegraph.design-kit"


def label(check: str) -> str | None:
    """The human label of a ``design:<rule>`` check, else None."""
    if not check.startswith(PREFIX):
        return None
    rule = check[len(PREFIX) :]
    entry = RULES.get(rule)
    return f"design: {entry[0]}" if entry else f"design: {rule}"


def rule_of(check: str) -> str | None:
    return check[len(PREFIX) :] if check.startswith(PREFIX) else None


def is_kit_project(design_system: Any, house_rules: Any) -> bool:
    """A new app from the design kit: it follows house rules or has a tokens file."""
    if house_rules:
        return True
    return isinstance(design_system, dict) and bool(design_system.get("tokens_json"))


def default_mode(rule: str, *, kit: bool, scale: dict[str, Any] | None = None) -> str:
    """A rule's mode when the project sets none. A :data:`KIT_SINCE` rule needs
    *scale* (the kit's, with its ``kit_version``) to be enforced."""
    flags = RULES[rule][2]
    if not kit or "advisory" in flags or rule in NOISY:
        return "report"
    if rule in KIT_SINCE and kit_version(scale) < KIT_SINCE[rule][0]:
        return "report"
    return "enforce"


def kit_version(scale: dict[str, Any] | None) -> int:
    """The design-kit version a scale was read from (0 when unknown)."""
    v = (scale or {}).get("kit_version")
    return v if isinstance(v, int) and not isinstance(v, bool) else 0


def resolve(
    cfg: Any, *, kit: bool, scale: dict[str, Any] | None = None, need_scale: bool = True
) -> dict[str, str]:
    """Every rule's mode for a project: the defaults, then ``cfg`` (a recipe's
    ``quality``: ``default`` for all, ``rules`` per id). A token rule is ``off``
    when there is no scale to hold it to (unless *need_scale* is False: the
    in-run stage, which reads the scale later from the worktree). ``cfg["kit"]``
    (set by :func:`staged`) stands in for *kit* when it is a bool."""
    cfg = cfg if isinstance(cfg, dict) else {}
    base = cfg.get("default") if cfg.get("default") in MODES else None
    per = cfg.get("rules") if isinstance(cfg.get("rules"), dict) else {}
    if isinstance(cfg.get("kit"), bool):
        kit = cfg["kit"]
    modes: dict[str, str] = {}
    for rule, (_, _, flags) in RULES.items():
        mode = base or default_mode(rule, kit=kit, scale=scale)
        if per.get(rule) in MODES:
            mode = per[rule]
        if need_scale and "tokens" in flags and not _has_scale(rule, scale):
            mode = "off"
        modes[rule] = mode
    return modes


def _has_scale(rule: str, scale: dict[str, Any] | None) -> bool:
    need = {
        "off-scale-spacing": "space",
        "design-system-radius": "radius",
        "design-system-font-size": "font_size",
        "design-system-font": "font_family",
    }.get(rule)
    return bool(scale and need and scale.get(need))


def plan_part(modes: dict[str, str], scale: dict[str, Any] | None) -> dict[str, Any]:
    """What check.cjs needs: the rules to measure and the kit's scale."""
    return {"rules": sorted(r for r, m in modes.items() if m != "off"), "scale": scale or {}}


def staged(cfg: Any, *, design_system: Any, house_rules: Any) -> dict[str, Any]:
    """The recipe's ``quality`` for the in-run ui-check: every rule's mode resolved
    here (where the registry's project fields are known) and the tokens path, so
    the CLI needs nothing but the staged recipe and the worktree. A :data:`KIT_SINCE`
    rule the project did not set is left to the CLI, which knows the kit's version
    once it reads the tokens (``kit`` carries the project's kind there)."""
    cfg = cfg if isinstance(cfg, dict) else {}
    ds = design_system if isinstance(design_system, dict) else {}
    kit = is_kit_project(ds, house_rules)
    per = cfg.get("rules") if isinstance(cfg.get("rules"), dict) else {}
    pinned = cfg.get("default") in MODES
    rules = {
        rule: mode
        for rule, mode in resolve(cfg, kit=kit, need_scale=False).items()
        if rule not in KIT_SINCE or pinned or per.get(rule) in MODES
    }
    return {
        "default": None,
        "kit": kit,
        "rules": rules,
        "tokens_json": cfg.get("tokens_json") or ds.get("tokens_json") or None,
    }


# ── the design kit's tokens.json (DTCG) ───────────────────


def _px(value: Any) -> float | None:
    """A DTCG dimension (``{"value": 0.25, "unit": "rem"}`` or ``"4px"``) in px."""
    if isinstance(value, dict):
        num, unit = value.get("value"), value.get("unit", "px")
    elif isinstance(value, str):
        text = value.strip()
        unit = "rem" if text.endswith("rem") else "px" if text.endswith("px") else ""
        try:
            num = float(text[: -len(unit)] if unit else text)
        except ValueError:
            return None
    elif isinstance(value, (int, float)):
        num, unit = value, "px"
    else:
        return None
    if not isinstance(num, (int, float)) or isinstance(num, bool):
        return None
    factor = {"px": 1.0, "rem": 16.0, "em": 16.0}.get(str(unit))
    return round(float(num) * factor, 2) if factor else None


def _dims(group: Any) -> list[float]:
    out: set[float] = set()
    if isinstance(group, dict):
        for tok in group.values():
            if isinstance(tok, dict) and "$value" in tok:
                v = _px(tok["$value"])
                if v is not None and 0 <= v < 2000:
                    out.add(v)
    return sorted(out)


def scale_from_tokens(tokens: Any) -> dict[str, Any] | None:
    """The kit's scales in px (space, radius, font_size), its font family names and
    the design-kit version that generated it (``kit_version``, 0 when unknown)."""
    if not isinstance(tokens, dict):
        return None
    font = tokens.get("font") if isinstance(tokens.get("font"), dict) else {}
    families: list[str] = []
    for tok in (font.get("family") or {}).values() if isinstance(font.get("family"), dict) else []:
        value = tok.get("$value") if isinstance(tok, dict) else None
        names = value if isinstance(value, list) else str(value or "").split(",")
        for name in names[:1]:
            clean = str(name).strip().strip("'\"")
            if clean and clean not in families:
                families.append(clean[:60])
    scale = {
        "space": _dims(tokens.get("space")),
        "radius": _dims(tokens.get("radius")),
        "font_size": _dims(font.get("size")),
        "font_family": families,
    }
    if not any(scale.values()):
        return None
    ext = tokens.get("$extensions") if isinstance(tokens.get("$extensions"), dict) else {}
    meta = ext.get(KIT_EXTENSION) if isinstance(ext.get(KIT_EXTENSION), dict) else {}
    version = str(meta.get("version") or "")
    scale["kit_version"] = int(version) if version.isdigit() and len(version) < 6 else 0
    return scale


def read_scale(root: Path, rel: Any) -> dict[str, Any] | None:
    """The scale of ``root/rel`` when it is a readable tokens file inside *root*."""
    if not isinstance(rel, str) or not rel:
        return None
    try:
        path = (root / rel).resolve()
        path.relative_to(root.resolve())
        if not path.is_file() or path.stat().st_size > MAX_TOKENS_BYTES:
            return None
        return scale_from_tokens(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return None


# ── judging ───────────────────────────────────────────────


def split(
    introduced: list[dict[str, Any]], modes: dict[str, str], *, downgraded: set[str] | None = None
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """``(failing, report_only)``: geometry findings and enforced design rules fail;
    design rules in ``report`` (or *downgraded* for this run) only report."""
    failing: list[dict[str, Any]] = []
    report: list[dict[str, Any]] = []
    for f in introduced:
        rule = rule_of(str(f.get("check")))
        enforced = modes.get(str(rule)) == "enforce" and rule not in (downgraded or set())
        if rule is None or enforced:
            failing.append(f)
        else:
            report.append(f)
    return failing, report


def design_dropped(result: dict[str, Any] | None) -> set[str]:
    """Rules that hit their per-render cap in *result*: too many to compare by count."""
    out: set[str] = set()
    for r in (result or {}).get("renders") or []:
        for rule, n in (r.get("design_dropped") or {}).items():
            if n:
                out.add(str(rule))
    return out

"""Design-quality rule modes, the kit's token scale and the recipe's ``quality`` key."""

from __future__ import annotations

import json

import pytest

from life_graph.services.dev import ui_inrun, ui_recipe
from life_graph.services.dev.ui_check import findings, quality

RECIPE = {
    "dev_command": "bun run dev",
    "base_url": "http://127.0.0.1:5173",
    "routes": [{"name": "home", "path": "/"}],
}
TOKENS = {
    "space": {
        "1": {"$type": "dimension", "$value": {"value": 0.25, "unit": "rem"}},
        "3": {"$type": "dimension", "$value": {"value": 1, "unit": "rem"}},
        "gap": {"$type": "dimension", "$value": {"value": 0.5, "unit": "rem"}},
    },
    "radius": {"md": {"$value": {"value": 5, "unit": "px"}}, "none": {"$value": "0px"}},
    "font": {
        "family": {"body": {"$value": '"Inter Tight", ui-sans-serif, system-ui'}},
        "size": {"md": {"$value": {"value": 1, "unit": "rem"}}},
    },
}


def test_existing_projects_report_and_kit_apps_enforce():
    existing = quality.resolve(None, kit=False)
    assert set(existing.values()) <= {"report", "off"}
    kit = quality.resolve(None, kit=True, scale=quality.scale_from_tokens(TOKENS))
    assert kit["nested-cards"] == "enforce"
    assert kit["design-system-font"] == "enforce"
    # TOKENS carries no kit version: a v1 kit's components break the spacing scale.
    assert kit["off-scale-spacing"] == "report"  # see quality.KIT_SINCE
    # Impeccable's advisory rules stay report-only even for a kit app.
    assert kit["bounce-easing"] == "report"
    assert kit["design-system-radius"] == "report"
    for rule in quality.NOISY:
        assert kit[rule] == "report"


def test_token_rules_are_off_without_a_scale():
    modes = quality.resolve({"default": "enforce"}, kit=True)
    for rule in ("off-scale-spacing", "design-system-radius", "design-system-font"):
        assert modes[rule] == "off"
    assert (
        quality.plan_part(modes, None)["rules"]
        and "off-scale-spacing" not in (quality.plan_part(modes, None)["rules"])
    )


def _kit_tokens(version: object) -> dict:
    return {**TOKENS, "$extensions": {quality.KIT_EXTENSION: {"version": version}}}


def test_scale_carries_the_kit_version():
    assert quality.scale_from_tokens(_kit_tokens("2"))["kit_version"] == 2  # type: ignore[index]
    for odd in ("x", None, "", "1.5", ["2"], "9999999"):
        assert quality.scale_from_tokens(_kit_tokens(odd))["kit_version"] == 0  # type: ignore[index]
    bad_ext = {**TOKENS, "$extensions": "nope"}
    assert quality.scale_from_tokens(bad_ext)["kit_version"] == 0  # type: ignore[index]


def test_off_scale_spacing_enforced_from_kit_v2_only():
    assert "off-scale-spacing" not in quality.NOISY
    v1 = quality.resolve(None, kit=True, scale=quality.scale_from_tokens(_kit_tokens("1")))
    v2 = quality.resolve(None, kit=True, scale=quality.scale_from_tokens(_kit_tokens("2")))
    v3 = quality.resolve(None, kit=True, scale=quality.scale_from_tokens(_kit_tokens("3")))
    assert v1["off-scale-spacing"] == "report"
    assert v2["off-scale-spacing"] == "enforce"
    assert v3["off-scale-spacing"] == "enforce"
    # The gate touches only the spacing rule.
    assert v1["design-system-font"] == v2["design-system-font"] == "enforce"
    # An existing (non-kit) project with a v2 tokens file still only reports.
    plain = quality.resolve(None, kit=False, scale=quality.scale_from_tokens(_kit_tokens("2")))
    assert plain["off-scale-spacing"] == "report"
    # A project's own setting wins over the gate either way.
    pinned = quality.resolve(
        {"rules": {"off-scale-spacing": "enforce"}},
        kit=True,
        scale=quality.scale_from_tokens(_kit_tokens("1")),
    )
    assert pinned["off-scale-spacing"] == "enforce"
    quiet = quality.resolve(
        {"rules": {"off-scale-spacing": "report"}},
        kit=True,
        scale=quality.scale_from_tokens(_kit_tokens("2")),
    )
    assert quiet["off-scale-spacing"] == "report"


def test_staged_leaves_the_version_gate_to_the_cli():
    ds = {"tokens_json": "src/design/tokens.json"}
    staged = quality.staged(None, design_system=ds, house_rules="1")
    assert staged["kit"] is True
    assert "off-scale-spacing" not in staged["rules"]
    assert staged["rules"]["nested-cards"] == "enforce"
    # What the CLI then resolves (cli.design_modes): the kit's version decides.
    for version, want in (("1", "report"), ("2", "enforce")):
        scale = quality.scale_from_tokens(_kit_tokens(version))
        assert quality.resolve(staged, kit=False, scale=scale)["off-scale-spacing"] == want
    # A project that set the rule keeps its choice through the stage.
    pinned = quality.staged(
        {"rules": {"off-scale-spacing": "report"}}, design_system=ds, house_rules="1"
    )
    assert pinned["rules"]["off-scale-spacing"] == "report"
    scale = quality.scale_from_tokens(_kit_tokens("2"))
    assert quality.resolve(pinned, kit=False, scale=scale)["off-scale-spacing"] == "report"
    # An existing project: kit False, report-only whatever the tokens say.
    plain = quality.staged(None, design_system=None, house_rules=None)
    assert plain["kit"] is False
    assert quality.resolve(plain, kit=True, scale=scale)["off-scale-spacing"] == "report"
    # The staged recipe round-trips through the CLI's validation with its kit flag.
    recipe = ui_recipe.validate({**RECIPE, "quality": staged})
    assert recipe is not None and recipe["quality"]["kit"] is True
    with pytest.raises(ui_recipe.RecipeError):
        ui_recipe.validate({**RECIPE, "quality": {"kit": "yes"}})


def test_recipe_overrides_per_rule():
    modes = quality.resolve(
        {"default": "off", "rules": {"line-length": "enforce", "nonexistent": "enforce"}},
        kit=True,
    )
    assert modes["line-length"] == "enforce"
    assert modes["nested-cards"] == "off"
    assert "nonexistent" not in modes


def test_kit_detection():
    assert quality.is_kit_project({"tokens_json": "src/design/tokens.json"}, None)
    assert quality.is_kit_project(None, "1")
    assert not quality.is_kit_project({"kind": "shadcn"}, None)


def test_scale_from_tokens():
    scale = quality.scale_from_tokens(TOKENS)
    assert scale == {
        "space": [4.0, 8.0, 16.0],
        "radius": [0.0, 5.0],
        "font_size": [16.0],
        "font_family": ["Inter Tight"],
        "kit_version": 0,
    }
    assert quality.scale_from_tokens({"color": {}}) is None
    assert quality.scale_from_tokens("nope") is None


def test_read_scale_stays_inside_the_project(tmp_path):
    (tmp_path / "proj" / "src").mkdir(parents=True)
    (tmp_path / "proj" / "src" / "tokens.json").write_text(json.dumps(TOKENS))
    (tmp_path / "outside.json").write_text(json.dumps(TOKENS))
    assert quality.read_scale(tmp_path / "proj", "src/tokens.json")
    assert quality.read_scale(tmp_path / "proj", "../outside.json") is None
    assert quality.read_scale(tmp_path / "proj", "missing.json") is None
    assert quality.read_scale(tmp_path / "proj", None) is None


def test_split_fails_only_enforced_and_geometry():
    found = [
        {"check": "tap_target"},
        {"check": "design:nested-cards"},
        {"check": "design:line-length"},
        {"check": "design:side-tab"},
    ]
    modes = {"nested-cards": "enforce", "line-length": "report", "side-tab": "enforce"}
    failing, report = quality.split(found, modes, downgraded={"side-tab"})
    assert [f["check"] for f in failing] == ["tap_target", "design:nested-cards"]
    assert [f["check"] for f in report] == ["design:line-length", "design:side-tab"]


def test_design_dropped():
    result = {"renders": [{"design_dropped": {"line-length": 3}}, {"design_dropped": {}}]}
    assert quality.design_dropped(result) == {"line-length"}
    assert quality.design_dropped(None) == set()


def test_labels_in_formatted_findings():
    line = findings.format_findings(
        [
            {
                "check": "design:nested-cards",
                "route": "home",
                "viewport": "390px dark",
                "element": "div.card",
                "size": "300x80px",
                "detail": "a card inside a card",
            }
        ]
    )
    assert line.startswith("- design: card inside a card: div.card (300x80px) on home")
    assert findings.check_label("tap_target") == "tap target too small"


def test_recipe_quality_key():
    recipe = ui_recipe.validate(
        {**RECIPE, "quality": {"default": "report", "rules": {"nested-cards": "enforce"}}}
    )
    assert recipe is not None
    assert recipe["quality"] == {
        "default": "report",
        "rules": {"nested-cards": "enforce"},
        "tokens_json": None,
    }
    assert ui_recipe.validate(RECIPE)["quality"] is None  # type: ignore[index]
    for bad in (
        {"default": "loud"},
        {"rules": {"nested-cards": "yes"}},
        {"rules": []},
        {"tokens_json": "../x.json"},
        {"extra": 1},
        "on",
    ):
        with pytest.raises(ui_recipe.RecipeError):
            ui_recipe.validate({**RECIPE, "quality": bad})


def test_in_run_stage_carries_resolved_modes(monkeypatch):
    from life_graph.config import settings

    monkeypatch.setattr(settings, "driver_ui_check_enabled", True)
    monkeypatch.setattr(settings, "driver_claude_sandbox", "task")
    monkeypatch.setattr(ui_inrun.ui_target, "is_ui_task", lambda _i: True)
    ctx = {
        "ui_recipe": RECIPE,
        "house_rules": "1",
        "design_system": {"tokens_json": "src/design/tokens.json"},
    }
    staged = ui_inrun.recipe_for("claude_code", "fix the card", ctx)
    assert staged is not None
    assert staged["quality"]["tokens_json"] == "src/design/tokens.json"
    # Token rules stay on here; the CLI reads the scale from the worktree.
    assert staged["quality"]["rules"]["design-system-font"] == "enforce"
    assert staged["quality"]["rules"]["nested-cards"] == "enforce"
    # The staged recipe is one the CLI accepts.
    assert ui_recipe.validate(staged) is not None
    # An existing project's staged modes are report-only.
    staged = ui_inrun.recipe_for("claude_code", "fix", {"ui_recipe": RECIPE})
    assert staged is not None
    assert set(staged["quality"]["rules"].values()) <= {"report"}
    # The CLI's helpers are staged with it.
    names = {name for _, name in ui_inrun._FILES}
    assert {"quality.py", "quality.cjs"} <= names


def test_ui_check_report_lists_report_only_design_notes_apart():
    from life_graph.services.dev.ui_check import cli

    note = {
        "route": "inbox",
        "viewport": "1440px dark",
        "check": "design:line-length",
        "element": "p",
        "size": "900x80px",
        "detail": "~120 chars on 3 of 3 lines (aim for under 80)",
    }
    text = cli.report(
        ["inbox"], [], [], compared=True, blocked=[], shots=[], aria=[], seconds=1.0,
        design_report=[note],
    )  # fmt: skip
    assert "No new layout or accessibility problems" in text
    assert "Design-quality notes, report-only" in text and "design: lines too long" in text

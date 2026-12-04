"""Create an app from the starter template + a kit (services/design/new_app.py)."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from life_graph.services.design import contrast, house_rules, kit, new_app

TEMPLATE = new_app.template_dir()


def test_template_source_has_no_colour_literals():
    seen = 0
    for path in (TEMPLATE / "src").rglob("*"):
        if not path.is_file() or "design" in path.relative_to(TEMPLATE).parts:
            continue
        for lineno, line in enumerate(path.read_text().splitlines(), start=1):
            assert contrast.raw_colours(line) == [], f"{path}:{lineno}: {line}"
        seen += 1
    assert seen >= 8


def test_template_buttons_and_inputs_are_tap_sized():
    button = (TEMPLATE / "src/components/ui/button.tsx").read_text()
    assert "h-9" not in button and "size-9" not in button and "h-8" not in button
    assert 'icon: "size-tap"' in button and 'default: "h-control' in button
    assert "h-control" in (TEMPLATE / "src/components/ui/input.tsx").read_text()


def test_registration_is_valid_for_the_registry():
    from life_graph.services.dev import ui_recipe
    from life_graph.services.dev.ui_target import clean_design_system
    from life_graph.services.dev.verifiers import verifier_chain

    reg = new_app.registration("Habit tracker", Path("/x/habit-tracker"), None)
    ui_recipe.validate(reg["ui_recipe"])
    assert clean_design_system(reg["design_system"])["tokens_json"] == "src/design/tokens.json"
    assert set(reg["required_checks"]) <= verifier_chain.names
    assert house_rules.clean(reg["house_rules"]) == house_rules.current().version
    assert reg["mockup_first"] == "auto" and reg["pr_mode"] == "local"  # no repo yet
    assert reg["ui_recipe"]["dev_command"].startswith("VITE_CACHE_DIR=/tmp/")


def test_template_vite_config_writes_nothing_into_node_modules():
    # The UI-check sandbox mounts node_modules read-only: a bundled config (vite.config.ts)
    # writes node_modules/.vite-temp and the dev server never starts.
    assert not (TEMPLATE / "vite.config.ts").exists()
    config = (TEMPLATE / "vite.config.mjs").read_text()
    assert "process.env.VITE_CACHE_DIR" in config
    scripts = json.loads((TEMPLATE / "package.json").read_text())["scripts"]
    assert all("--configLoader native" in scripts[k] for k in ("dev", "build", "preview"))


def test_slugify():
    assert new_app.slugify("Habit Tracker!") == "habit-tracker"
    with pytest.raises(new_app.NewAppError):
        new_app.slugify("!!!")


@pytest.mark.skipif(bool(kit.availability()), reason=kit.availability() or "")
async def test_create_scaffolds_commits_and_skips_registration(tmp_path, monkeypatch):
    async def no_network(dest, packages):
        return "offline in tests"

    monkeypatch.setattr(new_app, "add_fonts", no_network)
    created = await new_app.create(
        "t", "Habit tracker", {"brand": ["#16a34a"], "feel": "calm"},
        path=str(tmp_path / "habit-tracker"), item="habit", register=False, github=False,
    )  # fmt: skip
    app = created.path
    assert created.project is None and "offline in tests" in created.notes[0]
    for rel in ("src/design/theme.css", "src/design/tailwind-theme.css", "src/design/tokens.json",
                "src/design/fonts.css", "DESIGN.md", "AGENTS.md", "GEMINI.md", "CLAUDE.md",
                ".claude/skills/design-kit/SKILL.md", ".claude/skills/house-rules/SKILL.md"):  # fmt: skip
        assert (app / rel).is_file(), rel
    assert json.loads((app / "package.json").read_text())["name"] == "habit-tracker"
    assert "<title>Habit tracker</title>" in (app / "index.html").read_text()
    assert 'item: "habit"' in (app / "src/app.config.ts").read_text()
    assert not list(app.rglob("node_modules"))
    tokens = json.loads((app / "src/design/tokens.json").read_text())
    assert contrast.check_tokens(tokens)["passed"]
    log = subprocess.run(["git", "log", "--oneline"], cwd=app, capture_output=True, text=True)
    assert "Create Habit tracker from the design-kit starter" in log.stdout
    status = subprocess.run(
        ["git", "status", "--porcelain"], cwd=app, capture_output=True, text=True
    )
    assert status.stdout == ""
    with pytest.raises(new_app.NewAppError, match="already exists"):
        await new_app.create(
            "t", "Habit tracker", {"brand": ["#16a34a"]}, path=str(app), register=False
        )


@pytest.mark.skipif(bool(kit.availability()), reason=kit.availability() or "")
async def test_create_with_a_repo_commits_ci_and_registers_pr_mode_github(tmp_path, monkeypatch):
    from life_graph.services.design import new_app_github

    async def no_network(dest, packages):
        return ""

    published = {}

    async def fake_publish(dest, slug, description, run_in, notes):
        published.update(dest=dest, slug=slug)
        return f"https://github.com/octo/{slug}"

    registered = {}

    class Registry:
        async def register(self, tenant_id, data, approved_by=None):
            registered.update(data)
            return data

    monkeypatch.setattr(new_app, "add_fonts", no_network)
    monkeypatch.setattr(new_app_github, "publish", fake_publish)
    monkeypatch.setattr(new_app, "get_project_registry", Registry)
    created = await new_app.create(
        "t", "Habit tracker", {"brand": ["#16a34a"]}, path=str(tmp_path / "ht"), github=True
    )
    tracked = subprocess.run(
        ["git", "ls-files", new_app_github.CI_PATH],
        cwd=created.path,
        capture_output=True,
        text=True,
    )
    assert tracked.stdout.strip() == new_app_github.CI_PATH  # in the first commit
    assert published["slug"] == "habit-tracker"
    assert registered["pr_mode"] == "github"
    assert registered["git_url"] == "https://github.com/octo/habit-tracker"

"""The house rules reach every driver: repo files, the dispatch block, Claude's skill dir."""

from __future__ import annotations

import pytest

from life_graph.services.design import house_rules


def test_current_rules_are_versioned_and_cover_the_owners_rules():
    rules = house_rules.current()
    assert rules.version == "1"
    for phrase in ("390px", "44x44px", "WCAG AA", "Label in name", "empty state", "loading state",
                   "error state", "one tap away", "Plain words", "mockup", "ui-check"):  # fmt: skip
        assert phrase in rules.text, phrase
    assert not rules.text.startswith("---")


@pytest.mark.parametrize(
    ("value", "expected"), [("1", "1"), (True, "1"), ("latest", "1"), ("", None), (None, None)]
)
def test_clean(value, expected):
    assert house_rules.clean(value) == expected


@pytest.mark.parametrize("value", ["0", "2", "v1", "abc"])
def test_clean_refuses_unknown_versions(value):
    with pytest.raises(ValueError):
        house_rules.clean(value)


def test_repo_files_cover_every_driver():
    files = house_rules.repo_files(house_rules.current(), "Habit tracker")
    assert set(files) == {
        "AGENTS.md",
        "GEMINI.md",
        "CLAUDE.md",
        ".claude/skills/house-rules/SKILL.md",
    }
    rules = house_rules.current().text
    assert rules in files["AGENTS.md"] and rules in files["GEMINI.md"]
    assert "@AGENTS.md" in files["CLAUDE.md"]
    skill = files[".claude/skills/house-rules/SKILL.md"]
    assert skill.startswith("---\nname: house-rules\ndescription: ") and rules in skill
    assert files["AGENTS.md"].startswith("# Habit tracker\n")


def test_dispatch_block_only_for_ui_tasks_of_projects_that_follow_the_rules():
    from life_graph.drivers.dispatcher import _house_rules_block

    ui = "Add an empty state to the habit list page"
    block = _house_rules_block({"house_rules": "1"}, ui)
    assert block.startswith("--- HOUSE RULES (v1;") and "44x44px" in block
    assert _house_rules_block({"house_rules": "1"}, "Fix the SQL migration for the API") == ""
    assert _house_rules_block({}, ui) == ""
    assert _house_rules_block(None, ui) == ""


def test_claude_gets_the_house_rules_skill():
    from life_graph.drivers.claude_code import _own_skills

    own = _own_skills({"house_rules": "1"})
    assert list(own) == ["house-rules"]
    assert own["house-rules"]["SKILL.md"] == house_rules.skill_md(house_rules.current())
    assert _own_skills({}) == {}


def test_skill_stage_writes_life_graphs_own_skills(tmp_path, monkeypatch):
    from life_graph.services.dev import sandbox
    from life_graph.services.skills import mount

    monkeypatch.setattr(sandbox, "driver_creds_root", lambda: tmp_path)
    dest = mount.stage([], {"house-rules": {"SKILL.md": "rules", "../escape.md": "no"}})
    try:
        assert dest is not None
        assert (dest / "house-rules" / "SKILL.md").read_text() == "rules"
        assert not (dest / "escape.md").exists() and not (tmp_path / "escape.md").exists()
    finally:
        mount.unstage(dest)
    assert mount.stage([], {}) is None


async def test_a_benchmark_run_never_gets_own_skills(monkeypatch):
    from life_graph.services.skills import mount

    async def choose(session, tenant_id, task_id):
        return [], mount.BASELINE

    class _Session:
        async def __aenter__(self):
            return None

        async def __aexit__(self, *exc):
            return False

    monkeypatch.setattr(mount, "choose", choose)
    monkeypatch.setattr(mount, "async_session", _Session)
    staged = await mount.plan("t", "task", {"house-rules": {"SKILL.md": "rules"}})
    assert staged.path is None and staged.names == [] and staged.arm == mount.BASELINE


def test_project_mockup_flag_off_opts_out_unless_the_task_asks():
    from life_graph.services.dev.ui_mockup import wants_mockup

    instruction = "Redesign the settings page"
    assert wants_mockup({}, instruction, "auto")
    assert wants_mockup({}, instruction, None)
    assert wants_mockup({}, instruction, "off") is None
    assert wants_mockup({"mockup_first": True}, instruction, "off")


def test_registry_keeps_the_new_settings():
    from life_graph.kernel.project_registry import _user_scan_metadata
    from life_graph.services.dev.ui_target import clean_design_system

    meta = _user_scan_metadata({"house_rules": "1", "mockup_first": "auto", "name": "x"})
    assert meta == {"house_rules": "1", "mockup_first": "auto"}
    ds = clean_design_system({"kind": "shadcn", "tokens_json": "src/design/tokens.json"})
    assert ds["tokens_json"] == "src/design/tokens.json"
    with pytest.raises(ValueError):
        clean_design_system({"kind": "shadcn", "tokens_json": "../outside.json"})

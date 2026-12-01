"""UI-target context: design grounding for UI tasks (services/dev/ui_target.py)."""

from __future__ import annotations

import pytest

from life_graph.drivers import dispatcher
from life_graph.services.dev import ui_target

DS = {
    "kind": "astryx",
    "package": "@astryxdesign/core",
    "tokens_path": "web/theme.ts",
    "catalogue_path": "docs/components.md",
    "cli": "bun run astryx",
    "ui_root": "web",
}
CARD = """import { Button } from "@astryxdesign/core/Button";
import { Dialog } from "@astryxdesign/core";
import { TaskRow } from "./TaskRow";
import type { Task } from "../types";

export function InboxCard() { return <Button />; }
"""


@pytest.fixture
def project(tmp_path):
    (tmp_path / "web/inbox").mkdir(parents=True)
    (tmp_path / "docs").mkdir()
    (tmp_path / "web/theme.ts").write_text(
        'tokens: { "--color-text-primary": ["#000", "#fff"], "--color-border": ["#e5e5e5", "#222"],'
        ' "--color-text-primary": ["#000", "#fff"] }\n'
    )
    (tmp_path / "web/inbox/InboxCard.tsx").write_text(CARD)
    (tmp_path / "web/inbox/InboxList.tsx").write_text(
        'import { List } from "@astryxdesign/core";\nexport const InboxList = () => <List />;\n'
    )
    (tmp_path / "web/inbox/InboxCard.test.tsx").write_text("test\n")
    (tmp_path / "docs/components.md").write_text(
        "## Button\nButton: variant primary|secondary, size sm|md\nDialog: open, onClose\n"
    )
    return tmp_path


@pytest.mark.parametrize(
    "text",
    [
        "Make the inbox card's buttons 44px on the phone",
        "Fix web/inbox/InboxCard.tsx overflowing",
        "Dark mode: the settings page has low contrast",
        "Add an empty state to the agents panel",
    ],
)
def test_ui_tasks_are_recognised(text):
    assert ui_target.is_ui_task(text)


@pytest.mark.parametrize(
    "text",
    [
        "Fix the SQL migration for dev_task_artifacts",
        "Add pagination to the memories endpoint",
        "Write unit tests for `classify` in change_policy.py",
        "Speed up the nightly consolidation job",
        "",
    ],
)
def test_other_tasks_are_not(text):
    assert not ui_target.is_ui_task(text)


def test_context_has_tokens_components_and_a_sibling(project):
    text = ui_target.build_context(project, "Make `InboxCard` buttons bigger on the phone", DS)
    assert "Design system: astryx (components from @astryxdesign/core)" in text
    assert "follow the design system" in text
    assert "`bun run astryx component <Name> --dense`" in text
    assert "--color-text-primary, --color-border" in text and "#e5e5e5" not in text
    assert "Target: web/inbox/InboxCard.tsx" in text
    assert "- Button from @astryxdesign/core/Button [design system]" in text
    assert "Button: variant primary|secondary" in text  # catalogue line
    assert "- TaskRow from ./TaskRow\n" in text + "\n" and "Task from" not in text
    assert "Style example (a sibling page, web/inbox/InboxList.tsx)" in text
    assert "InboxCard.test.tsx" not in text


def test_target_by_path_and_budget(project):
    text = ui_target.build_context(project, "Fix web/inbox/InboxCard.tsx layout", DS, budget=900)
    assert "Target: web/inbox/InboxCard.tsx" in text and len(text) <= 900
    assert ui_target.build_context(project, "Fix the card layout", DS, budget=100) == ""


def test_nothing_without_a_design_system_or_for_non_ui_tasks(project):
    assert ui_target.build_context(project, "Make the card bigger", None) == ""
    assert ui_target.build_context(project, "Make the card bigger", {"kind": "none"}) == ""
    assert ui_target.build_context(project, "Fix the SQL migration", DS) == ""


def test_paths_outside_the_project_are_never_read(project, tmp_path_factory):
    outside = tmp_path_factory.mktemp("outside") / "secret.ts"
    outside.write_text('"--leak-token": 1')
    with pytest.raises(ValueError):
        ui_target.clean_design_system({**DS, "tokens_path": "../outside/secret.ts"})
    with pytest.raises(ValueError):
        ui_target.clean_design_system({**DS, "tokens_path": str(outside)})
    with pytest.raises(ValueError):
        ui_target.clean_design_system({"kind": "figma"})
    with pytest.raises(ValueError):
        ui_target.clean_design_system({**DS, "extra": "x"})


async def test_dispatcher_helper_is_gated(project, monkeypatch):
    out = await dispatcher._ui_target_context(project, "Make the card bigger", DS, 6000)
    assert out.startswith("Design system: astryx")
    assert await dispatcher._ui_target_context(project, "Make the card bigger", None, 6000) == ""
    monkeypatch.setattr(dispatcher.settings, "driver_ui_context_enabled", False)
    assert await dispatcher._ui_target_context(project, "Make the card bigger", DS, 6000) == ""

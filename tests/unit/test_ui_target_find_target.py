"""find_target: which UI file a task is about (services/dev/ui_target.py)."""

from __future__ import annotations

import pytest

from life_graph.services.dev.ui_target import find_target


def _touch(root, rel):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("export const X = () => null;\n")


@pytest.fixture
def project(tmp_path):
    _touch(tmp_path, "web/inbox/InboxCard.tsx")
    _touch(tmp_path, "web/inbox/InboxList.tsx")
    return tmp_path


def test_named_path_that_exists_is_returned(project):
    assert find_target(project, "fix web/inbox/InboxCard.tsx overflow") == "web/inbox/InboxCard.tsx"


def test_dot_slash_and_backticks_are_stripped(project):
    assert find_target(project, "fix `./web/inbox/InboxCard.tsx` overflow") == (
        "web/inbox/InboxCard.tsx"
    )


def test_non_component_suffix_is_skipped(project):
    _touch(project, "web/styles.css")
    assert find_target(project, "tweak web/styles.css spacing") is None


def test_bare_filename_resolves_to_single_match_under_ui_root(project):
    assert find_target(project, "fix InboxCard.tsx", ui_root="web") == "web/inbox/InboxCard.tsx"


def test_bare_filename_with_several_matches_is_ambiguous(project):
    _touch(project, "web/other/InboxCard.tsx")
    assert find_target(project, "fix InboxCard.tsx", ui_root="web") is None


def test_ambiguous_path_falls_through_to_later_path(project):
    _touch(project, "web/other/InboxCard.tsx")
    assert (
        find_target(project, "fix InboxCard.tsx and web/inbox/InboxList.tsx", ui_root="web")
        == "web/inbox/InboxList.tsx"
    )


def test_component_name_resolves_to_its_single_file(project):
    assert find_target(project, "make the InboxCard bigger", ui_root="web") == (
        "web/inbox/InboxCard.tsx"
    )


def test_backticked_single_word_component(project):
    _touch(project, "web/Sidebar.tsx")
    assert find_target(project, "restyle `Sidebar` now", ui_root="web") == "web/Sidebar.tsx"


def test_no_path_or_component_returns_none(project):
    assert find_target(project, "make everything faster", ui_root="web") is None


def test_empty_instruction_returns_none(project):
    assert find_target(project, "", ui_root="web") is None


def test_component_with_several_files_is_ambiguous(project):
    _touch(project, "web/other/InboxCard.tsx")
    assert find_target(project, "make the InboxCard bigger", ui_root="web") is None


def test_later_component_used_when_first_is_unknown(project):
    assert find_target(project, "compare GhostWidget with InboxList", ui_root="web") == (
        "web/inbox/InboxList.tsx"
    )


def test_component_beyond_first_five_lines_is_ignored(project):
    text = "\n".join(["intro"] * 5 + ["change the InboxCard"])
    assert find_target(project, text, ui_root="web") is None

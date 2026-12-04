"""sibling_page: the style-example file chosen for a UI target (services/dev/ui_target.py)."""

from __future__ import annotations

from life_graph.services.dev.ui_target import sibling_page

PKG = "@ds/core"


def _write(root, rel, text="export const X = 1;\n"):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def test_no_target_falls_back_to_first_file_under_ui_root(tmp_path):
    _write(tmp_path, "web/b.tsx")
    _write(tmp_path, "web/a.tsx")
    _write(tmp_path, "other/c.tsx")
    assert sibling_page(tmp_path, None, "web", None) == "web/a.tsx"


def test_sibling_in_target_folder_excludes_target_and_is_sorted(tmp_path):
    _write(tmp_path, "web/inbox/Card.tsx")
    _write(tmp_path, "web/inbox/Zed.tsx")
    _write(tmp_path, "web/inbox/Alpha.tsx")
    _write(tmp_path, "web/aaa/First.tsx")
    assert sibling_page(tmp_path, "web/inbox/Card.tsx", "web", None) == "web/inbox/Alpha.tsx"


def test_test_files_and_non_ui_files_are_not_siblings(tmp_path):
    _write(tmp_path, "web/inbox/Card.tsx")
    _write(tmp_path, "web/inbox/A.test.tsx")
    _write(tmp_path, "web/inbox/A.css")
    _write(tmp_path, "web/inbox/notes.md")
    _write(tmp_path, "web/inbox/sub/Nested.tsx")
    _write(tmp_path, "web/inbox/Real.vue")
    assert sibling_page(tmp_path, "web/inbox/Card.tsx", "web", None) == "web/inbox/Real.vue"


def test_target_outside_root_is_ignored_and_falls_back(tmp_path):
    root = tmp_path / "proj"
    _write(root, "web/Home.tsx")
    _write(tmp_path, "outside/Evil.tsx")
    assert sibling_page(root, "../outside/Target.tsx", "web", None) == "web/Home.tsx"


def test_target_folder_missing_falls_back_to_ui_root(tmp_path):
    _write(tmp_path, "web/Home.tsx")
    assert sibling_page(tmp_path, "web/gone/Target.tsx", "web", None) == "web/Home.tsx"


def test_target_alone_in_folder_falls_back_without_returning_target(tmp_path):
    _write(tmp_path, "web/inbox/Card.tsx")
    _write(tmp_path, "web/other/Page.tsx")
    assert sibling_page(tmp_path, "web/inbox/Card.tsx", "web", None) == "web/other/Page.tsx"


def test_package_prefers_first_sibling_using_it(tmp_path):
    _write(tmp_path, "web/inbox/Card.tsx")
    _write(tmp_path, "web/inbox/A.tsx", "plain\n")
    _write(tmp_path, "web/inbox/B.tsx", f'import {{ X }} from "{PKG}";\n')
    _write(tmp_path, "web/inbox/C.tsx", f'import {{ Y }} from "{PKG}";\n')
    assert sibling_page(tmp_path, "web/inbox/Card.tsx", "web", PKG) == "web/inbox/B.tsx"


def test_package_unused_returns_first_candidate(tmp_path):
    _write(tmp_path, "web/inbox/Card.tsx")
    _write(tmp_path, "web/inbox/A.tsx", "plain\n")
    _write(tmp_path, "web/inbox/B.tsx", "plain\n")
    assert sibling_page(tmp_path, "web/inbox/Card.tsx", "web", PKG) == "web/inbox/A.tsx"


def test_package_preference_applies_to_ui_root_fallback(tmp_path):
    _write(tmp_path, "web/a.tsx", "plain\n")
    _write(tmp_path, "web/b.tsx", f'import "{PKG}";\n')
    assert sibling_page(tmp_path, None, "web", PKG) == "web/b.tsx"


def test_no_candidates_anywhere_returns_none(tmp_path):
    _write(tmp_path, "web/inbox/Card.tsx")
    _write(tmp_path, "web/inbox/Card.test.tsx")
    assert sibling_page(tmp_path, "web/inbox/Card.tsx", "web", PKG) is None
    assert sibling_page(tmp_path, None, "missing", None) is None

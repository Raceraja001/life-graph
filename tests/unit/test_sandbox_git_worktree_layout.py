"""Unit tests for `worktree_layout` in `sandbox_git.py`.

The tests exercise the happy path and each error branch.  They construct a
temporary directory tree that mimics a Git worktree and its common repository.
The layout is created with :func:`worktree_layout` and the returned
:class:`GitLayout` is inspected for correctness.

The tests rely only on the public API of `sandbox_git`; no internal helpers are
used directly.
"""

import os
from pathlib import Path

import pytest

from life_graph.services.dev.sandbox_git import (
    GitLayoutError,
    worktree_layout,
)

# Helper to create a minimal but valid worktree layout.
# Returns the Path to the worktree and the common root.


def make_valid_worktree(tmp_path: Path, name: str = "wt") -> tuple[Path, Path]:
    """Create a minimal git worktree under *tmp_path*.

    The layout looks like::

        <tmp>/common/
            objects/
            refs/
            HEAD
            worktrees/<name>/
                .git  (symlink to <common>/worktrees/<name>)
                commondir
                gitdir
        <tmp>/worktree/
            .git  (file pointing to <common>/worktrees/<name>)

    The function returns ``(worktree, common)``.
    """
    common = tmp_path / "common"
    worktrees = common / "worktrees"
    worktree_dir = tmp_path / "worktree"

    # create directories
    common.mkdir()
    worktrees.mkdir(parents=True)
    worktree_dir.mkdir()

    # create common entries
    for entry in ("objects", "refs", "HEAD"):
        if entry == "objects":
            (common / entry).write_text("dummy")
        elif entry == "refs":
            (common / entry).mkdir(parents=True)
        else:  # HEAD
            (common / entry).write_text("ref: refs/heads/main")

    # create gitdir
    gitdir = worktrees / name
    gitdir.mkdir()
    # commondir points to '..' (common)
    (gitdir / "commondir").write_text("../..")
    # gitdir points back to .git in worktree
    dot_git_path = worktree_dir / ".git"
    (gitdir / "gitdir").write_text(str(dot_git_path))

    # create .git file in worktree pointing to gitdir
    dot_git_path.write_text(f"gitdir: {gitdir}")

    return worktree_dir, common


def test_worktree_layout_happy_path(tmp_path: Path):
    worktree, common = make_valid_worktree(tmp_path)
    layout = worktree_layout(worktree)
    assert layout.worktree == worktree.resolve()
    assert layout.common == common.resolve()
    assert layout.gitdir == (common / "worktrees" / "wt").resolve()
    # paths should contain common entries that exist and the gitdir
    expected = [common / "objects", common / "refs", common / "HEAD", layout.gitdir]
    assert set(layout.paths) == set(expected)


# The following tests each error branch in worktree_layout.

# 1. gitdir parent not named 'worktrees'


def test_worktree_layout_invalid_worktrees_parent(tmp_path: Path):
    worktree, common = make_valid_worktree(tmp_path)
    # modify the .git file to point to a gitdir not under worktrees
    bad_gitdir = common / "other" / "wt"
    bad_gitdir.parent.mkdir(parents=True, exist_ok=True)
    bad_gitdir.mkdir()
    (worktree / ".git").write_text(f"gitdir: {bad_gitdir}")
    with pytest.raises(GitLayoutError) as exc:
        worktree_layout(worktree)
    assert "not <common>/worktrees/<name>" in str(exc.value)


# 2. missing commondir or gitdir file


def test_worktree_layout_missing_commondir(tmp_path: Path):
    worktree, common = make_valid_worktree(tmp_path)
    gitdir = common / "worktrees" / "wt"
    # remove commondir
    (gitdir / "commondir").unlink()
    with pytest.raises(GitLayoutError) as exc:
        worktree_layout(worktree)
    assert "missing commondir/gitdir" in str(exc.value)


def test_worktree_layout_missing_gitdir_file(tmp_path: Path):
    worktree, common = make_valid_worktree(tmp_path)
    gitdir = common / "worktrees" / "wt"
    (gitdir / "gitdir").unlink()
    with pytest.raises(GitLayoutError) as exc:
        worktree_layout(worktree)
    assert "missing commondir/gitdir" in str(exc.value)


# 3. commondir does not lead to common


def test_worktree_layout_bad_commondir_path(tmp_path: Path):
    worktree, common = make_valid_worktree(tmp_path)
    gitdir = common / "worktrees" / "wt"
    (gitdir / "commondir").write_text("/invalid/path")
    with pytest.raises(GitLayoutError) as exc:
        worktree_layout(worktree)
    assert "commondir does not lead to" in str(exc.value)


# 4. gitdir file does not point back to .git


def test_worktree_layout_gitdir_not_back(tmp_path: Path):
    worktree, common = make_valid_worktree(tmp_path)
    gitdir = common / "worktrees" / "wt"
    # point to wrong file
    (gitdir / "gitdir").write_text(str(common / "wrong.git"))
    with pytest.raises(GitLayoutError) as exc:
        worktree_layout(worktree)
    assert "does not point back to" in str(exc.value)


# 5. per-worktree config present


def test_worktree_layout_per_worktree_config(tmp_path: Path):
    worktree, common = make_valid_worktree(tmp_path)
    gitdir = common / "worktrees" / "wt"
    (gitdir / "config.worktree").write_text("some config")
    with pytest.raises(GitLayoutError) as exc:
        worktree_layout(worktree)
    assert "per-worktree config" in str(exc.value)


# 6. missing required entry in common


def test_worktree_layout_missing_required(tmp_path: Path):
    worktree, common = make_valid_worktree(tmp_path)
    # remove one required entry
    (common / "HEAD").unlink()
    with pytest.raises(GitLayoutError) as exc:
        worktree_layout(worktree)
    assert "has no HEAD" in str(exc.value)


# 7. common entry symlink


def test_worktree_layout_common_symlink(tmp_path: Path):
    worktree, common = make_valid_worktree(tmp_path)
    # replace objects with a symlink
    (common / "objects").unlink()
    os.symlink("/tmp", str(common / "objects"))
    with pytest.raises(GitLayoutError) as exc:
        worktree_layout(worktree)
    assert "is a symlink" in str(exc.value)


# 8. .git is not a linked worktree file (e.g., directory)


def test_worktree_layout_dot_git_not_file(tmp_path: Path):
    worktree, common = make_valid_worktree(tmp_path)
    # replace .git with a directory
    (worktree / ".git").unlink()
    (worktree / ".git").mkdir()
    with pytest.raises(GitLayoutError) as exc:
        worktree_layout(worktree)
    assert "not a linked worktree's .git file" in str(exc.value)


# 9. .git file contains multiple lines


def test_worktree_layout_dot_git_multiline(tmp_path: Path):
    worktree, common = make_valid_worktree(tmp_path)
    (worktree / ".git").write_text("gitdir: some\nextra")
    with pytest.raises(GitLayoutError) as exc:
        worktree_layout(worktree)
    assert "single gitdir" in str(exc.value)


# 10. .git file points to a relative path


def test_worktree_layout_dot_git_relative(tmp_path: Path):
    worktree, common = make_valid_worktree(tmp_path)
    (worktree / ".git").write_text("gitdir: relative/path")
    with pytest.raises(GitLayoutError) as exc:
        worktree_layout(worktree)
    assert "relative gitdir" in str(exc.value)


# 11. .git file points to a non-existent directory


def test_worktree_layout_dot_git_nonexistent(tmp_path: Path):
    worktree, common = make_valid_worktree(tmp_path)
    (worktree / ".git").write_text("gitdir: /does/not/exist")
    with pytest.raises(GitLayoutError) as exc:
        worktree_layout(worktree)
    assert "canonical existing directory" in str(exc.value)


"""End of test_sandbox_git_worktree_layout.py"""

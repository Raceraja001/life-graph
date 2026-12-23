"""Bring the newest base into a task's branch: the git half of the clash fix.

docs/specs/pr-conflict-fix.md. No model and no database here. The worktree is
cut at the **newest base** and the task's branch is merged into it without a
commit, so ``git diff HEAD`` is the task's change on today's code: every
existing check judges exactly that, and the other pull request's work is never
counted as this task's.

:func:`prepare` merges and sorts what clashed; :func:`problem` judges what the
agent left behind; :func:`land` commits the result with both parents (the
branch first), so pushing it is a fast-forward. Same hardened git as landing
(no hooks, no fsmonitor): the worktree holds agent-written files.
"""

from __future__ import annotations

import logging
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

from life_graph.drivers.seed_branches import _git, unresolved_markers
from life_graph.services.dev.verifiers import (
    _ASSERTION_RE,
    _SKIP_RE,
    _TEST_DEF_RE,
    _is_test_path,
)

logger = logging.getLogger(__name__)

SHA_RE = re.compile(r"^[0-9a-f]{40}$")
_LOCK_NAMES = frozenset(
    {
        "package-lock.json", "npm-shrinkwrap.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock",
        "bun.lockb", "uv.lock", "poetry.lock", "Pipfile.lock", "Cargo.lock", "go.sum",
        "Gemfile.lock", "composer.lock", "gradle.lockfile",
    }
)  # fmt: skip
_MIGRATION_PARTS = frozenset({"migrations", "alembic"})
_MAX_CLASH_BYTES = 1_000_000
_DIVIDER_RE = re.compile(r"^={7}$", re.MULTILINE)
_TEST_NAME_RE = re.compile(r"\bdef\s+(test\w*)|\b(?:it|test)\s*\(\s*(['\"`].*?['\"`])")
_NO_BLOB = "0" * 40
_EMAIL = "life-graph@localhost"


class MergeError(Exception):
    """The merge could not be prepared or landed; the message is for the owner."""


class UnpushedWorkError(MergeError):
    """The branch holds commits the pull request does not: a person decides."""


@dataclass
class Clash:
    """One clashing file: ``lines`` (markers in it) or ``deleted`` (one side removed it)."""

    path: str
    kind: str = "lines"
    deleted_by: str | None = None  # "base" | "task"


@dataclass
class MergePrep:
    """The merge as git left it, before anybody resolved anything."""

    base: str
    head: str
    merge_base: str
    snapshot: str  # the merged tree, markers included
    clashes: list[Clash] = field(default_factory=list)
    needs_person: list[str] = field(default_factory=list)
    task_tests: set[str] = field(default_factory=set)
    renamed: dict[str, str] = field(default_factory=dict)  # new path -> path before both changes
    names: dict[str, set[str]] = field(default_factory=dict)  # path before -> every path since

    @property
    def clean(self) -> bool:
        return not self.clashes and not self.needs_person

    @property
    def files(self) -> list[str]:
        return [c.path for c in self.clashes]


async def _ok(cwd: Path | str, *args: str) -> str:
    code, out, err = await _git(cwd, *args)
    if code != 0:
        raise MergeError(f"git {args[0]} failed: {(err or out).strip()[-200:]}")
    return out


def _paths(out: str) -> list[str]:
    return [p for p in out.split("\0") if p]


async def _text(repo: Path | str, commit: str, path: str) -> str:
    """*path* as *commit* has it ("" when it does not)."""
    code, out, _ = await _git(repo, "show", f"{commit}:{path}")
    return out if code == 0 else ""


async def fetch_base(repo: Path | str, base_branch: str, fetch_git) -> str:
    """The newest commit of *base_branch* on origin. *fetch_git* is authenticated git."""
    ref = f"refs/remotes/origin/{base_branch}"
    code, _, err = await fetch_git(
        repo, "fetch", "--quiet", "origin", f"+refs/heads/{base_branch}:{ref}"
    )
    if code != 0:
        raise MergeError(f"could not fetch {base_branch}: {err.strip()[-200:]}")
    return (await _ok(repo, "rev-parse", f"{ref}^{{commit}}")).strip()


async def _binary(worktree: Path, blob: str) -> bool:
    # `git diff` calls a file binary by the same rule: a NUL near its start.
    code, out, _ = await _git(worktree, "cat-file", "blob", blob)
    return code != 0 or "\0" in out[:8000]


async def _why_person(worktree: Path, path: str, stages: dict[int, tuple[str, str]]) -> str | None:
    """Why this clash is not for an agent (None = it is)."""
    name = PurePosixPath(path)
    if name.name in _LOCK_NAMES:
        return f"{path} is a lock file"
    if _MIGRATION_PARTS & set(name.parts[:-1]):
        return f"{path} is a database migration"
    if any(mode in ("160000", "120000") for mode, _ in stages.values()):
        return f"{path} is a link, not a normal file"
    if set(stages) not in ({1, 2, 3}, {2, 3}, {1, 2}, {1, 3}):
        return f"{path} was renamed on both sides"
    for _mode, blob in stages.values():
        if await _binary(worktree, blob):
            return f"{path} is a binary file"
        size = (await _ok(worktree, "cat-file", "-s", blob)).strip()
        if int(size or 0) > _MAX_CLASH_BYTES:
            return f"{path} is too large"
    return None


async def branch_tip(repo: Path | str, branch: str, head: str) -> str:
    """Where *branch* stands (all zeros: gone). Raises when it holds work of its own.

    It may stand at *head* (the pull request) or at a clash fix of *head* that was
    committed just before a restart. Anything else was never pushed, and moving
    the branch would drop it.
    """
    ref = f"refs/heads/{branch}"
    code, tip, _ = await _git(repo, "rev-parse", "--verify", "--quiet", ref)
    if code != 0:
        return _NO_BLOB
    tip = tip.strip()
    if tip == head:
        return tip
    said = (await _ok(repo, "log", "-1", "--format=%P%x00%ce", tip)).strip()
    parents, committer = said.split("\0")
    if parents.split()[:1] == [head] and len(parents.split()) == 2 and committer == _EMAIL:
        return tip
    raise UnpushedWorkError("the task's branch has commits that are not in the pull request")


async def _renames(worktree: Path, old: str, new: str) -> dict[str, str]:
    """``{path in old: path in new}`` of the files renamed between two commits."""
    out = _paths(await _ok(worktree, "diff", "--name-status", "-M", "--diff-filter=R", "-z",
                           old, new))  # fmt: skip
    return {out[i + 1]: out[i + 2] for i in range(0, len(out) - 2, 3)}


async def prepare(worktree: Path, head: str) -> MergePrep:
    """Merge the task's commit *head* into *worktree* (at the newest base), uncommitted."""
    if not SHA_RE.match(head):
        raise MergeError("the task has no verified commit to start from")
    base = (await _ok(worktree, "rev-parse", "HEAD")).strip()
    merge_base = (await _ok(worktree, "merge-base", base, head)).strip()
    if merge_base == head:
        raise MergeError("the newest code already contains this change")
    code, out, err = await _git(
        worktree, "-c", f"user.email={_EMAIL}", "-c", "user.name=Life Graph",
        "-c", "merge.conflictStyle=zdiff3", "-c", "rerere.enabled=false",
        "merge", "--no-commit", "--no-ff", "--no-verify", head,
    )  # fmt: skip
    stages: dict[str, dict[int, tuple[str, str]]] = {}
    for entry in _paths(await _ok(worktree, "ls-files", "-u", "-z")):
        meta, path = entry.split("\t", 1)
        mode, blob, stage = meta.split()
        stages.setdefault(path, {})[int(stage)] = (mode, blob)
    if code != 0 and not stages:
        raise MergeError(f"git merge failed: {(err or out).strip()[-200:]}")
    clashes: list[Clash] = []
    person: list[str] = []
    for path, sides in sorted(stages.items()):
        why = await _why_person(worktree, path, sides)
        if why:
            person.append(why)
        elif set(sides) == {1, 2}:
            clashes.append(Clash(path, "deleted", "task"))
        elif set(sides) == {1, 3}:
            clashes.append(Clash(path, "deleted", "base"))
        else:
            clashes.append(Clash(path))
    await _ok(worktree, "add", "-A")
    snapshot = (await _ok(worktree, "write-tree")).strip()
    # Forget the merge, keep its result: from here on it is a plain change on the base.
    await _ok(worktree, "merge", "--quit")
    changed = _paths(await _ok(worktree, "diff", "--name-only", "-z", merge_base, head))
    names: dict[str, set[str]] = {}
    for side in (base, head):
        for was, now in (await _renames(worktree, merge_base, side)).items():
            names.setdefault(was, {was}).add(now)
    return MergePrep(
        base=base, head=head, merge_base=merge_base, snapshot=snapshot, clashes=clashes,
        needs_person=person, task_tests={p for p in changed if _is_test_path(p)},
        renamed={now: was for was, every in names.items() for now in every}, names=names,
    )  # fmt: skip


async def _current_tree(worktree: Path) -> str:
    await _ok(worktree, "add", "-A")
    return (await _ok(worktree, "write-tree")).strip()


def _drop_emptied(worktree: Path, prep: MergePrep) -> None:
    """An agent without a delete tool empties a file to remove it (told so in the brief)."""
    for clash in prep.clashes:
        path = worktree / clash.path
        if clash.kind != "deleted" or path.is_symlink() or not path.is_file():
            continue
        if not path.read_bytes().strip():
            path.unlink()


def _wanted(mb: Counter, base: Counter, head: Counter) -> Counter:
    """What a merge of both sides must still hold: added by either, removed by none."""
    out: Counter = Counter()
    for key in set(base) | set(head):
        was, ours, theirs = mb[key], base[key], head[key]
        out[key] = max(ours, theirs) if was == 0 else max(0, ours + theirs - was)
    return +out


def _names(text: str) -> Counter:
    return Counter(a or b for a, b in _TEST_NAME_RE.findall(text))


def _matching(text: str, pattern: re.Pattern) -> Counter:
    return Counter(line.strip() for line in text.splitlines() if pattern.search(line))


async def _sides(worktree: Path, prep: MergePrep, path: str) -> list[str]:
    """*path* before both changes, on the base and in the task, under the name each uses."""
    every = [path, *sorted(prep.names.get(prep.renamed.get(path, ""), set()) - {path})]
    texts = []
    for commit in (prep.merge_base, prep.base, prep.head):
        found = [await _text(worktree, commit, name) for name in every]
        texts.append(next((t for t in found if t), ""))
    return texts


async def lost_tests(worktree: Path, prep: MergePrep, files: list[str]) -> str | None:
    """What either side's tests lost in *files* (None = nothing)."""
    for rel in files:
        path = worktree / rel
        now = path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""
        mb, base, head = await _sides(worktree, prep, rel)
        have = _names(now)
        gone = sorted(k for k, n in _wanted(_names(mb), _names(base), _names(head)).items()
                      if have[k] < n)  # fmt: skip
        if gone:
            return f"a test was lost in {rel}: {', '.join(gone[:5])}"
        # Counted, not compared: following a rename rightly rewrites an assertion.
        for what, pattern in (("test", _TEST_DEF_RE), ("assertion", _ASSERTION_RE)):
            want = _wanted(*(_matching(t, pattern) for t in (mb, base, head))).total()
            left = _matching(now, pattern).total()
            if left < want:
                return f"{rel} has {want - left} fewer {what}(s) than both sides together"
        allowed = _wanted(*(_matching(t, _SKIP_RE) for t in (mb, base, head))).total()
        if _matching(now, _SKIP_RE).total() > allowed:
            return f"a test in {rel} was switched off"
    return None


async def problem(worktree: Path, prep: MergePrep) -> str | None:
    """Why the resolved merge must be refused, in plain words (None = it may be checked)."""
    _drop_emptied(worktree, prep)
    tree = await _current_tree(worktree)
    changed = _paths(await _ok(worktree, "diff-tree", "-r", "--no-renames", "--name-only", "-z",
                               prep.snapshot, tree))  # fmt: skip
    clashing = set(prep.files)
    strays = [p for p in changed if p not in clashing and p not in prep.task_tests]
    if strays:
        return f"the agent changed a file that did not clash: {', '.join(strays[:5])}"
    marked = unresolved_markers(worktree, sorted(clashing | set(changed)))
    if marked:
        return f"clash markers are left in {', '.join(marked[:5])}"
    for clash in prep.clashes:
        path = worktree / clash.path
        if clash.kind != "lines":
            continue
        if not path.is_file():
            return f"{clash.path} was removed, but neither side removed it"
        text = path.read_text(encoding="utf-8", errors="replace")
        _, *sides = await _sides(worktree, prep, clash.path)
        if len(_DIVIDER_RE.findall(text)) > max(len(_DIVIDER_RE.findall(s)) for s in sides):
            return f"clash markers are left in {clash.path}"
    tests = sorted({p for p in [*changed, *clashing] if _is_test_path(p)})
    lost = await lost_tests(worktree, prep, tests)
    if lost:
        return lost
    if tree == (await _ok(worktree, "rev-parse", f"{prep.base}^{{tree}}")).strip():
        return "nothing of this change is left on top of the newest code"
    return None


async def fix_diff(worktree: Path, prep: MergePrep) -> str:
    """Only what the fix changed: the merge as git left it, against the result."""
    tree = await _current_tree(worktree)
    return await _ok(worktree, "diff", "--no-color", prep.snapshot, tree)


async def land(worktree: Path, prep: MergePrep, branch: str, message: str, tip: str) -> str:
    """Commit the result as a merge commit and move *branch* to it; the new commit.

    First parent the branch's commit, second the base: a push of it is a
    fast-forward. The branch moves only from *tip*, what :func:`branch_tip` said at
    the start (compare and swap).
    """
    tree = await _current_tree(worktree)
    commit = (
        await _ok(
            worktree, "-c", f"user.email={_EMAIL}", "-c", "user.name=Life Graph",
            "-c", "commit.gpgsign=false",
            "commit-tree", tree, "-p", prep.head, "-p", prep.base, "-m", message,
        )
    ).strip()  # fmt: skip
    ref = f"refs/heads/{branch}"
    code, _, _ = await _git(worktree, "update-ref", ref, commit, tip)
    if code != 0:
        raise UnpushedWorkError("the task's branch changed while the clash was being fixed")
    return commit


async def undo(repo: Path | str, branch: str, commit: str, kept: Path | None) -> bool:
    """Take back a landed fix the owner declined: the branch, and the *kept* worktree.

    True when a kept worktree stands at the task's own commit again.
    """
    head = (await _ok(repo, "rev-parse", "--verify", f"{commit}^1")).strip()
    await _ok(repo, "update-ref", f"refs/heads/{branch}", head, commit)
    if kept is None or not kept.is_dir():
        return False
    return await _move_kept(kept, commit, head)


async def advance_kept(kept: Path, prep: MergePrep, commit: str) -> bool:
    """Move a worktree kept for ``continue_task`` onto the merged commit.

    Left at the old commit, its next landing would drop the merge. False when it
    could not be moved safely (it changed, or stands elsewhere).
    """
    return await _move_kept(kept, prep.head, commit)


async def _move_kept(kept: Path, old: str, new: str) -> bool:
    code, head, _ = await _git(kept, "rev-parse", "HEAD")
    if code != 0 or head.strip() != old:
        return False
    code, dirty, _ = await _git(kept, "status", "--porcelain")
    if code != 0 or dirty.strip():
        return False
    code, _, _ = await _git(kept, "checkout", "--quiet", "--detach", new)
    return code == 0

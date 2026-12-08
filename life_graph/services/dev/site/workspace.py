"""A step's folder, and the site's repository.

A run works in a throwaway folder the sandbox may mount; nothing of the repository's git
data is in it. What it made is copied back as plain files and committed on the site's own
branch by life-graph. Nothing is committed to the main branch here.
"""

from __future__ import annotations

import asyncio
import contextlib
import os
import shutil
import uuid
from pathlib import Path
from typing import TYPE_CHECKING

from life_graph.drivers.dispatcher import tenant_scratch_root
from life_graph.services.dev import github_pr
from life_graph.services.dev.site import shots

if TYPE_CHECKING:
    from collections.abc import Iterator

BRANCH = "site-flow"
MAX_BYTES = 40_000_000
MAX_FILES = 600
_SKIP = {".git", "node_modules", ".claude", "look", "__pycache__"}
_ID = ("-c", "user.name=life-graph", "-c", "user.email=life-graph@localhost")

_LOOK = """// Photographs your pages: node tools/look.cjs [/path ...]
const fs = require("fs"), path = require("path"), { spawnSync } = require("child_process");
const root = "/work/ROOT", out = "/work/look";
const asked = process.argv.slice(2);
const pages = (asked.length ? asked : ["/"]).map((p) => ({
  id: p.replace(/[^a-z0-9]+/gi, "-").replace(/^-|-$/g, "") || "home", path: p }));
fs.rmSync(out, { recursive: true, force: true });
fs.mkdirSync(out, { recursive: true });
fs.writeFileSync("/tmp/plan.json",
  JSON.stringify({ root, out, pages, axe: true, positions: 7, widths: [390, 1440] }));
const r = spawnSync("node", [path.join(__dirname, "shoot.cjs"), "/tmp/plan.json"],
  { encoding: "utf8", env: { ...process.env, NODE_PATH: "/opt/ui-check/node_modules" } });
const line = (r.stdout || "").split("\\n").find((l) => l.startsWith("SITE_SHOTS "));
if (!line) { console.error(r.stderr || "no pictures"); process.exit(1); }
for (const p of JSON.parse(line.slice(11)).pages) {
  const f = p.facts || {};
  console.log(`${p.id} ${p.width}px: ${p.shots.length} pictures, ${f.height}px tall, ` +
    `${Math.round(p.bytes / 1000)} KB${f.overflow > 1 ? `, SCROLLS SIDEWAYS ${f.overflow}px` : ""}`);
  for (const x of [p.error, ...p.errors, ...p.failed, ...(p.broken || []).map((b) => `broken link ${b}`),
    ...(f.images || []).map((i) => `missing picture ${i}`), ...(p.axe || [])]) if (x) console.log(`  ! ${x}`);
}
console.log("Open look/*.jpg with the Read tool.");
"""


class WorkspaceError(Exception):
    """The folder or repository could not be used; the message says why."""


@contextlib.contextmanager
def folder(tenant_id: str) -> Iterator[Path]:
    path = Path(tenant_scratch_root(tenant_id)).resolve() / f"site_{uuid.uuid4().hex[:12]}"
    path.mkdir(mode=0o700)
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def add_tools(work: Path, root: str) -> None:
    """``tools/look.cjs``: the builder's own eyes, on the folder *root*."""
    tools = work / "tools"
    tools.mkdir()
    shutil.copyfile(shots.SCRIPT, tools / "shoot.cjs")
    (tools / "look.cjs").write_text(_LOOK.replace("ROOT", root), encoding="utf-8")


def copy_plain(src: Path, dest: Path, skip: set[str] | None = None) -> None:
    """Copy a tree of regular files. Links are refused: an agent wrote this tree."""
    left = _SKIP | (skip or set())
    total = count = 0
    for base, dirs, files in os.walk(src):
        here = Path(base)
        dirs[:] = [d for d in dirs if d not in left and not (here / d).is_symlink()]
        for name in files:
            file = here / name
            if name in left or name.startswith(".env"):
                continue
            if file.is_symlink() or not file.is_file():
                raise WorkspaceError(f"{file.relative_to(src)} is not a plain file")
            total, count = total + file.stat().st_size, count + 1
            if total > MAX_BYTES or count > MAX_FILES:
                raise WorkspaceError("the result is too large (40 MB, 600 files)")
            target = dest / file.relative_to(src)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(file, target)


async def _git(repo: str | Path, *args: str) -> str:
    code, out, err = await github_pr._git(repo, *args)
    if code != 0:
        raise WorkspaceError(f"git {args[0]} failed: {(err or out)[-300:]}")
    return out


@contextlib.asynccontextmanager
async def checkout(repo: str, tenant_id: str):
    """The site's branch, checked out in a throwaway worktree (made from main when new)."""
    await _git(repo, "worktree", "prune")
    code, _, _ = await github_pr._git(repo, "rev-parse", "-q", "--verify", f"refs/heads/{BRANCH}")
    with folder(tenant_id) as tmp:
        tree = tmp / "repo"
        start = ["-b", BRANCH, str(tree), "main"] if code != 0 else [str(tree), BRANCH]
        await _git(repo, "worktree", "add", "--force", *start)
        try:
            yield tree
        finally:
            await github_pr._git(repo, "worktree", "remove", "--force", str(tree))


async def save(
    repo: str, tenant_id: str, parts: dict[str, Path | str], message: str, push: bool
) -> str:
    """Commit *parts* (a path in the repo -> a folder that replaces it, or text).

    ``"."`` replaces everything except ``docs/`` and ``designs/``. Returns the commit.
    """
    async with checkout(repo, tenant_id) as tree:
        for rel, source in parts.items():
            target = tree / rel
            if isinstance(source, str):
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(source, encoding="utf-8")
                continue
            if rel == ".":
                for old in tree.iterdir():
                    if old.name not in (".git", ".github", "docs", "designs"):
                        shutil.rmtree(old) if old.is_dir() else old.unlink()
                # The workflow files stay life-graph's: an agent never edits CI here.
                await asyncio.to_thread(
                    copy_plain, source, target, {".github", "docs", "designs"}
                )
                continue
            shutil.rmtree(target, ignore_errors=True)
            await asyncio.to_thread(copy_plain, source, target)
        await _git(tree, "add", "-A")
        if await _git(tree, "status", "--porcelain"):
            await _git(tree, *_ID, "commit", "-q", "-m", message)
        commit = await _git(tree, "rev-parse", "HEAD")
        if push:
            await _git(tree, "push", "-q", "-u", "origin", BRANCH)
    return commit.strip()

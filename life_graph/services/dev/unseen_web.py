"""Does a web change only add code that no screen uses yet?

docs/specs/hands-free-projects.md, AC-16. A UI change waits for a person, because the owner
wants to see what a screen looks like. A change that only adds new modules has nothing to
look at: no existing file changed, so none can import them. Reads git, never the working
copy. Strict on purpose: whatever is not clearly unused counts as seen, so the owner looks.
"""

from __future__ import annotations

import json
import re
from pathlib import PurePosixPath
from typing import Any

from life_graph.services.dev import github_pr

# A tool that picks files up by their place or name, so a new one can show without an import.
_PICKS_UP_FILES = re.compile(
    r"^(?:next|nuxt|astro|gatsby|vike|expo(?:-router)?|tailwindcss|unocss)$"
    r"|^@(?:remix-run|sveltejs|react-router|tailwindcss|unocss|nuxt|astrojs|storybook)/"
    r"|router-(?:plugin|vite)|unplugin|vite-plugin|^@vitejs/plugin-(?!react(?:-swc)?$)"
)
# Code that loads files it does not name: globs, folder reads, import() of anything but one string.
_GLOBS = r"import\.meta\.glob|require\.context"
_LOADS_UNNAMED = (
    _GLOBS + r"|readdir|\bGlob\b|\bglob(Sync)?[[:space:]]*\(|import\.meta\.url"
    r"|\b(import|require)[[:space:]]*\((/\*.*\*/)?[[:space:]]*([^\"'/[:space:])]|$)"
    r"|\bimport[[:space:]]*(\([[:space:]]*/|/\*|$)"
    r"|\b(import|require)[[:space:]]*\([[:space:]]*[\"'][^\"']*[\"'][[:space:]]*[^)[:space:]]"
)
# Only names a bundler never picks up by accident; "x_test.ts" is a module like any other.
_TEST = re.compile(r"\.(?:test|spec)\.tsx?$")
# A module of its own has a real import or export; "declare" or "///" can change types elsewhere.
_OWN_SCOPE = re.compile(
    r"^(?:export\s+(?:const|function|class|type|interface|async|default|enum|\{)"
    r"|import\s+(?:type\b|[\"'{*]|\w+\s+from\b))",
    re.MULTILINE,
)
_REACHES_OUT = re.compile(r"\bdeclare\b|///")
_BLOCK_COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)
_BUN_TYPES = '/// <reference types="bun" />\n'  # the first line of many of race-app's tests
_IMPORTS_A_TEST = (
    r"\b(from|import|require)[[:space:]]*\(?[[:space:]]*[\"'][^\"']*\.(test|spec)(\.[jt]sx?)?[\"']"
)
_NEW_FILE = re.compile(r":000000 100644 [0-9a-f]+ [0-9a-f]+ A$")


def _changes(raw: str) -> list[tuple[str, str]] | None:
    """``git diff --raw -z`` as (what happened, path); None when it reads oddly."""
    parts = raw.strip("\0\n").split("\0")
    if len(parts) < 2 or len(parts) % 2:
        return None
    return list(zip(parts[::2], parts[1::2], strict=True))


def _app_of(path: str, packages: set[str]) -> str | None:
    """The nearest folder above *path* with a package.json; "." for the repository's own."""
    for parent in PurePosixPath(path).parents:
        if str(parent / "package.json") in packages:
            return str(parent)
    return None


def _takes_a_name(path: str, existing: list[str]) -> bool:
    """Whether an existing import could now find *path* instead of what it found before."""
    stem = re.sub(r"\.tsx?$", "", path).lower()
    return any(
        p.lower() == stem or p.lower().startswith((f"{stem}.", f"{stem}/")) for p in existing
    )


def _tools(package_json: str) -> set[str]:
    try:
        package: Any = json.loads(package_json)
        return {n for k in ("dependencies", "devDependencies") for n in (package.get(k) or {})}
    except (ValueError, AttributeError, TypeError):
        return set()


def _plain_vite_app(package_json: str) -> bool:
    names = _tools(package_json)
    return "vite" in names and not any(_PICKS_UP_FILES.search(n) for n in names)


def _is_module(path: str) -> bool:
    name = PurePosixPath(path).name
    return name.endswith(".ts") and name != "index.ts" and name.count(".") == 1


def _added(changes: list[tuple[str, str]]) -> list[str] | None:
    """The new files, or None when the change does more than add modules and touch tests."""
    new = []
    for what, path in changes:
        is_new = bool(_NEW_FILE.match(what))
        if not (_TEST.search(path) or (is_new and _is_module(path))):
            return None
        if is_new:
            new.append(path)
        elif not what.endswith(" M"):
            return None
    return new if any(_is_module(p) for p in new) else None


async def _git(repo: str, *args: str) -> tuple[int, str, str]:
    # A replace ref could show another file than the one that lands.
    return await github_pr._git(repo, "--no-replace-objects", *args)


async def only_adds_unused(repo: str, base_branch: str | None, branch: str) -> bool:
    """Whether *branch* only adds modules (and tests) that nothing in its base can load.

    The start is where *branch* left the project's own branch on GitHub, so commits an agent
    made along the way are looked at too.
    """
    if not repo or not base_branch:
        return False
    try:
        code, base, _ = await _git(
            repo, "merge-base", f"refs/remotes/origin/{base_branch}", f"{branch}^{{commit}}"
        )
        return code == 0 and await _only_adds_unused(repo, base, branch)
    except github_pr.PullRequestError:
        return False


async def _only_adds_unused(repo: str, base: str, branch: str) -> bool:
    code, raw, _ = await _git(
        repo, "diff", "--raw", "-z", "--no-renames", "--no-abbrev", base, branch, "--"
    )
    changes = _changes(raw) if code == 0 else None
    new = _added(changes) if changes else None
    if not changes or not new:
        return False
    code, listing, _ = await _git(repo, "ls-tree", "-r", "-z", "--name-only", base)
    if code != 0:
        return False
    existing = [p for p in listing.split("\0") if p]
    if any(_takes_a_name(p, existing) for p in new):
        return False
    packages = {p for p in existing if PurePosixPath(p).name == "package.json"}
    apps = set()
    for _, path in changes:
        app = _app_of(path, packages)
        # Beside src/ lie the files the build tool finds by name (vite.config.ts, public/).
        if app is None or "src" not in PurePosixPath(path).relative_to(app).parts[:1]:
            return False
        if "node_modules" in path or not await _keeps_to_itself(repo, branch, path):
            return False
        apps.add(app)
    for app in apps:
        if not await _names_every_file(repo, base, app):
            return False
    return True


async def _keeps_to_itself(repo: str, branch: str, path: str) -> bool:
    code, text, _ = await _git(repo, "show", f"{branch}:{path}")
    if code != 0:
        return False
    if _TEST.search(path):
        text = text.removeprefix(_BUN_TYPES)
    own = _OWN_SCOPE.search(_BLOCK_COMMENT.sub("", text))
    return own is not None and not _REACHES_OUT.search(text)


async def _nowhere(repo: str, pattern: str, base: str, *where: str) -> bool:
    # 1 is git's "no match"; anything else is a hit or a failure.
    code, _, _ = await _git(
        repo, "grep", "-qE", "-e", pattern, base, "--", *where, ":(exclude)*.md"
    )
    return code == 1


async def _names_every_file(repo: str, base: str, app: str) -> bool:
    """Whether the app is a plain Vite app whose code names each file it loads."""
    prefix = "" if app == "." else f"{app}/"
    code, package_json, _ = await _git(repo, "show", f"{base}:{prefix}package.json")
    if code != 0 or not _plain_vite_app(package_json):
        return False
    if prefix:  # tools the whole repository shares
        code, package_json, _ = await _git(repo, "show", f"{base}:package.json")
        if code == 0 and any(_PICKS_UP_FILES.search(n) for n in _tools(package_json)):
            return False
    # public/ is copied, not built; docs/ is no part of the app.
    tests = (":(exclude)*.test.ts*", ":(exclude)*.spec.ts*")
    return (
        await _nowhere(repo, _LOADS_UNNAMED, base, app, f":(exclude){prefix}public")
        and await _nowhere(repo, _IMPORTS_A_TEST, base, app, *tests)
        and await _nowhere(repo, _GLOBS, base, ".", ":(exclude)docs")
    )

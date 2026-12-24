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
from life_graph.services.dev.file_kinds import is_test_path

# A tool that picks files up by their place or name, so a new one can show without an import.
_PICKS_UP_FILES = re.compile(
    r"^(?:next|nuxt|astro|gatsby|vike|expo(?:-router)?|tailwindcss|unocss)$"
    r"|^@(?:remix-run|sveltejs|react-router|tailwindcss|unocss|nuxt|astrojs|storybook)/"
    r"|router-(?:plugin|vite)|unplugin|vite-plugin|^@vitejs/plugin-(?!react(?:-swc)?$)"
)
# Code that loads files it does not name: globs, folder reads, import() of anything but one string.
_LOADS_UNNAMED = (
    r"import\.meta\.glob|require\.context|readdir|\bGlob\b|\bglob(Sync)?\("
    r"|(import|require)\((/\*.*\*/)?[[:space:]]*([^\"'/[:space:])]|$)|import\([[:space:]]*/"
    r"|import\.meta\.url"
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
    stem = path.removesuffix(".ts").lower()
    return any(
        p.lower() == stem or p.lower().startswith((f"{stem}.", f"{stem}/")) for p in existing
    )


def _plain_vite_app(package_json: str) -> bool:
    try:
        package: Any = json.loads(package_json)
        names = {n for k in ("dependencies", "devDependencies") for n in (package.get(k) or {})}
    except (ValueError, AttributeError, TypeError):
        return False
    return "vite" in names and not any(_PICKS_UP_FILES.search(n) for n in names)


def _new_modules(changes: list[tuple[str, str]]) -> list[str] | None:
    """The new TypeScript modules, or None when the change does anything else as well."""
    modules = []
    for what, path in changes:
        if not _NEW_FILE.match(what):
            if is_test_path(path) and what.endswith(" M"):
                continue
            return None
        if is_test_path(path):
            continue
        name = PurePosixPath(path).name
        if not name.endswith(".ts") or name == "index.ts" or name.count(".") > 1:
            return None
        modules.append(path)
    return modules or None


async def only_adds_unused(repo: str, base: str | None, branch: str) -> bool:
    """Whether *branch* only adds modules (and tests) that nothing in *base* can load."""
    if not repo or not base:
        return False
    try:
        return await _only_adds_unused(repo, base, branch)
    except github_pr.PullRequestError:
        return False


async def _only_adds_unused(repo: str, base: str, branch: str) -> bool:
    code, raw, _ = await github_pr._git(
        repo, "diff", "--raw", "-z", "--no-renames", "--no-abbrev", base, branch, "--"
    )
    changes = _changes(raw) if code == 0 else None
    modules = _new_modules(changes) if changes else None
    if not modules:
        return False
    code, listing, _ = await github_pr._git(repo, "ls-tree", "-r", "-z", "--name-only", base)
    if code != 0:
        return False
    existing = [p for p in listing.split("\0") if p]
    if any(_takes_a_name(m, existing) for m in modules):
        return False
    packages = {p for p in existing if PurePosixPath(p).name == "package.json"}
    app_of = {m: _app_of(m, packages) for m in modules}
    for module, app in app_of.items():
        # Beside src/ lie the files the build tool finds by name (vite.config.ts, public/).
        if app is None or "src" not in PurePosixPath(module).relative_to(app).parts[:1]:
            return False
    for app in set(app_of.values()):
        if not await _names_every_file(repo, base, str(app)):
            return False
    return True


async def _names_every_file(repo: str, base: str, app: str) -> bool:
    """Whether the app is a plain Vite app whose code names each file it loads."""
    path = "package.json" if app == "." else f"{app}/package.json"
    code, package_json, _ = await github_pr._git(repo, "show", f"{base}:{path}")
    if code != 0 or not _plain_vite_app(package_json):
        return False
    # 1 is git's "no match"; anything else is a hit or a failure. public/ is copied, not built.
    public = f":(exclude){'' if app == '.' else app + '/'}public"
    code, _, _ = await github_pr._git(
        repo, "grep", "-qE", "-e", _LOADS_UNNAMED, base, "--", app, ":(exclude)*.md", public
    )
    return code == 1

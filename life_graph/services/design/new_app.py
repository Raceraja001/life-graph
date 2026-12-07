"""Create an app from the starter template and a design kit, and register it as a project.

race-app docs/research/2026-12-03-new-app-design-decision.md, wave 1 item 4. Projects
are otherwise registered by pointing the registry at an existing folder
(kernel/project_registry.py ``register``); this makes the folder first:

1. generate the kit for the seed (services/design/kit.py);
2. copy design-kit/template (React + Vite + shadcn/ui, themed only by the kit's
   tokens) to a new folder and fill in the app's name;
3. write the kit: ``src/design/`` (theme.css, tailwind-theme.css, tokens.json,
   fonts.css), ``DESIGN.md``, ``.claude/skills/design-kit/SKILL.md``;
4. write the house rules for every driver (services/design/house_rules.py);
5. add the kit's fonts as @fontsource packages (OFL fonts; npm resolves the lock
   file only, with ``--ignore-scripts``: nothing is installed or run). Offline, the
   app keeps the fonts' system fallbacks and the result says so;
6. ``git init`` and commit, then register the project with everything a UI task
   needs from its first run: ``design_system`` (with ``tokens_json``, the
   token_contrast hook), a ``ui_recipe`` for ui_geometry and ``ui-check``,
   ``mockup_first: auto``, ``house_rules``, and ``required_checks`` token_contrast,
   no_raw_colors and ui_geometry;
7. with ``design_new_app_github`` on (the default), give it a private GitHub
   repository with a CI workflow (services/design/new_app_github.py) and register
   it with ``pr_mode: github`` and that ``git_url``. Off, or when any GitHub step
   fails (the note says why), ``pr_mode`` is local.

Creating an app writes a repository on the host and registers it, so the API
allows it to the owner only (api/design.py).
"""

from __future__ import annotations

import asyncio
import json
import logging
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from life_graph.config import settings
from life_graph.runtime import get_project_registry
from life_graph.services.design import house_rules, kit, new_app_github
from life_graph.services.design.gallery import fontsource_package
from life_graph.services.dev.quality import standards as quality_standards

logger = logging.getLogger(__name__)

DEV_PORT = 4199
_SLUG = re.compile(r"[^a-z0-9]+")
_TEXT_SUFFIXES = (".json", ".html", ".ts", ".tsx", ".css", ".md", ".mjs")
_SKIP = {"node_modules", "dist", ".git", ".ui-check"}
_GIT_ID = ("-c", "user.name=life-graph", "-c", "user.email=life-graph@localhost")


class NewAppError(ValueError):
    """The app could not be created; the message says why (nothing was registered)."""


@dataclass
class Created:
    """What :func:`create` made."""

    path: Path
    project: dict[str, Any] | None
    kit: dict[str, Any]
    fonts: str
    notes: list[str] = field(default_factory=list)


def template_dir() -> Path:
    return kit.kit_dir() / "template"


def slugify(name: str) -> str:
    slug = _SLUG.sub("-", name.lower()).strip("-")[:60].strip("-")
    if not slug:
        raise NewAppError("the app name needs at least one letter or digit")
    return slug


def default_root() -> Path:
    """Where new apps go: ``design_new_app_root``, else the first ``tool_fs_roots`` entry."""
    if settings.design_new_app_root:
        return Path(settings.design_new_app_root)
    roots = settings.tool_fs_roots_list
    if not roots:
        raise NewAppError("no folder for new apps: set design_new_app_root or tool_fs_roots")
    return Path(roots[0])


def ui_recipe() -> dict[str, Any]:
    """The template's UI recipe: its dev server and the one starter page, both schemes."""
    return {
        # node_modules and the worktree are read-only in the UI-check sandbox: Vite's
        # dependency cache goes to /tmp (the template's vite.config.mjs reads it).
        "dev_command": f"VITE_CACHE_DIR=/tmp/vite-cache npm run dev -- --port {DEV_PORT} --strictPort",
        "base_url": f"http://127.0.0.1:{DEV_PORT}",
        "wait_for": "main",
        "routes": [{"name": "home", "path": "/"}],
        "auth": {"local_storage": {"theme": "{scheme}"}},
        "ui_paths": ["src/**", "index.html"],
        "settle_ms": 500,
    }


def design_system() -> dict[str, str]:
    return {
        "kind": "shadcn",
        "package": "@/components/ui",
        "tokens_path": "src/design/theme.css",
        "tokens_json": "src/design/tokens.json",
        "catalogue_path": ".claude/skills/design-kit/SKILL.md",
        "ui_root": "src",
    }


def registration(
    name: str, path: Path, description: str | None, git_url: str | None = None
) -> dict[str, Any]:
    """The project registry fields for a new app (``pr_mode: github`` once it has a repo)."""
    return {
        "name": name,
        "path": str(path),
        "description": description or f"{name}: created from the design-kit starter template",
        "design_system": design_system(),
        "ui_recipe": ui_recipe(),
        "house_rules": house_rules.current().version,
        "mockup_first": "auto",
        "required_checks": ["token_contrast", "no_raw_colors", "ui_geometry"],
        "sandbox_toolchain": "node",
        "sandbox_test_command": "npm run check",
        "base_branch": "main",
        "product_deploy": True,
        "pr_mode": "github" if git_url else "local",
        **({"git_url": git_url} if git_url else {}),
    }


def _fill(text: str, values: dict[str, str]) -> str:
    for key, value in values.items():
        text = text.replace(f"__{key}__", value)
    return text


def write_files(dest: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")


def kit_files(generated: dict[str, Any], fonts_css: str) -> dict[str, str]:
    """Where each generated file goes in the app."""
    files = generated["files"]
    return {
        "src/design/theme.css": files["theme.css"],
        "src/design/tailwind-theme.css": files["tailwind-theme.css"],
        "src/design/tokens.json": files["tokens.json"],
        "src/design/fonts.css": fonts_css,
        "DESIGN.md": files["DESIGN.md"],
        ".claude/skills/design-kit/SKILL.md": files["SKILL.md"],
    }


def font_packages(seed: dict[str, Any]) -> list[str]:
    return sorted({fontsource_package(f) for f in seed["fonts"].values()})


def fonts_css(packages: list[str]) -> str:
    head = "/* The kit's fonts (Google Fonts, OFL), self-hosted through @fontsource. */\n"
    weights = ("400", "500", "600", "700")
    return head + "".join(f'@import "{p}/{w}.css";\n' for p in packages for w in weights)


async def _run(
    cmd: list[str], cwd: Path, timeout: int, env: dict[str, str] | None = None
) -> tuple[int, str]:
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        cwd=str(cwd),
        env=env,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )
    try:
        out, _ = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except TimeoutError:
        proc.kill()
        await proc.wait()
        return 124, "timed out"
    return proc.returncode or 0, (out or b"").decode("utf-8", "replace")[-2000:]


async def add_fonts(dest: Path, packages: list[str]) -> str:
    """Add the font packages to package.json and resolve the lock file; "" or why not."""
    pkg_path = dest / "package.json"
    original = pkg_path.read_text(encoding="utf-8")
    pkg = json.loads(original)
    pkg.setdefault("dependencies", {}).update({p: "^5" for p in packages})
    pkg["dependencies"] = dict(sorted(pkg["dependencies"].items()))
    pkg_path.write_text(json.dumps(pkg, indent=2) + "\n", encoding="utf-8")
    code, out = await _run(
        ["npm", "install", "--package-lock-only", "--ignore-scripts", "--no-audit", "--no-fund"],
        dest,
        timeout=300,
    )
    if code != 0:
        pkg_path.write_text(original, encoding="utf-8")
        return f"npm could not resolve the font packages (exit {code}): {out.strip()[-300:]}"
    return ""


async def _commit(dest: Path, name: str) -> None:
    for cmd in (
        ["git", "init", "-q", "-b", "main"],
        ["git", "add", "-A"],
        ["git", *_GIT_ID, "commit", "-q", "-m", f"Create {name} from the design-kit starter"],
    ):
        code, out = await _run(cmd, dest, timeout=120)
        if code != 0:
            raise NewAppError(f"{' '.join(cmd[:2])} failed: {out.strip()[-300:]}")


async def create(
    tenant_id: str,
    name: str,
    seed: dict[str, Any],
    *,
    path: str | None = None,
    description: str | None = None,
    item: str = "item",
    approved_by: str | None = None,
    register: bool = True,
    github: bool | None = None,
) -> Created:
    """Create the app folder, commit it and (with *register*) register the project.

    *github*: give the app a private GitHub repository; None = ``design_new_app_github``.

    Raises:
        NewAppError: bad name or path, the folder exists, or a step failed.
        kit.SeedError / kit.KitUnavailableError: the kit could not be generated.
    """
    name = name.strip()
    if not name or len(name) > 80:
        raise NewAppError("the app name is 1-80 characters")
    slug = slugify(name)
    item = re.sub(r"[^A-Za-z -]", "", item).strip().lower()[:30] or "item"
    dest = Path(path) if path else default_root() / slug
    if not dest.is_absolute():
        raise NewAppError("path must be absolute")
    if dest.exists():
        raise NewAppError(f"{dest} already exists")
    if not dest.parent.is_dir():
        raise NewAppError(f"{dest.parent} does not exist")
    if not (template_dir() / "package.json").is_file():
        raise NewAppError(f"the starter template is missing ({template_dir()})")
    seed = {**seed, "name": seed.get("name") or name}
    generated = await kit.generate(seed)
    notes = [
        f"font {n['from']} replaced by {n['to']}: {n['why']}"
        for n in generated.get("notes") or []
        if n.get("kind") == "font_replaced"
    ]

    with_repo = new_app_github.wanted(github)
    shutil.copytree(template_dir(), dest, ignore=shutil.ignore_patterns(*_SKIP))
    try:
        values = {"APP_NAME": name, "APP_SLUG": slug, "ITEM": item}
        for file in dest.rglob("*"):
            if file.is_file() and file.suffix in _TEXT_SUFFIXES:
                text = file.read_text(encoding="utf-8")
                if "__" in text:
                    file.write_text(_fill(text, values), encoding="utf-8")
        packages = font_packages(generated["seed"])
        why_no_fonts = await add_fonts(dest, packages)
        css = fonts_css([] if why_no_fonts else packages)
        if why_no_fonts:
            css += "/* Fonts not added (offline?): the system fallbacks in theme.css are used. */\n"
            notes.append(why_no_fonts)
        write_files(dest, kit_files(generated, css))
        write_files(dest, house_rules.repo_files(house_rules.current(), name))
        # The code standards every agent and reviewer reads (services/dev/quality/standards.py).
        write_files(dest, {quality_standards.FILENAME: quality_standards.template(name)})
        if with_repo:
            new_app_github.write_ci(dest)
        await _commit(dest, name)
    except Exception:
        shutil.rmtree(dest, ignore_errors=True)
        raise

    git_url = (
        await new_app_github.publish(dest, slug, description or name, _run, notes)
        if with_repo
        else None
    )

    project = None
    if register:
        try:
            project = await get_project_registry().register(
                tenant_id, registration(name, dest, description, git_url), approved_by=approved_by
            )
        except Exception as exc:
            # The folder stays (it is a valid app); only the registration failed.
            notes.append(f"the app was created but not registered: {exc}")
            logger.warning("new app %s: registration failed", dest, exc_info=True)
    return Created(dest, project, generated, "" if why_no_fonts else ", ".join(packages), notes)

"""Design grounding for a UI task: the project's tokens, components and a sibling page.

race-app docs/research/2026-12-01-ui-design-capability, wave 1 item 3. The
twin of services/dev/test_target.py (#499): that one stopped tests written
against code the model never read; this one stops UI written against a design
the model never saw (invented components, raw hex colours, a layout unlike
the pages around it).

For a task :func:`is_ui_task` recognises, :func:`build_context` returns, from
the task's own worktree and the project's registry ``design_system`` field:

* the design system and its CLI, with the rule "the design system wins";
* the token *names* in the project's tokens file (never their values: the
  agent must use the names);
* the components the target file imports (design-system ones marked), with
  their catalogue entries when the project keeps a catalogue file;
* one sibling page from the target's folder, as the style example.

The dispatcher appends it to the instruction (drivers/dispatcher.py, Step 4a)
within the same budget as the test-target block. Everything comes from the
project's own files and registry, never from memories, so it is the same for
every driver (privacy rules unchanged). Best-effort: what is missing is left out.

``design_system`` (registry; every key optional)::

    {"kind": "astryx", "package": "@astryxdesign/core",
     "tokens_path": "apps/web/src/themes/race-orca/raceOrcaTheme.ts",
     "catalogue_path": "docs/components.md",
     "cli": "bun run astryx", "ui_root": "apps/web/src",
     "app_root": "apps/web", "frame_path": "apps/web/src/mockups/MockupFrame.tsx",
     "tokens_json": "src/design/tokens.json"}
"""

from __future__ import annotations

import logging
import os
import re
from pathlib import Path
from typing import Any

from life_graph.services.dev.test_target import is_test_task

logger = logging.getLogger(__name__)

MAX_CONTEXT_CHARS = 6000
MIN_USEFUL_CHARS = 500
_MAX_TOKENS = 80
_MAX_TOKEN_CHARS = 1600
_MAX_COMPONENTS = 20
_MAX_CATALOGUE_LINES = 3
_MAX_SIBLING_CHARS = 1800
_MAX_FILE_BYTES = 300_000
_MAX_WALK_FILES = 6000
KINDS = ("astryx", "shadcn", "storybook", "tokens", "none")
UI_SUFFIXES = (".tsx", ".jsx", ".vue", ".svelte", ".astro")
STYLE_SUFFIXES = (".css", ".scss", ".sass", ".less")
_SKIP_DIRS = frozenset({"node_modules", ".git", "dist", "build", ".next", "coverage", ".venv"})

# A UI task names something a person sees. Word-bounded, case-insensitive,
# on the first lines only (the title and its first sentence).
_UI_WORDS = re.compile(
    r"\b(ui|ux|screen|layout|button|buttons|card|cards|modal|dialog|popover|tooltip|banner|"
    r"toast|theme|dark mode|light mode|css|styles?|styling|component|components|mobile|phone|"
    r"responsive|tap target|spacing|padding|margin|colou?rs?|font|icon|icons|toolbar|sidebar|"
    r"navbar|nav bar|bottom nav|tab bar|tabs?|form|input|a11y|accessibility|contrast|"
    r"page|view|panel|slider|badge|chip|empty state|header|footer)\b",
    re.IGNORECASE,
)
# Unmistakably not UI even with a UI word ("API page size", "page through results").
_NOT_UI = re.compile(r"\b(paginat\w*|api page|page size|endpoint|migration|sql)\b", re.IGNORECASE)
_PATH = re.compile(r"(?<![\w/.-])((?:[\w.@-]+/)*[\w.-]+\.(?:tsx|jsx|vue|svelte|astro|css|scss))\b")
_COMPONENT = re.compile(r"`([A-Z][A-Za-z0-9]+)`|\b([A-Z][a-z0-9]+(?:[A-Z][a-z0-9]+)+)\b")
_IMPORT = re.compile(
    r"^\s*import\s+(type\s+)?(?:(\w+)\s*,?\s*)?(?:\{([^}]*)\})?\s*from\s+[\"']([^\"']+)[\"']",
    re.MULTILINE,
)
_CSS_VAR = re.compile(r"--[a-zA-Z][\w-]*")


def _head(text: str | None, lines: int = 3) -> str:
    return "\n".join((text or "").strip().splitlines()[:lines])


def is_ui_task(instruction: str | None) -> bool:
    """Whether the task changes something a person sees: its first lines name a
    UI file, or use a UI word without being plainly backend work. A test-writing
    task is not a UI task (services/dev/test_target.py serves it)."""
    head = _head(instruction)
    if not head or is_test_task(instruction):
        return False
    if any(p.lower().endswith(UI_SUFFIXES + STYLE_SUFFIXES) for p in _PATH.findall(head)):
        return True
    return bool(_UI_WORDS.search(head)) and not _NOT_UI.search(head)


def clean_design_system(raw: Any) -> dict[str, str] | None:
    """The registry value, checked; None when unset or ``kind: none``.

    Raises:
        ValueError: a malformed value (the registry API refuses it).
    """
    if raw in (None, "", {}):
        return None
    if not isinstance(raw, dict):
        raise ValueError("design_system must be an object")
    allowed = {
        "kind", "package", "tokens_path", "catalogue_path", "cli", "ui_root",
        # Mockup-first (services/dev/ui_mockup.py): the folder holding the app's
        # package.json, and the component a mockup page wraps itself in to get
        # the app's theme (its stylesheets and theme attributes).
        "app_root", "frame_path",
        # A design kit's DTCG token file (services/design/contrast.py token_contrast).
        "tokens_json",
    }  # fmt: skip
    extra = set(raw) - allowed
    if extra:
        raise ValueError(f"design_system has unknown keys: {', '.join(sorted(extra))}")
    out: dict[str, str] = {}
    for key in allowed:
        value = raw.get(key)
        if value in (None, ""):
            continue
        if not isinstance(value, str) or len(value) > 300 or "\x00" in value or "\n" in value:
            raise ValueError(f"design_system.{key} must be one line of at most 300 characters")
        is_path = key.endswith(("_path", "_root")) or key == "tokens_json"
        if is_path and (value.startswith(("/", "~")) or ".." in value):
            raise ValueError(f"design_system.{key} must be a path inside the project")
        out[key] = value
    kind = out.get("kind", "tokens")
    if kind not in KINDS:
        raise ValueError(f"design_system.kind is one of {', '.join(KINDS)}")
    out["kind"] = kind
    return None if kind == "none" else out


def _inside(root: Path, path: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
    except (OSError, ValueError):
        return False
    return True


def _read(root: Path, rel: str) -> str | None:
    path = root / rel
    if not _inside(root, path):
        return None
    try:
        if not path.is_file() or path.stat().st_size > _MAX_FILE_BYTES:
            return None
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def _clip(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return text[:limit].rsplit("\n", 1)[0] + "\n// ... (truncated)"


def _ui_files(root: Path, under: str | None) -> list[str]:
    base = root / under if under else root
    if not _inside(root, base) or not base.is_dir():
        return []
    out: list[str] = []
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = sorted(d for d in dirnames if d not in _SKIP_DIRS and not d.startswith("."))
        for name in sorted(filenames):
            if name.endswith(UI_SUFFIXES) and ".test." not in name and ".stories." not in name:
                out.append((Path(dirpath) / name).relative_to(root).as_posix())
                if len(out) >= _MAX_WALK_FILES:
                    return out
    return out


def find_target(root: Path, instruction: str, ui_root: str | None = None) -> str | None:
    """The UI file the task is about: a path it names, else a component it names
    (``InboxCard`` -> ``.../InboxCard.tsx``) when exactly one file matches."""
    text = instruction or ""
    for raw in _PATH.findall(text):
        clean = raw.strip("`'\"").removeprefix("./")
        if not clean.endswith(UI_SUFFIXES):
            continue
        if _read(root, clean) is not None:
            return clean
        matches = [f for f in _ui_files(root, ui_root) if f.endswith("/" + clean)]
        if len(matches) == 1:
            return matches[0]
    names = [a or b for a, b in _COMPONENT.findall(_head(text, 5))]
    if not names:
        return None
    files = _ui_files(root, ui_root)
    for name in names:
        hits = [f for f in files if Path(f).stem == name]
        if len(hits) == 1:
            return hits[0]
    return None


def token_names(text: str, limit: int = _MAX_TOKENS) -> list[str]:
    """CSS custom-property names in a tokens file (CSS, TS or JSON), in order."""
    return list(dict.fromkeys(_CSS_VAR.findall(text)))[:limit]


def imports(text: str) -> list[tuple[str, str]]:
    """``(Name, module)`` for each capitalised name a file imports (its components)."""
    out: list[tuple[str, str]] = []
    for type_only, default, named, module in _IMPORT.findall(text):
        if type_only:
            continue  # types are not components
        names = [default] if default else []
        for part in (named or "").split(","):
            part = part.strip()
            name = part.split(" as ")[-1].strip()
            if name and not part.startswith("type "):
                names.append(name)
        out += [(n, module) for n in names if n[:1].isupper() and not n.isupper()]
    return list(dict.fromkeys(out))[:_MAX_COMPONENTS]


def _catalogue_lines(text: str, name: str) -> list[str]:
    pat = re.compile(rf"\b{re.escape(name)}\b")
    return [ln.strip() for ln in text.splitlines() if pat.search(ln)][:_MAX_CATALOGUE_LINES]


def sibling_page(
    root: Path, target: str | None, ui_root: str | None, package: str | None
) -> str | None:
    """One other UI file next to the target (preferring one that uses the design
    system's package), else one under ui_root that does."""
    candidates: list[str] = []
    if target:
        folder = (root / target).parent
        if _inside(root, folder) and folder.is_dir():
            candidates = sorted(
                p.relative_to(root).as_posix()
                for p in folder.iterdir()
                if p.is_file()
                and p.suffix in UI_SUFFIXES
                and ".test." not in p.name
                and p.relative_to(root).as_posix() != target
            )
    if not candidates:
        candidates = [f for f in _ui_files(root, ui_root) if f != target][:200]
    if package:
        using = [c for c in candidates if package in (_read(root, c) or "")]
        if using:
            return using[0]
    return candidates[0] if candidates else None


def build_context(
    root: Path, instruction: str, design_system: Any, budget: int = MAX_CONTEXT_CHARS
) -> str:
    """The UI-target block for *instruction* in the worktree *root*; "" when it
    is not a UI task, the project declares no design system, or *budget* is too small."""
    budget = min(budget, MAX_CONTEXT_CHARS)
    if budget < MIN_USEFUL_CHARS or not is_ui_task(instruction):
        return ""
    try:
        ds = clean_design_system(design_system)
    except ValueError:
        return ""
    if ds is None:
        return ""
    kind, package, ui_root = ds["kind"], ds.get("package"), ds.get("ui_root")
    lines = [
        f"Design system: {kind}"
        + (f" (components from {package})" if package else "")
        + ". Build with its components and the project's tokens; never hard-code colours, "
        "sizes or fonts. If the design system conflicts with other instructions, follow the "
        "design system.",
    ]
    if ds.get("cli"):
        lines.append(
            f"Its CLI: `{ds['cli']}` (e.g. `{ds['cli']} component <Name> --dense` for a "
            "component's props) - look a component up before using it."
        )
    tokens_text = _read(root, ds["tokens_path"]) if ds.get("tokens_path") else None
    if tokens_text:
        names = token_names(tokens_text)
        if names:
            lines.append(
                _clip(
                    f"Tokens ({ds['tokens_path']}; use these names, e.g. var({names[0]})): "
                    + ", ".join(names),
                    _MAX_TOKEN_CHARS,
                )
            )
    target = find_target(root, instruction, ui_root)
    if target:
        lines.append(f"Target: {target}")
        used = imports(_read(root, target) or "")
        if used:
            catalogue = _read(root, ds["catalogue_path"]) if ds.get("catalogue_path") else None
            block = ["Components it uses (keep using these; do not invent new ones):"]
            for name, module in used:
                mark = " [design system]" if package and module.startswith(package) else ""
                block.append(f"- {name} from {module}{mark}")
                for ln in _catalogue_lines(catalogue, name) if catalogue and mark else []:
                    block.append(f"    {ln[:200]}")
            lines.append("\n".join(block))
    head = "\n".join(lines)
    room = budget - len(head) - 120
    sibling = sibling_page(root, target, ui_root, package)
    if sibling and room > 400:
        body = _read(root, sibling) or ""
        if body.strip():
            lang = Path(sibling).suffix.lstrip(".")
            head += (
                f"\nStyle example (a sibling page, {sibling}):\n"
                f"```{lang}\n{_clip(body, min(_MAX_SIBLING_CHARS, room))}\n```"
            )
    return head[:budget]

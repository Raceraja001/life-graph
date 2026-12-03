"""The owner's house rules: universal UI rules attached to every new app, versioned.

race-app docs/research/2026-12-03-new-app-design-decision.md, wave 1 item 2. One
text (``house_rules.md`` next to this module, its front matter carries the
version) reaches every driver:

* **in the app's repository**, written when the app is created (services/design/new_app.py):
  ``AGENTS.md`` (Codex, OpenCode, and the local driver, which pastes it into its system
  prompt), ``GEMINI.md`` (Gemini CLI), ``CLAUDE.md`` (imports AGENTS.md) and
  ``.claude/skills/house-rules/SKILL.md`` (a Claude Code project skill);
* **in the dispatch**, for any UI task of a project whose registry has ``house_rules``
  (drivers/dispatcher.py step 4a): the rules of the version the registry names, so an
  agent that edits the repository's copy still gets the owner's;
* **in Claude's skill directory**: the same text staged read-only at
  ``$CLAUDE_CONFIG_DIR/skills/house-rules`` next to the catalog skills (services/skills/mount.py).

Model-neutral: plain rules, no tool a model must have. Changing the rules means a new
version here; a project names the version it follows.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

_FILE = Path(__file__).with_name("house_rules.md")
_FRONT = re.compile(r"\A---\nversion: (\d+)\n---\n", re.MULTILINE)
SKILL_NAME = "house-rules"
SKILL_DESCRIPTION = (
    "The owner's house rules for every screen of this app: phone first, 44px tap targets, AA contrast, "
    "label in name, empty/loading/error states, decisions one tap away, plain words, mockup first for "
    "large changes, run ui-check before finishing. Use for ANY UI change."
)


@dataclass(frozen=True)
class HouseRules:
    """One version of the rules: its number and its Markdown text (no front matter)."""

    version: str
    text: str


@lru_cache(maxsize=1)
def current() -> HouseRules:
    raw = _FILE.read_text(encoding="utf-8")
    m = _FRONT.match(raw)
    if not m:
        raise RuntimeError(f"{_FILE} has no version front matter")
    return HouseRules(m.group(1), raw[m.end() :].strip())


def for_project(value: Any) -> HouseRules | None:
    """The rules a project's registry ``house_rules`` value names, or None when unset.

    Only the current version is shipped; a project naming an older one gets the
    current text (the rules only ever tighten), never nothing.
    """
    if value in (None, "", False):
        return None
    return current()


def clean(value: Any) -> str | None:
    """The registry value, checked: a version number as text (``"1"``), or None to clear.

    Raises:
        ValueError: not a version that exists.
    """
    if value in (None, "", False):
        return None
    text = str(value).strip()
    if text == "latest" or value is True:
        return current().version
    if not text.isdigit() or int(text) < 1 or int(text) > int(current().version):
        raise ValueError(f"house_rules is a version from 1 to {current().version}")
    return text


def instruction_block(rules: HouseRules) -> str:
    """The dispatch's block for a UI task."""
    return (
        f"--- HOUSE RULES (v{rules.version}; the owner's rules for every screen) ---\n{rules.text}"
    )


def skill_md(rules: HouseRules) -> str:
    """The Claude skill (``.claude/skills/house-rules/SKILL.md`` and the staged copy)."""
    return (
        f"---\nname: {SKILL_NAME}\ndescription: {SKILL_DESCRIPTION}\n---\n\n"
        f"# House rules (v{rules.version})\n\n{rules.text}\n"
    )


def agents_md(rules: HouseRules, app_name: str, extra: str = "") -> str:
    """``AGENTS.md`` for a new app: what it is, how to work in it, and the house rules."""
    parts = [
        f"# {app_name}\n",
        "Instructions for any coding agent working in this repository (Codex, Gemini, Claude, OpenCode, local "
        "models): the same rules for every model.\n",
        "## Design\n",
        "- The look comes from the design kit: read `DESIGN.md` (intent and tokens) and "
        "`.claude/skills/design-kit/SKILL.md` (the rules as a checklist) before any UI change.",
        "- Use only the kit's tokens (Tailwind classes such as `bg-primary`, `text-muted-foreground`) and the "
        "components in `src/components/ui`. Never write a colour literal or a Tailwind palette class.",
        "- `src/design/` is generated from the seed in `src/design/tokens.json`: never edit it by hand.\n",
        "## Commands\n",
        "- `npm ci` installs; `npm run dev` serves on http://127.0.0.1:5173; `npm run build` builds.",
        "- `npm run check`: types plus the colour lint. Run it before you finish.\n",
    ]
    if extra.strip():
        parts.append(extra.strip() + "\n")
    parts.append(f"## House rules (v{rules.version})\n\n{rules.text}\n")
    return "\n".join(parts)


def gemini_md(rules: HouseRules, app_name: str) -> str:
    """``GEMINI.md``: Gemini CLI reads this file by name; it carries the same text as AGENTS.md."""
    return agents_md(rules, app_name)


def claude_md() -> str:
    """``CLAUDE.md``: Claude Code imports AGENTS.md (``@`` import), so there is one text to keep."""
    return (
        "# CLAUDE.md\n\n@AGENTS.md\n\nThe design kit is also a project skill (`.claude/skills/design-kit`), and the "
        "house rules are `.claude/skills/house-rules`.\n"
    )


def repo_files(rules: HouseRules, app_name: str) -> dict[str, str]:
    """Every file the house rules are written to in a new app's repository."""
    return {
        "AGENTS.md": agents_md(rules, app_name),
        "GEMINI.md": gemini_md(rules, app_name),
        "CLAUDE.md": claude_md(),
        f".claude/skills/{SKILL_NAME}/SKILL.md": skill_md(rules),
    }

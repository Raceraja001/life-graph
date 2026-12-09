"""The v2 library: the owner's research on agent tools, as reference data.

Gathered in race-app (``docs/v2/content``) and copied here by
``scripts/import_v2_library.py`` into ``v2-library.json`` next to this file.
It is public tool information, not personal data, so it is a versioned file
rather than a table: a re-import is a reviewed commit.

What the watchers use it for (docs/specs/research-and-tech-watch.md):

* the tech watch names a finding's tool when the library knows it
  (``find_tool``), so news about a known tool reads as a change and an
  unknown tool as "new, not yet looked at";
* the feature-watch assessor compares findings with the library's features
  as well as with what Life Graph does (``features_brief``);
* the tool watch (``watchers/tool_watch_watcher.py``) checks the GitHub
  facts of every tool that has a repository, starting from the library's
  last facts.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

LIBRARY_FILE = Path(__file__).resolve().parent / "v2-library.json"

# Single words that are also ordinary English: matched only through the tool's
# repository or website, never in running text ("a forge for agents").
_AMBIGUOUS = frozenset(
    {
        "ante",
        "axe",
        "conductor",
        "emergent",
        "forge",
        "hippo",
        "linger",
        "pi",
        "rocket",
        "sphinx",
        "whiteboard",
        "zed",
    }
)
# Short forms pages use that are not in the tool's name.
_EXTRA_ALIASES: dict[str, tuple[str, ...]] = {
    "vs-code": ("VS Code",),
    "t3-code": ("T3Code",),
    # The apps are better known by the product's name than the library's.
    "chatgpt-app": ("ChatGPT", "Codex"),
    "claude-desktop": ("Claude",),
}
# Hosts that many tools share: a link there says nothing about which tool.
_SHARED_HOSTS = frozenset(
    {"github.com", "www.github.com", "gitlab.com", "huggingface.co", "arxiv.org", "x.com"}
)


@dataclass(frozen=True)
class Tool:
    """One tool of the library (a row of race-app ``content/tools/*.json``)."""

    id: str
    name: str
    type: str | None
    url: str | None
    repo: str | None
    licence: str | None
    open: str | None
    different: str | None
    weak: str | None
    features: tuple[str, ...] = ()
    deep_card: bool = False
    facts: dict[str, Any] | None = None

    @property
    def short_name(self) -> str:
        """The name without its note in brackets: "Cursor (now Grok Build)" -> "Cursor"."""
        return self.name.split(" (")[0].strip() or self.name


@dataclass(frozen=True, eq=False)  # hashed by identity: cached per loaded library
class Library:
    """The whole library, read once per process."""

    tools: tuple[Tool, ...]
    features: tuple[dict[str, Any], ...]
    debates: tuple[dict[str, Any], ...]
    best: tuple[dict[str, Any], ...]
    watched: tuple[dict[str, Any], ...]
    source: dict[str, Any] = field(default_factory=dict)

    @property
    def by_id(self) -> dict[str, Tool]:
        return {t.id: t for t in self.tools}

    @property
    def feature_by_id(self) -> dict[str, dict[str, Any]]:
        return {f["id"]: f for f in self.features}

    def counts(self) -> dict[str, int]:
        return {
            "tools": len(self.tools),
            "with_repo": sum(1 for t in self.tools if t.repo),
            "features": len(self.features),
            "debates": len(self.debates),
            "decided": sum(1 for d in self.debates if d.get("decision")),
        }


def _tool(row: dict[str, Any]) -> Tool:
    return Tool(
        id=row["id"],
        name=row["name"],
        type=row.get("type"),
        url=row.get("url"),
        repo=row.get("repo"),
        licence=row.get("licence"),
        open=row.get("open"),
        different=row.get("different"),
        weak=row.get("weak"),
        features=tuple(row.get("features") or ()),
        deep_card=bool(row.get("deep_card")),
        facts=row.get("facts"),
    )


def parse(data: dict[str, Any]) -> Library:
    """A library from the imported file's JSON."""
    return Library(
        tools=tuple(_tool(t) for t in data.get("tools", [])),
        features=tuple(data.get("features", [])),
        debates=tuple(data.get("debates", [])),
        best=tuple(data.get("best", [])),
        watched=tuple(data.get("watched", [])),
        source=dict(data.get("source") or {}),
    )


@lru_cache(maxsize=1)
def load() -> Library:
    """The imported library; an empty one when the file is missing or broken,
    so a watcher without it behaves as before."""
    try:
        return parse(json.loads(LIBRARY_FILE.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError):
        return Library(tools=(), features=(), debates=(), best=(), watched=())


# ── Naming a tool in a finding ───────────────────────────────


def _aliases(tool: Tool) -> list[tuple[str, bool]]:
    """Ways a page names *tool*: (alias, match case-sensitively).

    Only the tool's own name, its new name ("Cursor (now Grok Build)"), a few
    common short forms, and the full ``owner/repo``. A repository's bare name
    is left out: many are ordinary words ("router", "hindsight")."""
    names = [tool.short_name, *_EXTRA_ALIASES.get(tool.id, ())]
    renamed = re.search(r"\(now ([^)]+)\)", tool.name)
    if renamed:
        names.append(renamed.group(1).strip())
    if tool.repo:
        names.append(tool.repo)
    out: list[tuple[str, bool]] = []
    for name in dict.fromkeys(names):
        if name.lower() in _AMBIGUOUS or len(name) < 3:
            continue
        # Written as it is unless it is distinctive in any case: a digit, a dot
        # or slash, or capitals inside a word ("OpenCode", "n8n", "vLLM", "VS
        # Code"). "Orca", "Total Recall" and "nanobot" keep their exact spelling:
        # in other spellings they are often ordinary words.
        distinctive = re.search(r"[0-9./]|[a-z][A-Z]|[A-Z]{2}", name) is not None
        out.append((name, not distinctive))
    return out


@lru_cache(maxsize=4)
def _patterns(library: Library) -> list[tuple[re.Pattern[str], Tool, int]]:
    pats = []
    for tool in library.tools:
        for alias, exact in _aliases(tool):
            if exact:  # as written, hyphen and all: "agent-memory" is not "agent memory"
                words, flags = re.escape(alias), 0
            else:  # "Claude-Code", "claude code" and "Claude Code" are one name
                words = r"[\s\-]+".join(re.escape(w) for w in re.split(r"[\s\-]+", alias))
                flags = re.IGNORECASE
            pats.append((re.compile(rf"(?<![\w/.-]){words}(?![\w-])", flags), tool, len(alias)))
    pats.sort(key=lambda p: -p[2])  # the longest name wins: "Claude Code" over "Claude"
    return pats


def _tool_in_text(text: str, library: Library) -> list[Tool]:
    found: list[Tool] = []
    for pattern, tool, _ in _patterns(library):
        if tool not in found and pattern.search(text):
            found.append(tool)
    return found


def _tool_by_url(url: str, library: Library) -> Tool | None:
    parsed = urlparse(url or "")
    host = (parsed.hostname or "").lower()
    path = parsed.path.strip("/").lower()
    for tool in library.tools:
        if (
            tool.repo
            and host.endswith("github.com")
            and path.split("/")[:2] == tool.repo.lower().split("/")
        ):
            return tool
    for tool in library.tools:
        own = (urlparse(tool.url or "").hostname or "").lower()
        if own and own not in _SHARED_HOSTS and (host == own or host.endswith("." + own)):
            return tool
    return None


def find_tool(
    title: str, summary: str = "", source_url: str = "", library: Library | None = None
) -> Tool | None:
    """The library tool a finding is about, or None for a tool not looked at yet.

    In order: the title names it (the longest name first); the source is its
    repository or website; the summary names exactly one tool. Matching is in
    code, not a model, so the same finding always gets the same answer."""
    library = library or load()
    if not library.tools:
        return None
    in_title = _tool_in_text(title or "", library)
    if in_title:
        return in_title[0]
    by_url = _tool_by_url(source_url, library)
    if by_url:
        return by_url
    in_summary = _tool_in_text(summary or "", library)
    return in_summary[0] if len(in_summary) == 1 else None


# ── Text for the feature-watch assessor ──────────────────────


def features_brief(library: Library | None = None) -> str:
    """The library's features, one line each, for the assessor's brief.

    ``ours`` says how far Life Graph and the v2 work have it, from the owner's
    library: works / partly / no / not tested / pretends."""
    library = library or load()
    if not library.features:
        return ""
    lines = [
        f"- {f['id']}: {f['name']} — {f.get('what') or ''} (ours: {f.get('ours') or 'unknown'})"
        for f in library.features
    ]
    return "\n".join(lines)

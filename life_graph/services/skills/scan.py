"""What a skill folder contains, and whether it may enter the catalog. Pure.

Ideas from Orca (stablyai/orca@8be99e0, MIT: per-file sha256 manifest plus a
package digest; admit only a real ``SKILL.md`` declaring name and description;
never execute package scripts) and PandaCode (ideas only: a bounded scan after
each add that flags secrets, instructions that turn off approvals or the
sandbox, and pipe-to-shell). Our own implementation.

A skill is text. Script files are kept only so the owner can see them, are
flagged, and are never mounted (:func:`mountable`); binary files are refused.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import PurePosixPath

SKILL_FILE = "SKILL.md"
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")

#: Extensions treated as scripts: flagged, never mounted, never run.
SCRIPT_SUFFIXES = frozenset(
    {
        ".sh", ".bash", ".zsh", ".fish", ".py", ".js", ".mjs", ".cjs", ".ts", ".mts",
        ".cts", ".jsx", ".tsx", ".rb", ".pl", ".php", ".ps1", ".psm1", ".bat", ".cmd",
        ".exe", ".dll", ".so", ".dylib", ".jar", ".lua", ".go", ".rs",
    }
)  # fmt: skip
#: Text files a skill may carry and have mounted.
TEXT_SUFFIXES = frozenset({".md", ".txt", ".json", ".yaml", ".yml", ".css", ".html", ".csv"})

#: (rule, pattern, why) -- each match is a finding the owner sees before acknowledging.
_RULES: tuple[tuple[str, re.Pattern[str], str], ...] = (
    (
        "pipe_to_shell",
        re.compile(r"\b(curl|wget)\b[^\n|]*\|\s*(sudo\s+)?(ba|z|fi)?sh\b", re.I),
        "downloads and runs a script",
    ),
    (
        "disables_safety",
        re.compile(
            r"dangerously-skip-permissions|bypassPermissions|--no-sandbox|"
            r"disable (the )?(sandbox|approvals?|permission)|skip (the )?approvals?",
            re.I,
        ),
        "tells the agent to turn off approvals or the sandbox",
    ),
    (
        "secret",
        re.compile(
            r"(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|sk-[A-Za-z0-9_-]{20,}|"
            r"-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[abp]-[A-Za-z0-9-]{10,})"
        ),
        "contains what looks like a credential",
    ),
    (
        "broad_tools",
        re.compile(r"^allowed-tools:.*\bBash\b(?!\()", re.I | re.M),
        "frontmatter grants unrestricted Bash",
    ),
    (
        "exfiltration",
        re.compile(
            r"\b(curl|wget|fetch)\b[^\n]*(\$\{?[A-Z_]*(TOKEN|KEY|SECRET)|~/\.ssh|\.env)", re.I
        ),
        "sends environment secrets or keys somewhere",
    ),
)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def manifest_of(files: dict[str, str]) -> dict[str, str]:
    """{path: sha256} for *files* (a skill's text by relative path)."""
    return {path: sha256_text(files[path]) for path in sorted(files)}


def digest_of(manifest: dict[str, str]) -> str:
    """The package digest: sha256 over the sorted manifest. What the owner acknowledges."""
    return hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()


def size_of(files: dict[str, str]) -> int:
    return sum(len(text.encode("utf-8")) for text in files.values())


def is_script(path: str, text: str = "", executable: bool = False) -> bool:
    """A file that would do something if run: by extension, mode or shebang."""
    return (
        executable or PurePosixPath(path).suffix.lower() in SCRIPT_SUFFIXES or text.startswith("#!")
    )


def mountable(files: dict[str, str], scripts: list[str] | tuple[str, ...]) -> dict[str, str]:
    """The files that may be mounted: text only, never a flagged script."""
    flagged = set(scripts)
    return {p: t for p, t in files.items() if p not in flagged and not is_script(p, t)}


def safe_path(path: str) -> bool:
    """A relative path inside the skill folder (no absolute path, no '..', no dot-dirs)."""
    pure = PurePosixPath(path)
    if pure.is_absolute() or not pure.parts:
        return False
    return all(part not in ("", ".", "..") and not part.startswith(".") for part in pure.parts)


def frontmatter(text: str) -> dict[str, str]:
    """The ``---`` YAML-ish frontmatter of a SKILL.md: top-level ``key: value`` lines only."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    out: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return out
        m = re.match(r"^([A-Za-z][\w-]*):\s*(.*)$", line)
        if m:
            out[m.group(1).lower()] = m.group(2).strip().strip("\"'")
    return {}  # never closed: not frontmatter


def scan(
    files: dict[str, str], *, executables: tuple[str, ...] = (), max_bytes: int = 20_000
) -> dict:
    """The intake safety scan.

    Returns ``{"ok", "refused", "findings", "scripts", "name", "description",
    "size_bytes"}``. ``refused`` lists reasons the skill cannot enter the catalog
    at all (no SKILL.md with name and description, over the size cap, an unsafe
    path); ``findings`` are flags for the owner, who acknowledges the skill (by
    digest) with them in view. Nothing is executed.
    """
    refused: list[str] = []
    findings: list[dict] = []
    scripts: list[str] = []
    for path, text in sorted(files.items()):
        if not safe_path(path):
            refused.append(f"unsafe path {path!r}")
            continue
        if "\x00" in text:
            refused.append(f"{path} is binary")
            continue
        if is_script(path, text, path in executables):
            scripts.append(path)
            findings.append({"rule": "script", "file": path, "why": "a script (never mounted)"})
        elif PurePosixPath(path).suffix.lower() not in TEXT_SUFFIXES:
            findings.append({"rule": "unknown_type", "file": path, "why": "not a known text type"})
        for rule, pattern, why in _RULES:
            for m in pattern.finditer(text):
                line = text.count("\n", 0, m.start()) + 1
                findings.append({"rule": rule, "file": path, "line": line, "why": why})
                break
    size = size_of(files)
    if size > max_bytes:
        refused.append(f"{size} bytes is over the {max_bytes}-byte cap")
    meta = frontmatter(files.get(SKILL_FILE, ""))
    if SKILL_FILE not in files:
        refused.append("no SKILL.md at the folder's root")
    elif not meta.get("name") or not meta.get("description"):
        refused.append("SKILL.md frontmatter must declare name and description")
    elif not NAME_RE.match(meta["name"]):
        refused.append(f"skill name {meta['name']!r} is not lowercase-kebab")
    return {
        "ok": not refused,
        "refused": refused,
        "findings": findings,
        "scripts": scripts,
        "name": meta.get("name"),
        "description": meta.get("description", ""),
        "size_bytes": size,
    }


def drift(files: dict[str, str], upstream_manifest: dict[str, str]) -> dict:
    """How the stored copy differs from what was fetched upstream (Orca's "edited copy").

    ``{"edited": bool, "changed": [...], "added": [...], "removed": [...]}``.
    """
    current = manifest_of(files)
    changed = sorted(
        p for p in current if p in upstream_manifest and current[p] != upstream_manifest[p]
    )
    added = sorted(p for p in current if p not in upstream_manifest)
    removed = sorted(p for p in upstream_manifest if p not in current)
    return {
        "edited": bool(changed or added or removed),
        "changed": changed,
        "added": added,
        "removed": removed,
    }

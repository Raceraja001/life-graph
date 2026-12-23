"""Projects the owner made hands-free: work that passes everything lands without them.

docs/specs/hands-free-projects.md (owner, 2026-12-24). Such a project opens and
merges its pull requests, clash fixes included, without waiting for earned trust.
Only the trust record is dropped: change_policy.auto_gate still asks for the proof
checks, the size limit, the protected paths, a reviewer without objection and the
owner's autonomy policy (pause switch, daily cap). In exchange :func:`reasons`
sends a change to the owner that trust would otherwise vouch for: one that touches
passwords or keys, or deletes something.

The list is a machine setting with project ids, not a project setting: nothing an
agent can reach over the API or in a repository can add a project to it.
"""

from __future__ import annotations

import re
from typing import Any

from life_graph.config import settings

_SECRET = (
    r"passw(?:or)?d|passphrase|passcode|secret|credential|api[_-]?key|private[_-]?key"
    r"|(?:access|auth|bearer|refresh|session)[_-]?token"
)
_SECRET_LINE = re.compile(_SECRET, re.IGNORECASE)
_SECRET_PATH = re.compile(rf"{_SECRET}|token|login|auth(?!or)|\.(?:pem|key)$", re.IGNORECASE)
_DELETES = re.compile(
    r"\b(?:drop\s+(?:table|column|database|schema|index|view)|delete\s+from|truncate)\b"
    r"|\brmtree\b|\bos\.(?:remove|unlink|rmdir|removedirs)\b"
    r"|\.(?:unlink|rmdir|delete|delete_many|delete_one|drop|drop_all|truncate)\s*\("
    r"|\brm\s+-|\bunlink(?:Sync)?\s*\(",
    re.IGNORECASE,
)


def on(project_id: Any) -> bool:
    """Whether the owner made this project hands-free."""
    listed = {p.strip().lower() for p in settings.driver_hands_free_projects.split(",")} - {""}
    return bool(project_id) and str(project_id).lower() in listed


def _changed(diff: str) -> list[str]:
    """The added and removed lines, with their sign and without the file headers."""
    out, inside = [], False
    for line in diff.splitlines():
        if line.startswith("diff --git "):
            inside = False
        elif line.startswith("@@"):
            inside = True
        elif inside and line[:1] in ("+", "-"):
            out.append(line)
    return out


def reasons(payload: dict[str, Any], files: list[str], diff: str) -> list[str]:
    """Why the owner looks at this change although its project is hands-free. Pure."""
    if not diff.strip():
        return ["the landed diff could not be read"]
    out = []
    changed = _changed(diff)
    if any(_SECRET_PATH.search(f) for f in files) or any(
        _SECRET_LINE.search(line) for line in changed
    ):
        out.append("touches passwords, keys or sign-in")
    if re.search(r"^deleted file mode ", diff, re.MULTILINE):
        out.append("deletes a file")
    if any(line[0] == "+" and _DELETES.search(line) for line in changed):
        out.append("adds code that deletes data or files")
    if re.search(r"^(?:Binary files |GIT binary patch|(?:new|new file) mode 1[26]0000)", diff,
                 re.MULTILINE):  # fmt: skip
        out.append("has a file nobody can read as text")
    if (payload.get("continuation") or {}).get("deleted"):
        out.append("one side of the clash had removed a file the other changed")
    return out

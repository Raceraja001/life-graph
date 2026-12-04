"""The per-project ``STANDARDS.md`` (race-app PRODUCT_AUTOMATION_PLAN, layer 2 input).

Each project may keep a ``STANDARDS.md`` at its root: naming, structure, error
handling, logging, tests, comments and commits. The dispatcher sends it with
every task, to every driver (next to the house rules), and the review stages
and panel check the change against it. It is read from the worktree before
the driver runs, so it is the base branch's version, not one the agent wrote.
New apps get :func:`template` (services/design/new_app.py).
"""

from __future__ import annotations

import logging
from pathlib import Path

logger = logging.getLogger(__name__)

FILENAME = "STANDARDS.md"
TEMPLATE = Path(__file__).resolve().parents[3] / "templates" / FILENAME
#: How much of the file goes into a task's instruction / a reviewer's prompt.
INSTRUCTION_CHARS = 6000
REVIEW_CHARS = 3000


def read(workdir: Path | None) -> str:
    """The project's STANDARDS.md, or "" when it has none."""
    if workdir is None:
        return ""
    path = Path(workdir) / FILENAME
    try:
        if not path.is_file() or path.is_symlink():
            return ""
        return path.read_text(encoding="utf-8", errors="replace").strip()
    except OSError:
        logger.warning("Could not read %s", path, exc_info=True)
        return ""


def _clip(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[:limit].rsplit("\n", 1)[0] + "\n[...]"


def instruction_block(text: str) -> str:
    """The block appended to a task's instruction; "" without standards."""
    if not text:
        return ""
    return (
        "--- PROJECT STANDARDS (STANDARDS.md; follow them, reviewers check against them) ---\n"
        + _clip(text, INSTRUCTION_CHARS)
    )


def review_block(text: str) -> str:
    """What a reviewer is told about the standards; "" without standards."""
    if not text:
        return ""
    return (
        "The project's code standards (STANDARDS.md); object when the change clearly "
        "breaks one:\n" + _clip(text, REVIEW_CHARS)
    )


def template(app_name: str) -> str:
    """The template filled in for a new app."""
    return TEMPLATE.read_text(encoding="utf-8").replace("__APP_NAME__", app_name)

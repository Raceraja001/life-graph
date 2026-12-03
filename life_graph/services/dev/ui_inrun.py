"""``ui-check`` in the agent's run: which tasks get it, and what is mounted.

race-app docs/research/2026-12-02-ui-capability-r2, wave 1 item 3. The
``ui_geometry`` verifier measures a UI change after the agent is done; this
gives the agent the same measurements while it works. The CLI itself is
``ui_check/cli.py``; the claude_code driver image (docker/claude-driver)
carries Chromium, Node and ``/usr/local/bin/ui-check``.

Only a UI task (:func:`ui_target.is_ui_task`) of a project with a valid
``ui_recipe``, run by claude_code in the task runtime, gets it. For such a
task :func:`stage` copies the CLI, its two helper modules, ``check.cjs`` and
the registry's recipe (never the worktree's) into a fresh directory under the
driver's staging root, which the runtime mounts read-only at
:data:`TARGET`. Nothing else changes about the container: the browser reaches
loopback only (see check.cjs), the dev server runs the code the agent wrote,
as its tests already do.

Screenshots (``ui-check --shot``) are written to ``.ui-check/`` in the
worktree so the agent can open them; :func:`remove_shots` deletes that folder
after the run, before anything reviews or lands the change.
"""

from __future__ import annotations

import contextlib
import json
import logging
import shutil
import uuid
from pathlib import Path
from typing import Any

from life_graph.config import settings
from life_graph.services.dev import sandbox, ui_recipe, ui_target
from life_graph.services.dev.ui_check import quality

logger = logging.getLogger(__name__)

#: Where the staged directory is mounted in the container (read-only).
TARGET = "/lg-ui-check"
DRIVER = "claude_code"
_CHECK_DIR = Path(__file__).parent / "ui_check"
#: (source, name in the staged directory)
_FILES = (
    (_CHECK_DIR / "cli.py", "cli.py"),
    (_CHECK_DIR / "findings.py", "findings.py"),
    (_CHECK_DIR / "check.cjs", "check.cjs"),
    (_CHECK_DIR / "quality.py", "quality.py"),
    (_CHECK_DIR / "quality.cjs", "quality.cjs"),
    (Path(ui_recipe.__file__), "ui_recipe.py"),
)
SHOT_DIR = ".ui-check"
SHOT_MARK = ".lg-ui-check"

NOTE = (
    "UI check (REQUIRED for this task): after your last UI edit and before you finish, run "
    "`ui-check` in Bash and fix every finding it marks new; say in your summary what it "
    "reported; the change is rejected without it. You can also "
    "run `ui-check` to see measured UI findings while you work -- the same "
    "layout and accessibility checks (overflow, off-screen, tap targets under 44px, clipped "
    "text, axe, console errors) and design-quality rules (type scale, line length and "
    "height, spacing, nested cards, focus visibility, reduced motion...) the ui_geometry "
    "review runs on your change, at 390px and 1440px in dark and light; design notes it "
    "marks report-only do not block the change. `ui-check` checks the routes your changes touch; "
    "`ui-check <route>` checks named ones (`ui-check --list`); `--aria '<selector>'` adds an "
    "ARIA snapshot with boxes (accessible names next to visible text); `--shot` writes phone "
    "screenshots to .ui-check/ for the Read tool (removed before review). Findings marked "
    "known were there before this task: leave them unless the task asks. A call builds and "
    "starts the app, so it can take a few minutes: give the Bash call a 10-minute timeout."
)


#: Claude Code settings for a UI task's run: a Stop hook that sends the agent back
#: once when it tries to finish with a UI change ui-check never saw (ui_check/cli.py
#: stop_gate). Two live runs on 2026-12-02 read the note and skipped the CLI.
STOP_GATE_SETTINGS = json.dumps(
    {
        "hooks": {
            "Stop": [
                {"hooks": [{"type": "command", "command": "/usr/local/bin/ui-check --stop-gate"}]}
            ]
        }
    },
    separators=(",", ":"),
)


def recipe_for(driver: str, instruction: str | None, project_context: Any) -> dict | None:
    """The registry's raw ``ui_recipe`` when this run gets ``ui-check``, else None."""
    if not settings.driver_ui_check_enabled or driver != DRIVER:
        return None
    if settings.driver_claude_sandbox != "task":
        return None
    raw = (project_context or {}).get("ui_recipe") if isinstance(project_context, dict) else None
    recipe, error = ui_recipe.safe_recipe(raw)
    if recipe is None or error:
        return None
    if not ui_target.is_ui_task(instruction):
        return None
    if not isinstance(raw, dict):
        return None
    # The design-quality rules' modes, resolved with the registry's project fields
    # (ui_check/quality.py): the CLI in the container sees only the recipe.
    return {
        **raw,
        "quality": quality.staged(
            raw.get("quality"),
            design_system=project_context.get("design_system"),
            house_rules=project_context.get("house_rules"),
        ),
    }


def stage(raw_recipe: dict) -> Path:
    """A fresh read-only-mountable directory with the CLI and *raw_recipe*.

    Under the driver staging root (a runtime bind root), removed by the caller.
    """
    root = sandbox.driver_creds_root().resolve()
    root.mkdir(parents=True, exist_ok=True)
    dest = root / f"ui-check-{uuid.uuid4().hex[:16]}"
    dest.mkdir(mode=0o755)
    for source, name in _FILES:
        shutil.copyfile(source, dest / name)
        (dest / name).chmod(0o444)
    (dest / "recipe.json").write_text(json.dumps(raw_recipe))
    (dest / "recipe.json").chmod(0o444)
    dest.chmod(0o555)
    return dest


def unstage(dest: Path | None) -> None:
    if dest is None:
        return
    with contextlib.suppress(OSError):
        dest.chmod(0o755)
    shutil.rmtree(dest, ignore_errors=True)


def remove_shots(workdir: Path) -> bool:
    """Delete ``.ui-check/`` from the worktree when ui-check wrote it (its marker is
    there and it is a real directory, not a link). True when something was removed."""
    folder = Path(workdir) / SHOT_DIR
    try:
        if folder.is_symlink() or not folder.is_dir() or not (folder / SHOT_MARK).is_file():
            return False
    except OSError:
        return False
    shutil.rmtree(folder, ignore_errors=True)
    return not folder.exists()

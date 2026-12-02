"""Two project-script verifiers the skills benchmark grades with.

``check_contrast`` runs race-app's ``bun run check:contrast`` (every text /
background token pair at WCAG AA, both schemes) and ``check_label_in_name``
its ``bun run check:label-in-name`` (WCAG 2.5.3 ratchet), in the check-phase
sandbox like ``tests_pass`` (no network, read-only root). Both are static
scans of the worktree, so they run in seconds.

A change that edits the checker itself (its script, config or baseline) fails
the check: a grader the agent can rewrite measures nothing. A project without
the script (or not on the Bun toolchain) is inconclusive, never a pass.
"""

from __future__ import annotations

import json
from pathlib import Path

from life_graph.services.dev import sandbox
from life_graph.services.dev.verifiers import _bun_plan, _changed_files

#: verifier name -> (package.json script, files that make up the checker)
SCRIPTS: dict[str, tuple[str, tuple[str, ...]]] = {
    "check_contrast": (
        "check:contrast",
        ("scripts/check-contrast.ts", "scripts/contrast/", "scripts/contrast.config.json"),
    ),
    "check_label_in_name": (
        "check:label-in-name",
        (
            "scripts/check-label-in-name.ts",
            "scripts/label-in-name/",
            "scripts/label-in-name-baseline.json",
        ),
    ),
}
_TIMEOUT = 180


def _has_script(workdir: Path, script: str) -> bool:
    try:
        pkg = json.loads((Path(workdir) / "package.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(pkg.get("scripts"), dict) and script in pkg["scripts"]


def tampered(changed: list[str], guarded: tuple[str, ...]) -> list[str]:
    """The changed paths that belong to the checker itself."""
    return [
        p for p in changed if any(p == g or (g.endswith("/") and p.startswith(g)) for g in guarded)
    ]


def _relative(workdir: Path, paths: list[Path]) -> list[str]:
    out = []
    for p in paths:
        try:
            out.append(str(Path(p).resolve().relative_to(Path(workdir).resolve())))
        except ValueError:
            out.append(str(p))
    return out


def verifier(name: str):
    """The verifier function for *name* (a key of :data:`SCRIPTS`)."""
    script, guarded = SCRIPTS[name]

    async def run(workdir: Path, ctx: dict) -> tuple[bool | None, dict]:
        if not sandbox.bun_toolchain(ctx):
            return None, {"note": f"{script} runs only for a Bun project"}
        if not _has_script(workdir, script):
            return None, {"note": f"package.json has no {script!r} script"}
        touched = tampered(_relative(workdir, _changed_files(workdir)), guarded)
        if touched:
            return False, {
                "error": f"the change edits the {script} checker itself",
                "files": touched[:10],
            }
        try:
            plan = await _bun_plan(workdir, ctx)
            result = await sandbox.run(["bun", "run", script], workdir, deps=plan, timeout=_TIMEOUT)
        except sandbox.SandboxUnavailableError as exc:
            return None, {"note": str(exc), "sandbox": "docker"}
        return result.returncode == 0, {
            "returncode": result.returncode,
            "output": f"{result.stdout}\n{result.stderr}"[-1200:],
            "sandbox": "docker",
            "command": ["bun", "run", script],
        }

    run.__name__ = f"_verify_{name}"
    return run

"""The ``ui_geometry`` verifier: render a UI change and measure what is wrong.

race-app docs/research/2026-12-01-ui-design-capability, wave 1 item 1. Pixel
diffs caught none of the 16 problems of the 2026-11-30 UI audit (the baselines
had already approved the bad layouts); measuring the rendered geometry caught
most of them. For a change that touches UI files, in a project with a UI
recipe (services/dev/ui_recipe.py), this:

1. starts the project's dev server inside the ``verifier_sandbox_ui_image``
   container, which has no network: the browser in the same container reaches
   the server over loopback, and nothing else;
2. renders the routes the change can affect at 390px and 1440px, in dark and
   light (``ui_check/check.cjs``) and measures: horizontal overflow,
   elements off-screen, tap targets under 44px on the phone, clipped text,
   axe-core serious/critical issues, console errors;
3. does the same on the commit the change started from -- a real, detached
   ``git worktree`` of it, so the dependency plan treats it like the task's
   own worktree -- and fails only on findings the change introduced. Findings
   are matched by a stable key (check, rule, role, stable attributes: never
   text, labels or dates) and counted, so a change that fixes some of many
   alike problems shows no "new" ones. A project's existing problems are
   reported as "known" and never bounce the task (a verifier judges the diff,
   like lint_clean_diff);
4. keeps the phone-width before/after screenshots as the task's artifacts
   (services/dev/ui_artifacts.py) for the approval.

Findings name the element, its size, the route and the viewport, and go back
to the driver on the bounce (verifiers.failure_text).

Fail-closed: on a UI diff, anything that stops the check from running (no
sandbox, no image, a malformed recipe, a dev server that does not start, no
result) is *inconclusive* -- unverified, never a pass. So is a base commit
that cannot be checked out or rendered: without it nothing tells existing
problems from new ones, and counting them all as new failed every task of the
2026-12-01 dogfood run (race-app 8bf5d199, 28f9ddfa, 78055ed1). A diff with no
UI file passes at once without starting anything.
"""

from __future__ import annotations

import contextlib
import json
import logging
import shutil
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING, Any

from life_graph.config import settings
from life_graph.services.dev import sandbox, ui_artifacts, ui_mockup, ui_recipe
from life_graph.services.dev.verifiers import (
    _HARDENED_GIT,
    _bun_plan,
    _changed_files,
    diff_base,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

logger = logging.getLogger(__name__)

NAME = "ui_geometry"
WIDTHS = (390, 1440)
SCHEMES = ("dark", "light")
PHONE_WIDTH = 390
RESULT_MARK = "UI_CHECK_RESULT "
CHECK_DIR = Path(__file__).parent / "ui_check"
_IN_CHECK = "/ui-check"
_IN_PLAN = "/ui-plan"
_MAX_LINES = 40
_START_WAIT_S = 120

CHECK_LABELS = {
    "overflow": "page scrolls sideways",
    "offscreen": "off-screen",
    "tap_target": "tap target too small",
    "clipped_text": "text cut off",
    "axe": "accessibility",
    "console": "console error",
    "render": "could not render",
}


def _changed(workdir: Path) -> list[str]:
    return [f.relative_to(workdir).as_posix() for f in _changed_files(workdir)]


def build_plan(
    recipe: dict[str, Any], routes: list[dict[str, Any]], *, mode: str, landmarks: bool = False
) -> dict:
    """The JSON plan check.cjs runs. *mode* "check" renders every width and
    scheme; the screenshots are taken at phone width either way."""
    return {
        "base_url": recipe["base_url"],
        "wait_for": recipe.get("wait_for"),
        "routes": [
            {"name": r["name"], "path": r["path"], "steps": r["steps"], "wait_for": r["wait_for"]}
            for r in routes
        ],
        "widths": list(WIDTHS),
        "schemes": list(SCHEMES),
        "local_storage": recipe["auth"]["local_storage"],
        "cookies": recipe["auth"]["cookies"],
        "allow": recipe.get("allow") or [],
        "settle_ms": recipe.get("settle_ms", 500),
        "shots": True,
        "shot_routes": [r["name"] for r in routes[: ui_recipe.MAX_SHOT_ROUTES]],
        "mode": mode,
        # An approved mockup (services/dev/ui_mockup.py): also list each phone render's
        # headings and controls, to compare with the mockup's.
        "landmarks": landmarks,
    }


def start_script(recipe: dict[str, Any]) -> str:
    """Start the dev server, wait for its port, run the check, stop the server.

    The dev command is the registry's text (the project owner's, the same
    trust as sandbox_start_command) and runs only inside the container.
    """
    port = int(recipe["port"])
    return (
        f"export PORT={port}\n"
        "mkdir -p /tmp/ui-home\n"
        f"({recipe['dev_command']}) >/tmp/app.log 2>&1 &\napp=$!\n"
        f"up=0\nfor i in $(seq 1 {_START_WAIT_S}); do\n"
        f"  if (echo > /dev/tcp/127.0.0.1/{port}) 2>/dev/null; then up=1; break; fi\n"
        "  kill -0 $app 2>/dev/null || break\n  sleep 1\ndone\n"
        'if [ "$up" != 1 ]; then echo "APP_DID_NOT_START"; tail -n 30 /tmp/app.log; exit 97; fi\n'
        f"node {_IN_CHECK}/check.cjs\nrc=$?\n"
        "kill $app 2>/dev/null\nexit $rc\n"
    )


def parse_result(stdout: str) -> dict[str, Any] | None:
    """The check's ``UI_CHECK_RESULT`` line as a dict, or None when absent or unreadable."""
    for line in reversed(stdout.splitlines()):
        if line.startswith(RESULT_MARK):
            try:
                data = json.loads(line[len(RESULT_MARK) :])
            except ValueError:
                return None
            return data if isinstance(data, dict) else None
    return None


def _key(f: dict[str, Any]) -> tuple[str, str, str, str]:
    """A finding's identity across before/after: route, viewport, check and the
    stable key check.cjs built (rule id, role, stable attributes; never text,
    labels, dates or positions). Older results without one fall back to the
    element description."""
    ident = f.get("key") or f.get("element")
    return (str(f.get("route")), str(f.get("viewport")), str(f.get("check")), str(ident))


def findings_of(result: dict[str, Any]) -> list[dict[str, Any]]:
    return [f for r in result.get("renders") or [] for f in r.get("findings") or []]


def dropped_of(result: dict[str, Any]) -> int:
    """Findings the check had to leave out (past its per-render cap)."""
    return sum(int(r.get("dropped") or 0) for r in result.get("renders") or [])


def _loose_key(f: dict[str, Any]) -> tuple[str, str, str, str]:
    """:func:`_key` without the landmark context (``main > `` in ``axe|rule|main > p``).

    Giving a landmark an id, or wrapping content in one, changes the context
    of every element inside it although none of their problems changed: race-
    app task 77cd6288 (2026-12-01) gave the sidebar's ``<aside>`` an id for
    aria-controls, its 56 known tap targets all read as new, and the agent
    went out of scope "fixing" them."""
    route, viewport, check, ident = _key(f)
    head, sep, tail = ident.rpartition("|")
    leaf = tail.rsplit(" > ", 1)[-1]
    return (route, viewport, check, f"{head}{sep}{leaf}")


def new_findings(after: list[dict], before: list[dict]) -> tuple[list[dict], list[dict]]:
    """``(introduced, known)`` by stable key *and count*: with three alike
    problems on the base and two after the change, both are known; with three
    and four, one is introduced. Matching by count keeps a partial fix from
    surfacing the untouched ones as new.

    Two passes: the full key first, then what is left on both sides by the key
    without its landmark context (:func:`_loose_key`), so a change to a
    landmark does not re-key everything inside it."""
    budget = Counter(_key(f) for f in before)
    unmatched: list[dict] = []
    known: list[dict] = []
    for f in after:
        k = _key(f)
        if budget[k] > 0:
            budget[k] -= 1
            known.append(f)
        else:
            unmatched.append(f)
    loose: Counter = Counter()
    for f in before:
        k = _key(f)
        if budget[k] > 0:
            budget[k] -= 1
            loose[_loose_key(f)] += 1
    introduced: list[dict] = []
    for f in unmatched:
        k = _loose_key(f)
        if loose[k] > 0:
            loose[k] -= 1
            known.append(f)
        else:
            introduced.append(f)
    return introduced, known


def counts_by_check(findings: list[dict[str, Any]]) -> dict[str, int]:
    return dict(sorted(Counter(str(f.get("check")) for f in findings).items()))


def format_findings(findings: list[dict[str, Any]], limit: int = _MAX_LINES) -> str:
    """One line per problem, merged across the viewports it shows up in:
    ``- tap target too small: button.save "Save" (31x31px) on home at 390px dark,
    390px light: under 44x44px on a phone``."""
    merged: dict[tuple, dict[str, Any]] = {}
    for f in findings:
        k = (f.get("route"), f.get("check"), f.get("element"), f.get("size"), f.get("detail"))
        entry = merged.setdefault(k, {**f, "viewports": []})
        if str(f.get("viewport")) not in entry["viewports"]:
            entry["viewports"].append(str(f.get("viewport")))
    lines = []
    for f in list(merged.values())[:limit]:
        label = CHECK_LABELS.get(str(f.get("check")), str(f.get("check")))
        size = f" ({f['size']})" if f.get("size") else ""
        lines.append(
            f"- {label}: {f.get('element')}{size} on {f.get('route')} at "
            f"{', '.join(f['viewports'])}: {f.get('detail')}"
        )
    if len(merged) > limit:
        lines.append(f"- ... and {len(merged) - limit} more")
    return "\n".join(lines)


def shots_of(
    result: dict[str, Any] | None, phase: str, routes: list[str]
) -> list[ui_artifacts.Shot]:
    out = []
    for r in (result or {}).get("renders") or []:
        if r.get("width") != PHONE_WIDTH or r.get("route") not in routes:
            continue
        png = ui_artifacts.decode_png(r.get("shot"))
        if png:
            out.append(
                ui_artifacts.Shot(phase, str(r["route"]), PHONE_WIDTH, str(r["scheme"]), png)
            )
    return out


async def _deps(workdir: Path, ctx: dict) -> dict[str, Any]:
    """The dependency arguments for sandbox.run on the project's toolchain."""
    if sandbox.bun_toolchain(ctx):
        return {"deps": await _bun_plan(workdir, ctx)}
    if sandbox.node_toolchain(ctx):
        return {
            "node_deps": await sandbox.prepare_node_env(
                workdir, ctx.get("sandbox_setup"), allow=ctx.get("sandbox_setup_allow")
            )
        }
    return {}


def mockup_match(
    mockup_marks: list[dict[str, Any]] | None, renders: list[dict[str, Any]]
) -> dict[str, Any] | None:
    """The approved mockup's headings and controls against the phone renders, where it
    can (ui_mockup.compare_landmarks). Sample data differs from live data: a hint for the
    owner and the bounce, never a failure."""
    if not mockup_marks:
        return None
    rendered = [
        m for r in renders if r.get("width") == PHONE_WIDTH for m in r.get("landmarks") or []
    ]
    return ui_mockup.compare_landmarks(mockup_marks, rendered)


async def run_check(
    workdir: Path, ctx: dict, recipe: dict[str, Any], plan: dict[str, Any]
) -> tuple[dict[str, Any] | None, str]:
    """Run one pass in the sandbox: ``(parsed result or None, output tail)``.

    Raises:
        sandbox.SandboxUnavailableError: docker, the image or the deps are missing.
    """
    deps = await _deps(workdir, ctx)
    timeout = int(recipe.get("timeout") or settings.verifier_ui_timeout)
    plan_dir = Path(tempfile.mkdtemp(prefix="lg-ui-plan-"))
    try:
        (plan_dir / "plan.json").write_text(json.dumps(plan))
        plan_dir.chmod(0o755)
        (plan_dir / "plan.json").chmod(0o644)
        script = f"export UI_CHECK_PLAN_FILE={_IN_PLAN}/plan.json\n" + start_script(recipe)
        result = await sandbox.run(
            ["bash", "-c", script],
            workdir,
            timeout=timeout,
            extra_ro={CHECK_DIR: _IN_CHECK, plan_dir: _IN_PLAN},
            tmp_size="2g",
            image=settings.verifier_sandbox_ui_image,
            **deps,
        )
    finally:
        shutil.rmtree(plan_dir, ignore_errors=True)
    out = f"{result.stdout}\n{result.stderr}"
    parsed = parse_result(result.stdout)
    tail = "\n".join(ln for ln in out.splitlines() if not ln.startswith(RESULT_MARK))[-1500:]
    return parsed, tail


class BaseUnavailableError(RuntimeError):
    """The commit the change started from could not be checked out."""


def _git_base(workdir: Path, *args: str) -> str:
    try:
        proc = subprocess.run(
            [*_HARDENED_GIT, *args],
            capture_output=True,
            text=True,
            timeout=180,
            cwd=str(workdir),
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise BaseUnavailableError(f"git {args[0]} could not run: {exc}") from exc
    if proc.returncode != 0:
        raise BaseUnavailableError(
            f"git {args[0]} exited {proc.returncode}: {(proc.stderr or '').strip()[-200:]}"
        )
    return proc.stdout.strip()


def _remove_checkout(workdir: Path, tree: Path) -> None:
    try:
        _git_base(workdir, "worktree", "remove", "--force", str(tree))
    except BaseUnavailableError:
        logger.warning("ui_geometry: could not remove the base checkout %s", tree, exc_info=True)
    shutil.rmtree(tree.parent, ignore_errors=True)
    with contextlib.suppress(BaseUnavailableError):
        _git_base(workdir, "worktree", "prune")


@contextlib.contextmanager
def base_checkout(workdir: Path) -> Iterator[Path]:
    """The commit the change started from, as a detached ``git worktree`` that
    is removed afterwards.

    A real checkout, not an export: ``git archive`` gave a tree with no .git,
    on which sandbox_deps refused the dependency mountpoints ("node_modules/
    is not ignored by git"), and the base silently went missing. Nothing of
    the agent's is in it: only committed files, at HEAD.

    Raises:
        BaseUnavailableError: no commit to start from, or git failed.
    """
    try:
        base = diff_base(workdir)
    except Exception as exc:  # noqa: BLE001 — DiffUnavailableError or worse
        raise BaseUnavailableError(f"the base commit is unknown: {exc}") from exc
    if base != "HEAD":
        raise BaseUnavailableError("the repository has no commit to compare the change with")
    sha = _git_base(workdir, "rev-parse", "--verify", "HEAD^{commit}")
    tree = Path(tempfile.mkdtemp(prefix="lg-ui-base-")) / "tree"
    try:
        _git_base(workdir, "worktree", "add", "--detach", str(tree), sha)
    except BaseUnavailableError:
        _remove_checkout(workdir, tree)
        raise
    try:
        yield tree
    finally:
        _remove_checkout(workdir, tree)


async def _render_base(
    workdir: Path, ctx: dict, recipe: dict[str, Any], plan: dict[str, Any]
) -> tuple[dict[str, Any] | None, str]:
    """``(the base commit's result, None)`` or ``(None, why it is missing)``."""
    try:
        with base_checkout(workdir) as base_dir:
            before, tail = await run_check(base_dir, ctx, recipe, plan)
    except BaseUnavailableError as exc:
        return None, f"the base commit could not be checked out: {exc}"
    except sandbox.SandboxUnavailableError as exc:
        logger.info("ui_geometry: the base commit could not be rendered", exc_info=True)
        return None, f"the base commit could not be rendered: {exc}"
    if before is None or not before.get("ok"):
        why = "its dev server did not start" if "APP_DID_NOT_START" in tail else "no result"
        return None, f"the base commit could not be rendered: {why}"
    return before, ""


async def verify(workdir: Path, ctx: dict) -> tuple[bool | None, dict]:
    """The verifier (registered as ``ui_geometry`` in verifiers.VerifierChain)."""
    recipe, error = ui_recipe.safe_recipe(ctx.get("ui_recipe"))
    changed_ui = ui_recipe.ui_files(_changed(workdir), recipe)
    if not changed_ui:
        return True, {"skipped": "the change touches no UI files"}
    if error:
        return None, {"note": f"UI not checked: {error}", "ui_files": changed_ui[:10]}
    if recipe is None:
        return None, {
            "note": "UI not checked: this project has no ui_recipe",
            "ui_files": changed_ui[:10],
        }
    if not sandbox.enabled():
        return None, {"note": "UI not checked: the UI check runs only in the docker sandbox"}
    routes = ui_recipe.affected_routes(recipe, changed_ui)
    shot_routes = [r["name"] for r in routes[: ui_recipe.MAX_SHOT_ROUTES]]
    # An approved mockup's phone landmarks (drivers/mockup_step.py): compared below.
    mockup_marks = ctx.get("ui_mockup_landmarks") or None
    try:
        after, tail = await run_check(
            workdir, ctx, recipe,
            build_plan(recipe, routes, mode="check", landmarks=bool(mockup_marks)),
        )  # fmt: skip
    except sandbox.SandboxUnavailableError as exc:
        return None, {"note": f"UI not checked: {exc}", "sandbox": "docker"}
    if after is None or not after.get("ok"):
        started = "APP_DID_NOT_START" not in tail
        return None, {
            "note": "UI not checked: the dev server did not start"
            if not started
            else "UI not checked: the render produced no result",
            "error": (after or {}).get("error"),
            "output": tail[-800:],
        }
    renders = after.get("renders") or []
    if renders and all(
        any(f.get("check") == "render" for f in r.get("findings") or []) for r in renders
    ):
        return None, {
            "note": "UI not checked: no page could be rendered",
            "findings": format_findings(findings_of(after), 5),
        }

    # Fail-closed: without the base, existing problems cannot be told from new ones.
    before, why = await _render_base(workdir, ctx, recipe, build_plan(recipe, routes, mode="check"))
    after_findings = findings_of(after)
    if before is None:
        shot_ids = await ui_artifacts.store(
            str(ctx.get("tenant_id") or ""),
            str(ctx.get("task_id") or ""),
            shots_of(after, "after", shot_routes),
        )
        return None, {
            "note": f"UI not checked against the base: {why}",
            "compared_with_base": False,
            "findings_after_change": counts_by_check(after_findings),
            "screenshots": len(shot_ids),
        }
    if dropped_of(after) or dropped_of(before):
        return None, {
            "note": "UI not checked against the base: too many findings to compare "
            f"({dropped_of(before)} dropped before, {dropped_of(after)} after the change)",
            "compared_with_base": False,
        }

    before_findings = findings_of(before)
    was, now = counts_by_check(before_findings), counts_by_check(after_findings)
    introduced, known = new_findings(after_findings, before_findings)
    shot_ids = await ui_artifacts.store(
        str(ctx.get("tenant_id") or ""),
        str(ctx.get("task_id") or ""),
        shots_of(before, "before", shot_routes) + shots_of(after, "after", shot_routes),
    )
    evidence: dict[str, Any] = {
        "routes": [r["name"] for r in routes],
        "renders": len(renders),
        "viewports": [f"{w}px {s}" for w in WIDTHS for s in SCHEMES],
        "ui_files": changed_ui[:10],
        "screenshots": len(shot_ids),
        "compared_with_base": True,
        # Per check, [on the base, after the change]: what a reviewer reads to see the fix.
        "counts": {check: [was.get(check, 0), now.get(check, 0)] for check in sorted({*was, *now})},
        "fixed_since_base": len(before_findings) - len(known),
    }
    if known:
        evidence["known_before_change"] = len(known)
    match = mockup_match(mockup_marks, renders)
    if match:
        evidence["mockup_match"] = match
    if introduced:
        evidence["findings"] = format_findings(introduced)
        evidence["hint"] = (
            "Fix each element named above at the viewport given; measurements come from "
            "the rendered page (Chromium), not from the source."
        )
        return False, evidence
    return True, evidence

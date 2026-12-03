"""Mockup-first without Astryx: a static preview page rendered by the project's own dev server.

The design-system-neutral path of services/dev/ui_mockup.py, for every
``design_system.kind`` but ``astryx`` (first: apps made from life-graph's shadcn
starter template, services/design/new_app.py). The approval and its rules are the
Astryx path's (owner only, one revision, then dismissed); only the making differs:

1. **Write** (:func:`preview_instruction`): the agent writes ONE page module under
   ``<ui_root>/mockups/`` whose default export renders the proposed screen with the
   project's own components and tokens (for a design kit: its CSS variables through
   the Tailwind theme), with sample data. Nothing else changes.
2. **Harness** (:func:`harness_files`): life-graph, not the agent, then writes two
   throwaway files next to the app's own entry: an HTML page copied from the app's
   ``index.html`` (so its head, fonts and colour-scheme script stay) whose module
   script is a small entry that imports the app entry's stylesheets and mounts the
   page. Vite serves any HTML file in the app root, so the preview needs no route.
3. **Render and check** (:func:`render`): the project's ``ui_recipe`` dev server runs
   in the verifier-ui sandbox (no network, worktree read-only) and the ``ui_geometry``
   renderer (``ui_check/check.cjs``) opens the preview at 390 and 1440px, dark and
   light: full-page screenshots, the phone landmarks, and the same checks a change
   gets (overflow, off-screen, tap targets, clipped text, axe including colour
   contrast, console errors, the design-quality rules). The project's token file
   gets the ``token_contrast`` check. What they find is put on the approval, never
   a gate: the owner sees it.
4. The step resets the worktree, so the page and the harness are never shipped. Once
   approved, the page goes back into the worktree as the implementation's reference
   and is removed before the change is verified and lands (drivers/mockup_step.py).

React apps with a Vite-style ``index.html`` entry only, for now; anything else gets
"mockup unavailable" with why, and the task proceeds as before.
"""

from __future__ import annotations

import json
import posixpath
import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any

from life_graph.services.design import contrast
from life_graph.services.dev import sandbox, ui_artifacts, ui_geometry, ui_mockup, ui_recipe
from life_graph.services.dev.ui_check import quality
from life_graph.services.dev.ui_check.findings import check_label

READY_ATTR = "data-lg-mockup"
READY_SELECTOR = f"html[{READY_ATTR}=ready]"
ROUTE_NAME = "mockup"
#: Findings listed on the approval and handed to the implementation run.
MAX_LISTED = 8
_MAX_ENTRY_BYTES = 200_000
_MODULE_SCRIPT = re.compile(
    r"""<script\b[^>]*\btype=["']module["'][^>]*\bsrc=["'](/[^"'?#]+)["'][^>]*>\s*</script>""",
    re.IGNORECASE,
)
_STYLE_IMPORT = re.compile(
    r"""^\s*import\s+["']([^"'\n]+\.(?:css|scss|sass|less))["'];?\s*$""", re.MULTILINE
)
_ROOT_ID = re.compile(r"""getElementById\(\s*["']([A-Za-z][\w-]{0,40})["']\s*\)""")
_TITLE = re.compile(r"<title>[^<]*</title>", re.IGNORECASE)
_ENTRY_SUFFIXES = (".tsx", ".jsx", ".ts", ".js")


@dataclass(frozen=True)
class AppEntry:
    """The app's own entry, read from the worktree: what the harness copies."""

    app_root: str  # project-relative folder holding index.html ("" for the project root)
    html: str  # index.html's text
    module: str  # the module script, project-relative (e.g. "src/main.tsx")
    styles: tuple[str, ...]  # the module's stylesheet imports, as written
    root_id: str  # the element the app mounts into
    typescript: bool


def _rel(root: str, path: str) -> str:
    return f"{root}/{path}" if root else path


def app_entry(workdir: Path, ds: dict[str, str]) -> tuple[AppEntry | None, str]:
    """The app's ``index.html`` and module entry, or ``(None, why the preview can't work)``."""
    root = ui_mockup.app_root(ds)
    base = (workdir / root) if root else workdir
    try:
        pkg = json.loads((base / "package.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None, f"no readable package.json in {root or 'the project root'}"
    deps = {**(pkg.get("dependencies") or {}), **(pkg.get("devDependencies") or {})}
    if "react" not in deps or "react-dom" not in deps:
        return None, "the preview path renders React apps only (no react-dom in package.json)"
    try:
        html = (base / "index.html").read_text(encoding="utf-8")[:_MAX_ENTRY_BYTES]
    except OSError:
        return None, f"no index.html in {root or 'the project root'} (a Vite-style app is needed)"
    scripts = _MODULE_SCRIPT.findall(html)
    if len(scripts) != 1:
        return None, "index.html must load exactly one module script"
    module = scripts[0].lstrip("/")
    if ".." in module or not module.endswith(_ENTRY_SUFFIXES):
        return None, f"index.html loads {scripts[0]}, which is not a module inside the app"
    try:
        code = (base / module).read_text(encoding="utf-8")[:_MAX_ENTRY_BYTES]
    except OSError:
        return None, f"the app entry {module} could not be read"
    root_id = _ROOT_ID.search(code)
    return AppEntry(
        app_root=root,
        html=html,
        module=_rel(root, module),
        styles=tuple(_STYLE_IMPORT.findall(code)),
        root_id=root_id.group(1) if root_id else "root",
        typescript=module.endswith((".tsx", ".ts")),
    ), ""


def _slug(task_id: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(task_id).lower())[:8]


def page_path(ds: dict[str, str], task_id: str, entry: AppEntry) -> str:
    """Where the agent writes the preview page (project-relative)."""
    path = ui_mockup.page_path(ds, task_id)
    return path if entry.typescript else path[: -len(".tsx")] + ".jsx"


def harness_paths(entry: AppEntry, task_id: str) -> tuple[str, str]:
    """``(html, entry module)``, project-relative: next to the app's own two."""
    name = f"lg-mockup-{_slug(task_id)}"
    ext = ".tsx" if entry.typescript else ".jsx"
    module_dir = PurePosixPath(entry.module).parent.as_posix()
    return _rel(entry.app_root, f"{name}.html"), f"{module_dir}/{name}.entry{ext}"


def route_path(entry: AppEntry, task_id: str) -> str:
    """The preview's URL path on the dev server (the app root is served at /)."""
    html, _ = harness_paths(entry, task_id)
    root = entry.app_root
    return "/" + (html[len(root) + 1 :] if root else html)


def _import_spec(from_file: str, target: str) -> str:
    rel = posixpath.relpath(target, PurePosixPath(from_file).parent.as_posix())
    return rel if rel.startswith(".") else f"./{rel}"


def harness_files(entry: AppEntry, page: str, task_id: str, title: str) -> dict[str, str]:
    """The two throwaway files that put the preview page on the dev server."""
    html_path, module_path = harness_paths(entry, task_id)
    page_spec = _import_spec(module_path, str(PurePosixPath(page).with_suffix("")))
    styles = "".join(f'import "{s}"\n' for s in entry.styles)
    module = (
        "// life-graph mockup-first preview harness: throwaway, never committed.\n"
        'import { StrictMode, createElement, useEffect } from "react"\n'
        'import { createRoot } from "react-dom/client"\n'
        f"{styles}"
        f'import Page from "{page_spec}"\n\n'
        "function Ready() {\n"
        "  useEffect(() => {\n"
        f'    document.documentElement.setAttribute("{READY_ATTR}", "ready")\n'
        "  }, [])\n"
        "  return createElement(Page)\n"
        "}\n\n"
        f'const host = document.getElementById("{entry.root_id}") ?? '
        'document.body.appendChild(document.createElement("div"))\n'
        "createRoot(host).render(createElement(StrictMode, null, createElement(Ready)))\n"
    )
    src = "/" + (module_path[len(entry.app_root) + 1 :] if entry.app_root else module_path)
    html = _MODULE_SCRIPT.sub(
        lambda _m: f'<script type="module" src="{src}"></script>', entry.html, count=1
    )
    safe_title = re.sub(r"[<>&\"]", "", title)[:80] or "Mockup"
    html = _TITLE.sub(f"<title>Mockup: {safe_title}</title>", html, count=1)
    return {html_path: html, module_path: module}


def preview_instruction(
    instruction: str,
    ds: dict[str, str],
    page: str,
    entry: AppEntry,
    revision: dict[str, Any] | None = None,
) -> str:
    """The instruction for the preview round: one page module, no other change."""
    package = ds.get("package") or "the project's UI components"
    tokens = ds.get("tokens_path")
    catalogue = ds.get("catalogue_path")
    refs = ", ".join(f"`{p}`" for p in (tokens, catalogue) if p)
    again = ""
    if revision and revision.get("reason"):
        again = (
            "\n--- THE OWNER REJECTED THE LAST MOCKUP ---\n"
            f"Their reason: {str(revision['reason'])[:1000]}\n"
            "Make a new mockup that answers it.\n"
        )
    return (
        "--- MOCKUP FIRST: do NOT implement the change yet ---\n"
        "The owner approves the look of this UI change on their phone before any code is "
        "written. Your only job in this run is a static preview page.\n\n"
        f"Write exactly one new file, `{page}`, whose default export is a React component "
        "that renders the whole screen as it will look after the change described below:\n"
        f"- Build it from the project's own components ({package}) and the components the "
        "change touches, imported the way the app imports them. Prefer the real component "
        "over a re-drawing.\n"
        f"- Colours, spacing, radius and type come only from the design system's tokens "
        f"({ds.get('kind')}{'; see ' + refs if refs else ''}): its utility classes or "
        "var(--token). No colour literal (hex, rgb, oklch) and no Tailwind palette class.\n"
        "- Realistic sample data inline: no network, no storage, no timers, no browser "
        "APIs while rendering.\n"
        "- It renders on its own page, without the app's shell: include the header or "
        "navigation the screen needs, inside one `<main>`.\n"
        f"- The page gets the app's stylesheets ({', '.join(entry.styles) or 'none found'}) "
        "and its colour-scheme switch from a harness life-graph adds; do not import "
        "them again and never force light or dark.\n"
        "- Lay it out for a 390px phone first, and for a 1440px desktop. Tap targets at "
        "least 44px, labels that match accessible names, empty/loading/error states "
        "where the screen has them.\n"
        "- Change NO other file. The page is rendered at phone and desktop width, dark "
        "and light, checked like any UI change, and screenshotted after you finish; it "
        "never ships.\n"
        f"{again}\n"
        "--- THE CHANGE ---\n"
        f"{instruction}"
    )


def mockup_recipe(raw_recipe: Any, route: str) -> dict[str, Any]:
    """The project's recipe with its routes replaced by the preview page.

    Raises:
        ui_recipe.RecipeError: the registry's recipe is malformed or missing.
    """
    if not isinstance(raw_recipe, dict) or not raw_recipe:
        raise ui_recipe.RecipeError("the project has no ui_recipe")
    raw = {k: v for k, v in raw_recipe.items() if k not in ("routes", "wait_for")}
    raw["routes"] = [{"name": ROUTE_NAME, "path": route, "wait_for": READY_SELECTOR}]
    recipe = ui_recipe.validate(raw)
    if recipe is None:
        raise ui_recipe.RecipeError("the project has no ui_recipe")
    return recipe


def build_plan(recipe: dict[str, Any], design: dict[str, Any] | None = None) -> dict[str, Any]:
    """ui_geometry's plan (every width and scheme, every check, the design-quality rules
    in *design*) with full-page shots at every width and the phone landmarks."""
    plan = ui_geometry.build_plan(
        recipe, recipe["routes"], mode="check", landmarks=True, design=design
    )
    plan["shot_widths"] = list(ui_mockup.WIDTHS)
    plan["shot_routes"] = []  # check.cjs: no phone-only viewport shot on top
    return plan


def summarize_checks(
    result: dict[str, Any], token: tuple[bool | None, dict[str, Any]] | None
) -> dict[str, Any]:
    """What the checks found on the preview, for the approval and the build."""
    findings = [f for f in ui_geometry.findings_of(result) if f.get("check") != "render"]
    counts = ui_geometry.counts_by_check(findings)
    contrast_hits = [f for f in findings if "color-contrast" in str(f.get("detail") or "")]
    # One line per problem, with the viewports it shows at (the same element is usually
    # found at all four).
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for f in findings:
        grouped.setdefault((str(f.get("check")), str(f.get("element"))), []).append(f)
    lines = [
        (
            f"{check_label(check)} — {element}: {same[0].get('detail')} "
            f"({', '.join(sorted({str(f.get('viewport')) for f in same}))})"
        )[:300]
        for (check, element), same in list(grouped.items())[:MAX_LISTED]
    ]
    out: dict[str, Any] = {
        "problems": len(findings),
        "distinct": len(grouped),
        "counts": counts,
        "findings": lines,
        "contrast_on_page": len(contrast_hits),
    }
    if token is not None:
        passed, evidence = token
        out["token_contrast"] = {
            "passed": passed,
            **{k: evidence[k] for k in ("lowest", "pairs_checked", "error") if k in evidence},
            "failing": len(evidence.get("failing") or []),
        }
    parts = [
        "no geometry, accessibility or console problems"
        if not findings
        else f"{len(findings)} problem(s): "
        + ", ".join(f"{n} {check_label(c)}" for c, n in sorted(counts.items()))
    ]
    tc = out.get("token_contrast")
    if tc:
        if tc["passed"]:
            parts.append(f"token contrast AA (lowest {tc.get('lowest')})")
        elif tc["passed"] is False:
            parts.append(f"token contrast FAILS ({tc['failing']} pair(s))")
    out["line"] = "Checks on the mockup (390/1440px, dark and light): " + "; ".join(parts) + "."
    return out


def to_render(result: dict[str, Any]) -> tuple[ui_mockup.Render | None, str]:
    """``(Render, "")`` from check.cjs's result for the preview, or ``(None, why)``."""
    renders = result.get("renders") or []
    failed = [
        f.get("detail")
        for r in renders
        for f in r.get("findings") or []
        if f.get("check") == "render"
    ]
    if renders and len(failed) == len(renders):
        return None, f"the preview page did not render: {str(failed[0])[:300]}"
    by_scheme: dict[str, dict[int, bytes]] = {}
    marks: dict[str, list[dict[str, Any]]] = {}
    for r in renders:
        width, scheme = r.get("width"), str(r.get("scheme"))
        png = ui_artifacts.decode_png(r.get("shot"))
        if width in ui_mockup.WIDTHS and png:
            by_scheme.setdefault(scheme, {})[int(width)] = png
        if width == ui_mockup.PHONE and r.get("landmarks") and scheme == ui_mockup.SCHEME:
            marks[str(width)] = [m for m in r["landmarks"] if isinstance(m, dict)][:60]
    primary = by_scheme.pop(ui_mockup.SCHEME, {})
    if set(primary) != set(ui_mockup.WIDTHS):
        return None, "the preview render returned no phone and desktop screenshots"
    return ui_mockup.Render(
        html=None,
        shots=primary,
        landmarks={str(w): marks.get(str(w), []) for w in ui_mockup.WIDTHS},
        export={"path": ui_mockup.PATH_PREVIEW},
        other_shots={s: shots for s, shots in by_scheme.items() if shots},
    ), ""


async def render(
    workdir: Path,
    ctx: dict[str, Any],
    ds: dict[str, str],
    entry: AppEntry,
    page: str,
    title: str,
    task_id: str,
) -> tuple[ui_mockup.Render | None, str]:
    """Put the harness next to the agent's page, render it with the project's dev
    server in the sandbox, and check it. The caller resets the worktree afterwards.

    *ctx*: the project's sandbox settings plus ``ui_recipe``, ``design_system`` and
    ``house_rules`` (which design-quality rules apply, as in ui_geometry).
    """
    if not (workdir / page).is_file():
        return None, f"the run wrote no preview page at {page}"
    try:
        recipe = mockup_recipe(ctx.get("ui_recipe"), route_path(entry, task_id))
    except ui_recipe.RecipeError as exc:
        return None, str(exc)
    for rel, text in harness_files(entry, page, task_id, title).items():
        (workdir / rel).write_text(text, encoding="utf-8")
    try:
        modes, scale = ui_geometry.quality_modes(workdir, ctx, recipe)
        plan = build_plan(recipe, quality.plan_part(modes, scale))
        result, tail = await ui_geometry.run_check(workdir, ctx, recipe, plan)
    except sandbox.SandboxUnavailableError as exc:
        return None, f"the sandbox could not run: {exc}"
    if result is None or not result.get("ok"):
        if "APP_DID_NOT_START" in tail:
            return None, "the project's dev server did not start for the preview"
        return None, f"the preview render produced no result: {tail[-300:]}"
    rendered, why = to_render(result)
    if rendered is None:
        return None, why
    token = None
    if ds.get("tokens_json"):
        token = await contrast.verify_token_contrast(workdir, {"design_system": ds})
    rendered.checks = summarize_checks(result, token)
    return rendered, ""

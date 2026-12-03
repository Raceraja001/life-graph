"""Mockup-first for larger UI tasks: a themed mockup the owner approves before any code.

race-app docs/research/2026-12-01-ui-design-capability, wave 2. The approved picture
must be the code, not a hand-drawn page in its own colours, so the mockup is made with
the project's own design system and theme:

1. **Decide** (:func:`wants_mockup`): the task sets ``mockup_first: true``, or asks for a
   mockup, or is a new page / redesign, or names at least
   ``driver_ui_mockup_min_files`` UI files. ``mockup_first: false`` opts out.
2. **Available?** (:func:`availability`), and which path (:func:`path_of`), by the
   project's ``design_system.kind``:

   * ``astryx``: the Astryx path below (``astryx experimental export``);
   * any other kind (shadcn, tokens, storybook): the *preview* path
     (services/dev/ui_mockup_preview.py). The agent writes a static preview page in
     the project with its own components and tokens; the project's UI recipe dev
     server renders it through the ``ui_geometry`` renderer (``ui_check/check.cjs``)
     at phone and desktop width, dark and light, and the same geometry, axe and
     token-contrast checks run on it. It needs a ``ui_recipe``.

   A project with neither gets "mockup unavailable" and the task proceeds as before.
3. **Make it** (dispatcher step 4m, drivers/mockup_step.py), Astryx path: the agent writes ONE page
   module under the app's ``mockups/`` folder that renders the change, built from the real
   components it touches with sample data and wrapped in the project's frame
   (``frame_path``: its stylesheets and theme). Exporting the real components keeps the
   real theme. :func:`render` then, in the verifier-ui sandbox (no network, worktree
   read-only), runs the project's own pinned Astryx CLI to export it and Chromium to
   screenshot it at phone and desktop width (``ui_check/mockup.cjs``).
4. **Approve** (``ui_mockup`` approval, services/approvals.py): the owner, never a
   delegate, approves, or rejects with a reason. The first reject sends it back for one
   revision with that reason; a second reject dismisses the task.
5. **Implement**: the next run gets the approved mockup's source, restored from the
   exported file (``astryx experimental import``, which also says whether anyone edited
   the file by hand), in its context packet; ``ui_geometry`` compares the result's
   landmarks with the mockup's (:func:`compare_landmarks`).

The experimental API is pinned (``driver_ui_mockup_astryx_version`` and
``driver_ui_mockup_api_version``): any other answer is refused and the mockup is
unavailable, never trusted. Everything here comes from the worktree and the registry;
nothing reads memories.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import json
import logging
import posixpath
import re
import shutil
import tempfile
import uuid
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING, Any

from sqlalchemy import delete, select

from life_graph.config import settings
from life_graph.models.db import DevTaskArtifact
from life_graph.services.dev import sandbox, ui_target
from life_graph.services.dev import ui_recipe as ui_recipe_mod
from life_graph.services.dev.verifiers import _bun_plan

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

APPROVAL_KIND = "ui_mockup"
PARK_REASON = "ui_mockup"
RESULT_MARK = "UI_MOCKUP_RESULT "
CHECK_DIR = Path(__file__).parent / "ui_check"
CLI_ENTRY = "node_modules/@astryxdesign/cli/clients/cli/bin/astryx.mjs"
WIDTHS = (390, 1440)
PHONE, DESKTOP = WIDTHS
SCHEME = "dark"
#: Revisions a rejected mockup gets before a second reject dismisses the task.
MAX_REVISIONS = 1
#: Artifact kinds (table dev_task_artifacts).
KIND_SHOT = "mockup"
KIND_HTML = "mockup_html"
MAX_HTML_BYTES = 8_000_000
MAX_PNG_BYTES = 4_000_000
MAX_SOURCE_CHARS = 6000
_MAX_LANDMARKS = 60
_IN_CHECK = "/ui-check"
_IN_PLAN = "/ui-plan"

#: The two ways a mockup is made (``properties.ui_mockup.path``), chosen by design_system.kind.
PATH_ASTRYX = "astryx"
PATH_PREVIEW = "preview"

# States of ``properties.ui_mockup.state``.
PENDING = "pending"  # filed, waiting for the owner
APPROVED = "approved"
REVISE = "revise"  # rejected once: make it again with the owner's reason
DISMISSED = "dismissed"  # rejected twice
UNAVAILABLE = "unavailable"  # no design system that can export one: proceed as before
FAILED = "failed"  # could not be made this time: proceed as before, say why

_ASKED = re.compile(r"\bmock-?ups?\b", re.IGNORECASE)
_NEW_PAGE = re.compile(
    r"\b(new (page|screen|view|tab|panel|dashboard|settings page|card)|redesign\w*|"
    r"overhaul\w*|rework (the )?(layout|page|screen))\b",
    re.IGNORECASE,
)
_SLUG = re.compile(r"[^a-z0-9]+")


def wants_mockup(
    props: dict[str, Any] | None, instruction: str | None, project_flag: Any = None
) -> str | None:
    """Why this task should start from a mockup, or None.

    ``properties.mockup_first`` wins either way (the owner's explicit call);
    then a project registry ``mockup_first: "off"`` opts the project out;
    otherwise only a UI task (ui_target.is_ui_task) qualifies, by asking for a
    mockup, being a new page or redesign (title lines), or naming at least
    ``driver_ui_mockup_min_files`` UI files.
    """
    props = props or {}
    flag = props.get("mockup_first")
    if flag is False:
        return None
    if flag is True:
        return "the task asks for a mockup first (mockup_first)"
    if project_flag == "off":
        return None
    if not ui_target.is_ui_task(instruction):
        return None
    text = instruction or ""
    head = "\n".join(text.strip().splitlines()[:3])
    if _ASKED.search(head):
        return "the task asks for a mockup"
    if _NEW_PAGE.search(head):
        return "a new page or a redesign"
    files = {p for p in ui_target._PATH.findall(text) if p.lower().endswith(ui_target.UI_SUFFIXES)}
    if len(files) >= settings.driver_ui_mockup_min_files:
        return f"a large UI change ({len(files)} UI files)"
    return None


def path_of(ds: dict[str, str]) -> str:
    """Astryx projects export with their CLI; every other design system gets a preview."""
    return PATH_ASTRYX if ds.get("kind") == "astryx" else PATH_PREVIEW


def availability(design_system: Any, ui_recipe: Any = None) -> tuple[dict[str, str] | None, str]:
    """``(design system, "")`` when a mockup can be made, else ``(None, why not)``.

    *ui_recipe* is the project's registry recipe: the preview path (every kind but
    astryx) renders the preview page with its dev server, so it needs one.
    """
    if not settings.driver_ui_mockup_enabled:
        return None, "mockup-first is switched off (driver_ui_mockup_enabled)"
    if not sandbox.enabled():
        return None, "mockups render only in the docker sandbox"
    try:
        ds = ui_target.clean_design_system(design_system)
    except ValueError as exc:
        return None, f"the project's design_system is invalid ({exc})"
    if ds is None:
        return None, "this project has no design_system"
    if not ds.get("ui_root"):
        return None, "the design_system names no ui_root"
    if path_of(ds) == PATH_PREVIEW:
        recipe, error = ui_recipe_mod.safe_recipe(ui_recipe)
        if error:
            return None, f"the project's ui_recipe is invalid ({error})"
        if recipe is None:
            return None, (
                f"a {ds.get('kind')} preview renders with the project's dev server, "
                "and this project has no ui_recipe"
            )
    return ds, ""


def app_root(ds: dict[str, str]) -> str:
    """The folder with the app's package.json: ``app_root``, else ui_root's parent."""
    if ds.get("app_root"):
        return ds["app_root"].strip("/")
    parent = PurePosixPath(ds["ui_root"].strip("/")).parent.as_posix()
    return "" if parent == "." else parent


def page_path(ds: dict[str, str], task_id: str) -> str:
    """Where the agent writes the mockup page (project-relative)."""
    return f"{ds['ui_root'].strip('/')}/mockups/lg-{_SLUG.sub('', str(task_id).lower())[:8]}.tsx"


def _rel_to_app(ds: dict[str, str], path: str) -> str:
    root = app_root(ds)
    if root and path.startswith(f"{root}/"):
        return path[len(root) + 1 :]
    return path


def _frame_import(ds: dict[str, str], page: str) -> str | None:
    """The frame's import specifier relative to the page, or None."""
    frame = ds.get("frame_path")
    if not frame:
        return None
    rel = posixpath.relpath(
        PurePosixPath(frame).with_suffix("").as_posix(), PurePosixPath(page).parent.as_posix()
    )
    return rel if rel.startswith(".") else f"./{rel}"


def mockup_instruction(
    instruction: str, ds: dict[str, str], page: str, revision: dict[str, Any] | None = None
) -> str:
    """The instruction for the mockup round: one page module, no other change."""
    frame = _frame_import(ds, page)
    frame_line = (
        f'- Wrap the page in the project\'s frame: `import {{ MockupFrame }} from "{frame}"` '
        'and render `<MockupFrame title="...">...</MockupFrame>`. It brings the app\'s '
        "stylesheets and theme, so the mockup looks like the real app.\n"
        if frame
        else "- Import the app's theme stylesheets the way its entry file does, and wrap the "
        "page in Astryx layout components so the export recognises it.\n"
    )
    cli = ds.get("cli") or "astryx"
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
        "written. Your only job in this run is a mockup page.\n\n"
        f"Write exactly one new file, `{page}`, whose default export renders how the UI will "
        "look after the change described below:\n"
        "- Import and render the REAL components the change touches (the files named below "
        "and the components they use), changed in the mockup only by passing props or by "
        "small local copies of their JSX. Prefer the real component over a re-drawing: the "
        "mockup must use the real theme.\n"
        "- Give it realistic sample data inline (no network, no stores, no browser APIs "
        "while rendering; components that read live data take sample props or a local copy).\n"
        f"{frame_line}"
        f"- Use the design system ({ds.get('kind')}) and its tokens, never raw hex colours. "
        f"Its CLI (`{cli}`) documents components: `{cli} component <Name>`.\n"
        "- Lay it out so it reads on a 390px phone and on a 1440px desktop.\n"
        "- Change NO other file. The mockup is exported to one HTML file and screenshotted "
        "after you finish; it never ships.\n"
        f"{again}\n"
        "--- THE CHANGE ---\n"
        f"{instruction}"
    )


def approved_block(state: dict[str, Any], source: str | None, *, reference: bool = False) -> str:
    """The context-packet block for the implementation run. *reference*: the approved
    preview page is back in the worktree at ``state["page"]`` (the preview path)."""
    page = state.get("page") or "mockups/..."
    keep = (
        f"The approved preview page is in the worktree at `{page}` as your reference: "
        "open it, reuse its JSX in the real components, and do not import it. It is "
        "removed before the change lands."
        if reference
        else f"Do not add the mockup file (`{page}`) to the change."
    )
    lines = [
        "\n\n--- APPROVED MOCKUP (the owner approved this look; build it) ---",
        "The owner approved a mockup of this change on their phone. Implement the change "
        "in the real components so the page matches it: same sections, order, labels and "
        f"controls, using the design system and its tokens. {keep}",
    ]
    problems = (state.get("checks") or {}).get("findings") or []
    if problems:
        lines.append("The checks found these on the mockup; do not carry them into the build:")
        lines.extend(f"- {p}" for p in problems[:10])
    marks = (state.get("landmarks") or {}).get(str(PHONE)) or []
    if marks:
        lines.append("At phone width the mockup shows, top to bottom:")
        for m in marks[:25]:
            lines.append(f"- {m.get('role')}: {m.get('text')}")
    if source:
        lines.append("The mockup's source (restored from the approved file):")
        lines.append(f"```tsx\n{source[:MAX_SOURCE_CHARS]}\n```")
    return "\n".join(lines)


def build_plan(ds: dict[str, str], page: str, title: str) -> dict[str, Any]:
    """The JSON plan mockup.cjs runs (registry + task id only, never the worktree)."""
    root = app_root(ds)
    return {
        "page": _rel_to_app(ds, page),
        "cwd": f"/work/{root}" if root else "/work",
        "cli": CLI_ENTRY,
        "api_version": int(settings.driver_ui_mockup_api_version),
        "cli_version": settings.driver_ui_mockup_astryx_version,
        "widths": list(WIDTHS),
        "scheme": SCHEME,
        "title": title[:80],
    }


@dataclass
class Render:
    """One rendered mockup: the screenshots (by width, in :data:`SCHEME`), the
    landmarks, and the offline HTML (Astryx path only).

    The preview path adds the other scheme's screenshots (``other_shots``, light) and
    what the checks found on it (``checks``)."""

    html: bytes | None
    shots: dict[int, bytes] = field(default_factory=dict)
    landmarks: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    export: dict[str, Any] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    other_shots: dict[str, dict[int, bytes]] = field(default_factory=dict)
    checks: dict[str, Any] = field(default_factory=dict)


def _b64(value: Any, cap: int) -> bytes | None:
    if not isinstance(value, str) or len(value) > cap * 4 // 3 + 8:
        return None
    try:
        return base64.b64decode(value, validate=True)
    except (binascii.Error, ValueError):
        return None


def parse_result(stdout: str) -> tuple[Render | None, str]:
    """``(Render, "")`` from mockup.cjs's line, or ``(None, why)``."""
    line = next((ln for ln in reversed(stdout.splitlines()) if ln.startswith(RESULT_MARK)), None)
    if line is None:
        return None, "the mockup render printed no result"
    try:
        data = json.loads(line[len(RESULT_MARK) :])
    except ValueError:
        return None, "the mockup render printed an unreadable result"
    if not isinstance(data, dict) or not data.get("ok"):
        err = (data or {}).get("error") if isinstance(data, dict) else None
        return None, str(err or "the mockup render failed")[:500]
    html = _b64(data.get("html"), MAX_HTML_BYTES)
    if not html or b"astryx experimental export" not in html[:4000]:
        return None, "the export wrote no Astryx HTML file"
    shots: dict[int, bytes] = {}
    for s in data.get("shots") or []:
        png = _b64((s or {}).get("png"), MAX_PNG_BYTES)
        if png and png.startswith(b"\x89PNG\r\n\x1a\n") and s.get("width") in WIDTHS:
            shots[int(s["width"])] = png
    if set(shots) != set(WIDTHS):
        return None, "the mockup render returned no phone and desktop screenshots"
    marks = {
        str(w): [m for m in (data.get("landmarks") or {}).get(str(w)) or [] if isinstance(m, dict)][
            :_MAX_LANDMARKS
        ]
        for w in WIDTHS
    }
    return Render(
        html=html,
        shots=shots,
        landmarks=marks,
        export=dict(data.get("export") or {}),
        errors=[str(e)[:200] for e in data.get("errors") or []][:10],
    ), ""


async def _deps(workdir: Path, ctx: dict[str, Any]) -> dict[str, Any]:
    """The dependency arguments for sandbox.run on the project's toolchain (as ui_geometry)."""
    if sandbox.bun_toolchain(ctx):
        return {"deps": await _bun_plan(workdir, ctx)}
    if sandbox.node_toolchain(ctx):
        return {
            "node_deps": await sandbox.prepare_node_env(
                workdir, ctx.get("sandbox_setup"), allow=ctx.get("sandbox_setup_allow")
            )
        }
    return {}


async def _sandbox_node(
    workdir: Path, ctx: dict[str, Any], script: str, plan: dict[str, Any], extra: dict | None
) -> str:
    """Run node *script* from ui_check in the verifier-ui sandbox; its stdout."""
    deps = await _deps(workdir, ctx)
    plan_dir = Path(tempfile.mkdtemp(prefix="lg-ui-mockup-"))
    try:
        (plan_dir / "plan.json").write_text(json.dumps(plan))
        for name, data in (extra or {}).items():
            (plan_dir / name).write_bytes(data)
            (plan_dir / name).chmod(0o644)
        plan_dir.chmod(0o755)
        (plan_dir / "plan.json").chmod(0o644)
        result = await sandbox.run(
            ["bash", "-c", f"export UI_MOCKUP_PLAN_FILE={_IN_PLAN}/plan.json\n"
             f"node {_IN_CHECK}/{script}"],
            workdir,
            timeout=int(settings.driver_ui_mockup_timeout),
            extra_ro={CHECK_DIR: _IN_CHECK, plan_dir: _IN_PLAN},
            tmp_size="1g",
            image=settings.verifier_sandbox_ui_image,
            **deps,
        )  # fmt: skip
    finally:
        shutil.rmtree(plan_dir, ignore_errors=True)
    return f"{result.stdout}"


async def render(
    workdir: Path, ctx: dict[str, Any], ds: dict[str, str], page: str, title: str
) -> tuple[Render | None, str]:
    """Export *page* with the pinned Astryx CLI and screenshot it, in the sandbox."""
    if not (workdir / page).is_file():
        return None, f"the run wrote no mockup page at {page}"
    try:
        out = await _sandbox_node(workdir, ctx, "mockup.cjs", build_plan(ds, page, title), None)
    except sandbox.SandboxUnavailableError as exc:
        return None, f"the sandbox could not run: {exc}"
    return parse_result(out)


async def restore_source(
    workdir: Path, ctx: dict[str, Any], ds: dict[str, str], html: bytes
) -> tuple[str | None, dict[str, Any]]:
    """The approved page's source, given back by ``astryx experimental import``.

    ``(source, info)``: *info* says whether the file was edited by hand after the
    render (``edited``, ``edits``) or why the import failed (``error``).
    """
    root = app_root(ds)
    plan = {
        "cwd": f"/work/{root}" if root else "/work",
        "cli": CLI_ENTRY,
        "api_version": int(settings.driver_ui_mockup_api_version),
        "cli_version": settings.driver_ui_mockup_astryx_version,
        "html": f"{_IN_PLAN}/mockup.html",
    }
    try:
        out = await _sandbox_node(workdir, ctx, "mockup_import.cjs", plan, {"mockup.html": html})
    except sandbox.SandboxUnavailableError as exc:
        return None, {"error": f"the sandbox could not run: {exc}"}
    line = next((ln for ln in reversed(out.splitlines()) if ln.startswith(RESULT_MARK)), None)
    try:
        data = json.loads(line[len(RESULT_MARK) :]) if line else {}
    except ValueError:
        data = {}
    if not data.get("ok"):
        return None, {"error": str(data.get("error") or "the import printed no result")[:300]}
    info = {k: data.get(k) for k in ("edited", "exact", "edits") if k in data}
    return str(data.get("source") or "")[: MAX_SOURCE_CHARS * 2] or None, info


# ── Artifacts ─────────────────────────────────────────────────────────


async def store(
    session: AsyncSession, tenant_id: str, task_id: str, rendered: Render
) -> dict[str, Any]:
    """Make *rendered* the task's mockup artifacts (replacing an earlier one);
    ``{"shots": {"390": id, "1440": id}, "html": id | None}``, plus
    ``"schemes": {"light": {"390": id, ...}}`` for the other scheme's shots.
    The caller commits."""
    await session.execute(
        delete(DevTaskArtifact).where(
            DevTaskArtifact.tenant_id == tenant_id,
            DevTaskArtifact.task_id == str(task_id),
            DevTaskArtifact.kind.in_((KIND_SHOT, KIND_HTML)),
        )
    )
    ids: dict[str, Any] = {"shots": {}}

    def add(kind: str, width: int, ctype: str, data: bytes, scheme: str = SCHEME) -> str:
        row = DevTaskArtifact(
            id=uuid.uuid4(),
            tenant_id=tenant_id,
            task_id=str(task_id),
            kind=kind,
            phase="mockup",
            route="mockup",
            width=width,
            scheme=scheme,
            content_type=ctype,
            data=data,
            size_bytes=len(data),
            sha256=hashlib.sha256(data).hexdigest(),
        )
        session.add(row)
        return str(row.id)

    for width in WIDTHS:
        ids["shots"][str(width)] = add(KIND_SHOT, width, "image/png", rendered.shots[width])
    for scheme, shots in rendered.other_shots.items():
        ids.setdefault("schemes", {})[scheme] = {
            str(w): add(KIND_SHOT, w, "image/png", png, scheme) for w, png in sorted(shots.items())
        }
    ids["html"] = add(KIND_HTML, 0, "text/html", rendered.html) if rendered.html else None
    return ids


async def list_for_task(session: AsyncSession, tenant_id: str, task_id: str) -> list[Any]:
    rows = await session.execute(
        select(DevTaskArtifact)
        .where(
            DevTaskArtifact.tenant_id == tenant_id,
            DevTaskArtifact.task_id == str(task_id),
            DevTaskArtifact.kind.in_((KIND_SHOT, KIND_HTML)),
        )
        .order_by(DevTaskArtifact.kind, DevTaskArtifact.width)
    )
    return list(rows.scalars())


async def html_of(session: AsyncSession, tenant_id: str, task_id: str) -> bytes | None:
    for row in await list_for_task(session, tenant_id, task_id):
        if row.kind == KIND_HTML:
            return bytes(row.data)
    return None


def view(state: dict[str, Any] | None) -> dict[str, Any] | None:
    """What a task's API view says about its mockup (no landmarks, no source)."""
    if not state:
        return None
    keep = (
        "state", "why", "reason", "revision", "approval_id", "artifacts", "page", "export",
        "path", "checks",
    )  # fmt: skip
    return {k: state[k] for k in keep if k in state}


# ── Comparing the implementation with the approved mockup ─────────────

_COMPARED_ROLES = frozenset({"heading", "button", "link", "tab", "switch", "input", "select"})


def _norm(text: Any) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip().lower()


def compare_landmarks(
    mockup: list[dict[str, Any]] | None, rendered: list[dict[str, Any]] | None
) -> dict[str, Any] | None:
    """How far the implementation's phone render follows the approved mockup.

    Compares what can be compared without guessing: the headings and controls
    the mockup shows, by their text, and whether the headings keep the
    mockup's top-to-bottom order. Sample data differs from live data, so this
    is a hint for the owner and the bounce, never a gate. None when either
    side has nothing to compare.
    """
    wanted = [m for m in mockup or [] if m.get("role") in _COMPARED_ROLES and _norm(m.get("text"))]
    if not wanted or not rendered:
        return None
    seen: dict[str, int] = {}
    for m in rendered:
        key = _norm(m.get("text"))
        if key and key not in seen:
            seen[key] = int(m.get("y") or 0)
    found = [m for m in wanted if _norm(m.get("text")) in seen]
    missing = [f'{m.get("role")} "{m.get("text")}"' for m in wanted if m not in found]
    heads = [seen[_norm(m.get("text"))] for m in found if m.get("role") == "heading"]
    order_kept = heads == sorted(heads)
    return {
        "matched": len(found),
        "total": len(wanted),
        "missing": missing[:15],
        "heading_order_kept": order_kept,
        "line": (
            f"Mockup match: {len(found)} of {len(wanted)} headings and controls of the "
            "approved mockup appear at phone width"
            + ("" if order_kept else "; the headings are in a different order")
            + (f"; missing: {', '.join(missing[:5])}" if missing else "")
            + "."
        ),
    }

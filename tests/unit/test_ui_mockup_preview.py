"""Mockup-first without Astryx: the preview path (services/dev/ui_mockup_preview.py) and
its dispatcher wiring (drivers/mockup_step.py). No docker: the sandbox render is faked;
the live proof is the habit-tracker demo app made from the shadcn starter template."""

from __future__ import annotations

import base64
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from life_graph.drivers import mockup_step
from life_graph.drivers.base import DriverResult
from life_graph.services.design import new_app
from life_graph.services.dev import sandbox, ui_geometry, ui_mockup, ui_recipe
from life_graph.services.dev import tasks as dev_tasks
from life_graph.services.dev import ui_mockup_preview as preview
from tests.unit.fakes import FakeSession, session_factory

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16
TASK = "635c6f71-aaaa-0000-0000-000000000000"
DS = new_app.design_system()  # the shadcn starter's registry entry
RECIPE = new_app.ui_recipe()
INDEX = """<!doctype html>
<html lang="en">
  <head>
    <title>Habit tracker</title>
    <script>document.documentElement.classList.toggle("dark", true)</script>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
"""
MAIN = """import { StrictMode } from "react"
import { createRoot } from "react-dom/client"
import "./index.css"
import App from "./App"

createRoot(document.getElementById("root")!).render(<StrictMode><App /></StrictMode>)
"""


def _app(root: Path, *, react: bool = True, index: str = INDEX) -> Path:
    deps = {"react": "19", "react-dom": "19"} if react else {"vue": "3"}
    (root / "package.json").write_text(json.dumps({"dependencies": deps}))
    (root / "index.html").write_text(index)
    (root / "src").mkdir(exist_ok=True)
    (root / "src" / "main.tsx").write_text(MAIN)
    return root


def _entry(tmp_path: Path) -> preview.AppEntry:
    entry, why = preview.app_entry(_app(tmp_path), DS)
    assert entry is not None, why
    return entry


# ── Reading the app ───────────────────────────────────────────────────


def test_app_entry_reads_the_vite_entry_and_its_stylesheets(tmp_path):
    entry = _entry(tmp_path)
    assert entry.module == "src/main.tsx" and entry.styles == ("./index.css",)
    assert entry.root_id == "root" and entry.typescript and entry.app_root == ""


@pytest.mark.parametrize(
    ("react", "index", "needle"),
    [
        (False, INDEX, "React apps only"),
        (True, "<html><body>no script</body></html>", "exactly one module script"),
        (True, INDEX.replace("/src/main.tsx", "/../x.tsx"), "not a module inside"),
    ],
)
def test_app_entry_says_why_a_preview_cannot_work(tmp_path, react, index, needle):
    entry, why = preview.app_entry(_app(tmp_path, react=react, index=index), DS)
    assert entry is None and needle in why


def test_app_entry_without_index_html(tmp_path):
    _app(tmp_path)
    (tmp_path / "index.html").unlink()
    assert "no index.html" in preview.app_entry(tmp_path, DS)[1]


# ── The harness ───────────────────────────────────────────────────────


def test_harness_copies_the_app_head_and_mounts_the_page(tmp_path):
    entry = _entry(tmp_path)
    page = preview.page_path(DS, TASK, entry)
    assert page == "src/mockups/lg-635c6f71.tsx"
    files = preview.harness_files(entry, page, TASK, 'Weekly <summary> "screen"')
    html = files["lg-mockup-635c6f71.html"]
    module = files["src/lg-mockup-635c6f71.entry.tsx"]
    # The app's colour-scheme script and root stay; only the module script is swapped.
    assert 'classList.toggle("dark"' in html and '<div id="root">' in html
    assert '<script type="module" src="/src/lg-mockup-635c6f71.entry.tsx"></script>' in html
    assert "/src/main.tsx" not in html and "<title>Mockup: Weekly summary screen</title>" in html
    assert 'import "./index.css"' in module and 'import Page from "./mockups/lg-635c6f71"' in module
    assert preview.READY_ATTR in module and 'getElementById("root")' in module
    assert preview.route_path(entry, TASK) == "/lg-mockup-635c6f71.html"


def test_harness_in_a_nested_app(tmp_path):
    app = tmp_path / "apps" / "web"
    app.mkdir(parents=True)
    _app(app)
    ds = {**DS, "ui_root": "apps/web/src", "app_root": "apps/web"}
    entry, _ = preview.app_entry(tmp_path, ds)
    assert entry is not None and entry.module == "apps/web/src/main.tsx"
    files = preview.harness_files(entry, preview.page_path(ds, TASK, entry), TASK, "T")
    assert set(files) == {"apps/web/lg-mockup-635c6f71.html",
                          "apps/web/src/lg-mockup-635c6f71.entry.tsx"}  # fmt: skip
    assert preview.route_path(entry, TASK) == "/lg-mockup-635c6f71.html"
    assert 'src="/src/lg-mockup-635c6f71.entry.tsx"' in files["apps/web/lg-mockup-635c6f71.html"]


def test_instruction_names_the_page_tokens_and_the_revision(tmp_path):
    entry = _entry(tmp_path)
    page = preview.page_path(DS, TASK, entry)
    text = preview.preview_instruction("Add a weekly summary screen", DS, page, entry)
    assert "MOCKUP FIRST" in text and page in text and "@/components/ui" in text
    assert "src/design/theme.css" in text and "never force light or dark" in text
    assert text.endswith("Add a weekly summary screen")
    again = preview.preview_instruction("x", DS, page, entry, {"reason": "bigger numbers"})
    assert "bigger numbers" in again


# ── Rendering and checking ────────────────────────────────────────────


def test_recipe_and_plan_render_only_the_preview_everywhere():
    recipe = preview.mockup_recipe(RECIPE, "/lg-mockup-635c6f71.html")
    assert [r["path"] for r in recipe["routes"]] == ["/lg-mockup-635c6f71.html"]
    assert recipe["routes"][0]["wait_for"] == preview.READY_SELECTOR
    assert recipe["dev_command"] == RECIPE["dev_command"] and recipe["wait_for"] is None
    plan = preview.build_plan(recipe)
    assert plan["widths"] == [390, 1440] and plan["schemes"] == ["dark", "light"]
    assert plan["mode"] == "check" and plan["landmarks"] is True
    assert plan["shot_widths"] == [390, 1440] and plan["shot_routes"] == []
    assert plan["quality"] == {"rules": [], "scale": {}}
    design = {"rules": ["x"], "scale": {}}
    assert preview.build_plan(recipe, design)["quality"] == design
    with pytest.raises(ui_recipe.RecipeError):
        preview.mockup_recipe(None, "/x.html")


def _renders(**over: Any) -> dict[str, Any]:
    shot = base64.b64encode(PNG).decode()
    renders = []
    for width in (390, 1440):
        for scheme in ("dark", "light"):
            r: dict[str, Any] = {"route": "mockup", "width": width, "scheme": scheme,
                                 "shot": shot, "findings": []}  # fmt: skip
            if width == 390:
                r["landmarks"] = [{"role": "heading", "text": "This week", "y": 20}]
            renders.append(r)
    renders[0]["findings"] = [
        {"check": "tap_target", "viewport": "390px dark", "element": "button", "detail": "small"},
        {"check": "axe", "viewport": "390px dark", "element": "p",
         "detail": "color-contrast (serious): text contrast"},
    ]  # fmt: skip
    return {"ok": True, "renders": renders, **over}


def test_to_render_keeps_both_schemes_and_the_phone_landmarks():
    rendered, why = preview.to_render(_renders())
    assert rendered is not None, why
    assert set(rendered.shots) == {390, 1440} and set(rendered.other_shots["light"]) == {390, 1440}
    assert rendered.html is None and rendered.landmarks["390"][0]["text"] == "This week"


def test_to_render_refuses_a_page_that_never_rendered():
    result = _renders()
    for r in result["renders"]:
        r["findings"] = [{"check": "render", "detail": "could not render: timeout"}]
    assert "did not render" in preview.to_render(result)[1]
    result = _renders()
    result["renders"] = [r for r in result["renders"] if r["width"] == 390]
    assert "no phone and desktop" in preview.to_render(result)[1]


def test_summarize_checks_counts_contrast_and_tokens():
    out = preview.summarize_checks(_renders(), (True, {"lowest": 4.9, "pairs_checked": 40}))
    assert out["problems"] == 2 and out["contrast_on_page"] == 1
    assert out["findings"][0] == "tap target too small — button: small (390px dark)"

    alike = _renders()
    alike["renders"][1]["findings"] = [dict(alike["renders"][0]["findings"][0],
                                            viewport="390px light")]  # fmt: skip
    grouped = preview.summarize_checks(alike, None)
    assert grouped["problems"] == 3 and grouped["distinct"] == 2
    assert grouped["findings"][0].endswith("(390px dark, 390px light)")
    assert out["counts"] == {"axe": 1, "tap_target": 1}
    assert out["token_contrast"] == {"passed": True, "lowest": 4.9, "pairs_checked": 40,
                                     "failing": 0}  # fmt: skip
    assert "2 problem(s)" in out["line"] and "token contrast AA" in out["line"]
    clean = preview.summarize_checks({"renders": []}, (False, {"failing": [{}]}))
    assert "no geometry" in clean["line"] and "FAILS (1 pair(s))" in clean["line"]


async def test_render_writes_the_harness_and_runs_the_ui_check(tmp_path, monkeypatch):
    entry = _entry(tmp_path)
    page = preview.page_path(DS, TASK, entry)
    (tmp_path / page).parent.mkdir(parents=True)
    (tmp_path / page).write_text("export default function P() { return null }")
    seen: dict[str, Any] = {}

    async def fake_check(workdir, ctx, recipe, plan):
        seen.update(plan=plan, html=(workdir / "lg-mockup-635c6f71.html").is_file())
        return _renders(), ""

    async def fake_tokens(workdir, ctx):
        seen["tokens_ds"] = ctx["design_system"]
        return True, {"lowest": 5.1}

    monkeypatch.setattr(ui_geometry, "run_check", fake_check)
    monkeypatch.setattr(preview.contrast, "verify_token_contrast", fake_tokens)
    ctx = {"ui_recipe": RECIPE, "design_system": DS}
    rendered, why = await preview.render(tmp_path, ctx, DS, entry, page, "Weekly", TASK)
    assert rendered is not None, why
    assert seen["html"] and seen["plan"]["routes"][0]["path"] == "/lg-mockup-635c6f71.html"
    assert seen["tokens_ds"]["tokens_json"] == "src/design/tokens.json"
    assert rendered.checks["token_contrast"]["passed"] is True


async def test_render_reasons(tmp_path, monkeypatch):
    entry = _entry(tmp_path)
    page = preview.page_path(DS, TASK, entry)
    ctx = {"ui_recipe": RECIPE}
    assert "no preview page" in (await preview.render(tmp_path, ctx, DS, entry, page, "T", TASK))[1]
    (tmp_path / page).parent.mkdir(parents=True)
    (tmp_path / page).write_text("x")

    async def no_start(workdir, ctx, recipe, plan):
        return None, "APP_DID_NOT_START"

    monkeypatch.setattr(ui_geometry, "run_check", no_start)
    why = (await preview.render(tmp_path, ctx, DS, entry, page, "T", TASK))[1]
    assert "dev server did not start" in why


async def test_store_files_the_light_shots_and_no_html():
    rendered, _ = preview.to_render(_renders())
    session = FakeSession(None)
    ids = await ui_mockup.store(session, "t", TASK, rendered)
    assert ids["html"] is None and set(ids["schemes"]["light"]) == {"390", "1440"}
    schemes = sorted((a.width, a.scheme) for a in session.added)
    assert schemes == [(390, "dark"), (390, "light"), (1440, "dark"), (1440, "light")]


# ── The dispatcher step ───────────────────────────────────────────────


class _Gate(mockup_step.MockupMixin):
    def __init__(self, props):
        self.props, self.saved, self.filed, self.emitted = props, [], None, []
        self._session_factory = session_factory(FakeSession(None))

    async def _task_properties(self, run):
        return self.props

    async def _save_mockup_state(self, run, state):
        self.saved.append(state)

    def _mockup_event(self, run, text, **data):
        self.saved.append({"event": text, **data})

    def _reset_worktree(self, run):
        subprocess.run(["git", "clean", "-fdq"], cwd=run.workdir, check=True)

    async def _drive(self, run, driver, packet, workdir, *, attempt, book_first):
        self.instruction_seen = packet.instruction
        page = Path(workdir) / "src/mockups/lg-635c6f71.tsx"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text("export default function Weekly() { return <main /> }")
        return DriverResult(success=True), 1

    async def _book_spend(self, run, result, *, governor_too):
        return None

    async def _end_transaction(self, session):
        return None

    async def _emit(self, event, payload):
        self.emitted.append(payload)

    async def _file_mockup_approval(self, run, record, rendered):
        self.filed, self.rendered = record, rendered
        return {"approval_id": "appr-1", "title": "T", "detail": "D",
                "state": {**record, "approval_id": "appr-1"}}  # fmt: skip


def _git_app(tmp_path: Path) -> Path:
    _app(tmp_path)
    for cmd in (
        ["init", "-q"],
        ["add", "-A"],
        ["-c", "user.name=t", "-c", "user.email=t@localhost", "commit", "-qm", "init"],
    ):
        subprocess.run(["git", *cmd], cwd=tmp_path, check=True)  # fmt: skip
    return tmp_path


def _run(tmp_path, instruction="Add a new screen: weekly summary"):
    ctx = {"design_system": DS, "ui_recipe": RECIPE, "sandbox_toolchain": "node"}
    return SimpleNamespace(
        tenant_id="t", task_id=TASK, instruction=instruction, task_type="code_change",
        continuation_round=0, seed=None, handoff=None, spec_first=False, worktree=tmp_path,
        workdir=tmp_path, driver=SimpleNamespace(name="claude_code"), session=None,
        packet=SimpleNamespace(instruction=instruction, project_context=ctx),
        result=None, mockup_halted=False, mockup_landmarks=None, mockup_reference=None,
    )  # fmt: skip


async def test_gate_takes_the_preview_path_for_shadcn_and_parks(tmp_path, monkeypatch):
    monkeypatch.setattr(sandbox, "enabled", lambda: True)
    seen: dict[str, Any] = {}

    async def fake_render(workdir, ctx, ds, entry, page, title, task_id):
        seen.update(ctx=ctx, page=page)
        rendered, _ = preview.to_render(_renders())
        rendered.checks = {"line": "Checks on the mockup: fine.", "findings": []}
        return rendered, ""

    async def astryx_render(*a, **k):  # must not be called for shadcn
        raise AssertionError("astryx path used")

    monkeypatch.setattr(preview, "render", fake_render)
    monkeypatch.setattr(ui_mockup, "render", astryx_render)
    gate = _Gate({"mockup_first": True})
    run = _run(_git_app(tmp_path))
    assert await gate._mockup_gate(run) is True
    assert "static preview page" in gate.instruction_seen
    assert gate.filed["path"] == ui_mockup.PATH_PREVIEW and gate.filed["state"] == "pending"
    assert gate.filed["checks"]["line"].startswith("Checks on the mockup")
    assert "Weekly" in gate.filed["source"] and seen["ctx"]["ui_recipe"] == RECIPE
    assert run.mockup_halted and dev_tasks.final_status(run.result) == dev_tasks.PARKED
    # Never shipped: the round's page is gone from the worktree.
    assert not (tmp_path / seen["page"]).exists()


async def test_gate_without_a_react_entry_is_unavailable(tmp_path, monkeypatch):
    monkeypatch.setattr(sandbox, "enabled", lambda: True)
    _app(tmp_path, react=False)
    gate = _Gate({"mockup_first": True})
    run = _run(tmp_path)
    assert await gate._mockup_gate(run) is False
    assert gate.saved[0]["state"] == ui_mockup.UNAVAILABLE
    assert "React apps only" in gate.saved[0]["why"] and not hasattr(gate, "instruction_seen")


async def test_approved_preview_is_the_reference_and_is_removed_before_landing(tmp_path):
    marks = [{"role": "heading", "text": "This week"}]
    state = {"state": "approved", "path": "preview", "page": "src/mockups/lg-635c6f71.tsx",
             "source": "export default function Weekly() {}", "landmarks": {"390": marks},
             "checks": {"findings": ["390px dark: tap target too small — button"]}}  # fmt: skip
    gate = _Gate({"ui_mockup": state})
    run = _run(tmp_path)
    assert await gate._mockup_gate(run) is False
    ref = tmp_path / "src/mockups/lg-635c6f71.tsx"
    assert ref.read_text() == state["source"] and run.mockup_reference == state["page"]
    assert "as your reference" in run.packet.instruction
    assert "tap target too small" in run.packet.instruction
    assert run.mockup_landmarks == marks
    gate._drop_mockup_reference(run)
    assert not ref.exists() and not ref.parent.exists()
    gate._drop_mockup_reference(run)  # idempotent


def test_approval_detail_for_a_preview_names_both_schemes_and_the_checks():
    state = {
        "revision": 0,
        "path": "preview",
        "checks": {"line": "Checks on the mockup: 1 problem(s).", "findings": ["a — b"]},
    }
    detail = mockup_step.approval_detail(state, "the task asks for a mockup first")
    assert "dark and light" in detail and "1 problem(s)" in detail and "- a — b" in detail
    assert "delegates cannot" in detail

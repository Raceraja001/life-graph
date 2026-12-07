"""Mockup-first for larger UI tasks (services/dev/ui_mockup.py, drivers/mockup_step.py,
services/dev/ui_mockup_decision.py). No docker needed: the sandbox render is faked; the
live proof is the race-app Morning report mockup (race-app docs/research/
2026-12-01-ui-design-capability, wave 2)."""

from __future__ import annotations

import base64
import json
import uuid
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from life_graph.config import settings
from life_graph.drivers import mockup_step
from life_graph.drivers.base import DriverResult
from life_graph.services import approvals as svc_mod
from life_graph.services.dev import outcome_log, sandbox, ui_geometry, ui_mockup
from life_graph.services.dev import tasks as dev_tasks
from life_graph.services.dev import ui_mockup_decision as decision
from life_graph.services.dev.review_lessons import OwnerOnlyApprovalError
from tests.unit.fakes import FakeSession, session_factory

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16
HTML = b"<!doctype html><!-- Rendered by Astryx: astryx experimental export, ... -->"
DS = {
    "kind": "astryx",
    "ui_root": "apps/web/src",
    "cli": "bun run astryx",
    "frame_path": "apps/web/src/mockups/MockupFrame.tsx",
}
TASK = "1234abcd-0000-0000-0000-000000000000"


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode()


def _result_line(**over: Any) -> str:
    data = {
        "ok": True,
        "export": {"bytes": 10, "cli": "0.7.17", "api_version": 1, "warnings": []},
        "html": _b64(HTML),
        "shots": [{"width": 390, "png": _b64(PNG)}, {"width": 1440, "png": _b64(PNG)}],
        "landmarks": {"390": [{"role": "heading", "text": "Morning report", "y": 10}]},
        "errors": [],
    }
    data.update(over)
    return f"noise\n{ui_mockup.RESULT_MARK}{json.dumps(data)}\n"


# ── Deciding ──────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("props", "instruction", "wanted"),
    [
        ({"mockup_first": True}, "Fix the retry counter in the queue", True),
        ({"mockup_first": False}, "Add a new page for budgets", False),
        ({}, "Fix the padding of the Save button", False),
        ({}, "Add a new page for budgets with a summary card", True),
        ({}, "Redesign the morning report card", True),
        ({}, "Show the morning report card as a mockup first", True),
        ({}, "Fix the retry counter in the queue worker", False),
        (
            {},
            "Tidy the inbox layout\nTouch apps/web/src/a/A.tsx, apps/web/src/b/B.tsx and "
            "apps/web/src/c/C.tsx",
            True,
        ),
    ],
)
def test_wants_mockup(props, instruction, wanted):
    assert (ui_mockup.wants_mockup(props, instruction) is not None) is wanted


def test_availability_names_why_not(monkeypatch):
    monkeypatch.setattr(sandbox, "enabled", lambda: True)
    assert ui_mockup.availability(None) == (None, "this project has no design_system")
    # Not Astryx: the preview path, which renders with the project's dev server.
    ds, why = ui_mockup.availability({"kind": "shadcn", "ui_root": "src"})
    assert ds is None and "no ui_recipe" in why
    recipe = {"dev_command": "npm run dev", "base_url": "http://127.0.0.1:4199",
              "routes": [{"name": "home", "path": "/"}]}  # fmt: skip
    ds, why = ui_mockup.availability({"kind": "shadcn", "ui_root": "src"}, recipe)
    assert ds is not None and why == "" and ui_mockup.path_of(ds) == ui_mockup.PATH_PREVIEW
    ds, why = ui_mockup.availability({"kind": "shadcn", "ui_root": "src"}, {"routes": 1})
    assert ds is None and "ui_recipe is invalid" in why
    assert ui_mockup.path_of(DS) == ui_mockup.PATH_ASTRYX
    ds, why = ui_mockup.availability(DS)
    assert ds is not None and why == ""
    monkeypatch.setattr(settings, "driver_ui_mockup_enabled", False)
    assert ui_mockup.availability(DS)[0] is None
    monkeypatch.setattr(settings, "driver_ui_mockup_enabled", True)
    monkeypatch.setattr(sandbox, "enabled", lambda: False)
    assert "sandbox" in ui_mockup.availability(DS)[1]


def test_paths_and_plan_follow_the_registry():
    page = ui_mockup.page_path(DS, TASK)
    assert page == "apps/web/src/mockups/lg-1234abcd.tsx"
    assert ui_mockup.app_root(DS) == "apps/web"
    plan = ui_mockup.build_plan(DS, page, "Morning report")
    assert plan["page"] == "src/mockups/lg-1234abcd.tsx"
    assert plan["cwd"] == "/work/apps/web"
    assert plan["cli_version"] == settings.driver_ui_mockup_astryx_version
    assert plan["api_version"] == settings.driver_ui_mockup_api_version
    assert plan["widths"] == [390, 1440]
    flat = {"kind": "astryx", "ui_root": "src", "frame_path": "src/app/Frame.tsx"}
    assert ui_mockup.build_plan(flat, ui_mockup.page_path(flat, "x"), "t")["cwd"] == "/work"
    assert ui_mockup._frame_import(flat, ui_mockup.page_path(flat, "x")) == "../app/Frame"


def test_instruction_asks_for_one_page_and_carries_the_reason():
    page = ui_mockup.page_path(DS, TASK)
    text = ui_mockup.mockup_instruction("Redesign the card", DS, page)
    assert f"`{page}`" in text and 'from "./MockupFrame"' in text
    assert "Change NO other file" in text and "Redesign the card" in text
    again = ui_mockup.mockup_instruction(
        "Redesign the card", DS, page, {"reason": "too much padding"}
    )
    assert "too much padding" in again


# ── Rendering result ──────────────────────────────────────────────────


def test_parse_result_reads_html_shots_and_landmarks():
    rendered, why = ui_mockup.parse_result(_result_line())
    assert why == "" and rendered is not None
    assert rendered.html == HTML and set(rendered.shots) == {390, 1440}
    assert rendered.landmarks["390"][0]["text"] == "Morning report"


@pytest.mark.parametrize(
    ("line", "needle"),
    [
        ("nothing", "printed no result"),
        (_result_line(ok=False, error="astryx CLI 0.8.0 answered; pinned to 0.7.17"), "0.8.0"),
        (_result_line(shots=[{"width": 390, "png": _b64(PNG)}]), "phone and desktop"),
        (_result_line(html=_b64(b"<html>not astryx</html>")), "no Astryx HTML"),
    ],
)
def test_parse_result_refuses(line, needle):
    rendered, why = ui_mockup.parse_result(line)
    assert rendered is None and needle in why


async def test_render_without_a_page_is_a_reason(tmp_path):
    rendered, why = await ui_mockup.render(tmp_path, {}, DS, "apps/web/src/mockups/x.tsx", "t")
    assert rendered is None and "wrote no mockup page" in why


async def test_render_runs_the_pinned_export_in_the_ui_sandbox(tmp_path, monkeypatch):
    page = tmp_path / "apps/web/src/mockups/lg-1234abcd.tsx"
    page.parent.mkdir(parents=True)
    page.write_text("export default function P() { return null }")
    seen: dict[str, Any] = {}

    async def fake_run(argv, workdir, **kw):
        plan_dir = next(h for h, c in kw["extra_ro"].items() if c == "/ui-plan")
        seen["plan"] = json.loads((Path(plan_dir) / "plan.json").read_text())
        seen["image"], seen["argv"] = kw["image"], argv
        return SimpleNamespace(stdout=_result_line(), stderr="", returncode=0)

    async def no_deps(_w, _c):
        return {}

    monkeypatch.setattr(sandbox, "run", fake_run)
    monkeypatch.setattr(ui_mockup, "_deps", no_deps)
    rendered, why = await ui_mockup.render(
        tmp_path, {}, DS, "apps/web/src/mockups/lg-1234abcd.tsx", "Card"
    )
    assert rendered is not None, why
    assert seen["image"] == settings.verifier_sandbox_ui_image
    assert "mockup.cjs" in seen["argv"][-1]
    assert seen["plan"]["page"] == "src/mockups/lg-1234abcd.tsx"


# ── Comparing ─────────────────────────────────────────────────────────


def test_compare_landmarks_counts_missing_and_order():
    mock = [
        {"role": "heading", "text": "Morning report"},
        {"role": "heading", "text": "Needs you"},
        {"role": "button", "text": "History"},
        {"role": "div", "text": "ignored"},
    ]
    same = [
        {"role": "heading", "text": "Morning  report", "y": 0},
        {"role": "heading", "text": "Needs you", "y": 50},
        {"role": "button", "text": "History", "y": 5},
    ]
    match = ui_mockup.compare_landmarks(mock, same)
    assert match["matched"] == 3 and match["total"] == 3 and match["heading_order_kept"]
    swapped = [{"role": "heading", "text": "Needs you", "y": 0},
               {"role": "heading", "text": "Morning report", "y": 50}]  # fmt: skip
    match = ui_mockup.compare_landmarks(mock, swapped)
    assert match["matched"] == 2 and not match["heading_order_kept"]
    assert 'button "History"' in match["missing"][0] and "different order" in match["line"]
    assert ui_mockup.compare_landmarks([], same) is None
    assert ui_mockup.compare_landmarks(mock, []) is None


def test_ui_geometry_compares_only_phone_renders():
    mock = [{"role": "heading", "text": "A"}]
    renders = [
        {"width": 1440, "landmarks": [{"role": "heading", "text": "A", "y": 0}]},
        {"width": 390, "landmarks": [{"role": "heading", "text": "B", "y": 0}]},
    ]
    assert ui_geometry.mockup_match(mock, renders)["matched"] == 0
    assert ui_geometry.mockup_match(None, renders) is None
    plan = ui_geometry.build_plan(
        {"base_url": "http://x", "auth": {"local_storage": {}, "cookies": []}},
        [{"name": "r", "path": "/", "steps": [], "wait_for": None}],
        mode="check",
        landmarks=True,
    )
    assert plan["landmarks"] is True


def test_approved_block_carries_landmarks_and_source():
    state = {"page": "a/mockups/lg-1.tsx", "landmarks": {"390": [{"role": "heading", "text": "X"}]}}
    block = ui_mockup.approved_block(state, "export default () => null")
    assert "APPROVED MOCKUP" in block and "- heading: X" in block
    assert "export default () => null" in block and "a/mockups/lg-1.tsx" in block


# ── Approval: owner only, reason required ─────────────────────────────


def _service(appr, monkeypatch):
    class Sess:
        async def get(self, _model, _pk):
            return appr

        async def flush(self):
            return None

    service = svc_mod.ApprovalService(Sess())

    async def no_claim(_appr):
        return None

    monkeypatch.setattr(service, "_claim", no_claim)
    monkeypatch.setattr(svc_mod, "_check_execution", lambda *a: None)
    return service


def _approval(**over):
    base = {
        "id": uuid.uuid4(),
        "tenant_id": "t",
        "status": "pending",
        "kind": "ui_mockup",
        "payload": {"task_id": TASK, "revision": 0},
        "resolution_note": None,
        "resolved_by": None,
    }
    base.update(over)
    return SimpleNamespace(**base)


@pytest.mark.parametrize("decision_word", ["approve", "reject"])
async def test_a_delegate_cannot_decide_a_mockup(monkeypatch, decision_word):
    appr = _approval()
    service = _service(appr, monkeypatch)
    with pytest.raises(OwnerOnlyApprovalError, match="not delegated"):
        await service.resolve(
            "t", str(appr.id), decision_word, note="looks fine", decided_by="delegate"
        )
    assert appr.status == "pending" and "decided_by" not in appr.payload


async def test_a_reject_needs_a_reason(monkeypatch):
    appr = _approval()
    service = _service(appr, monkeypatch)
    with pytest.raises(svc_mod.ApprovalReasonRequiredError):
        await service.resolve("t", str(appr.id), "reject", note=" ", decided_by="owner")
    with pytest.raises(svc_mod.ApprovalReasonRequiredError):
        await service.resolve(
            "t", str(appr.id), "reject", note="(client said: someone)", decided_by="owner"
        )
    assert appr.status == "pending"


async def test_the_owner_decides_and_the_task_hears_it(monkeypatch):
    appr = _approval()
    service = _service(appr, monkeypatch)
    seen = {}

    async def fake_apply(session, tenant_id, a, approve):
        seen["approve"] = approve

    monkeypatch.setattr(svc_mod, "apply_decision", fake_apply)
    monkeypatch.setattr(service, "_serialize", lambda a: {"status": a.status})
    out = await service.resolve("t", str(appr.id), "reject", note="Too busy", decided_by="owner")
    assert out["status"] == "rejected" and seen["approve"] is False


# ── Applying the decision to the task ─────────────────────────────────


def _task(state: dict | None = None, status: str = "parked"):
    props = {"park": {"reason": "ui_mockup", "awaits_answer": True}, "triage": {"verdict": "ready"}}
    if state is not None:
        props["ui_mockup"] = state
    return SimpleNamespace(
        id=uuid.UUID(TASK), status=status, properties=props, status_history=[],
        error=None, started_at=None, completed_at=None,
    )  # fmt: skip


async def test_approve_unparks_to_the_front_of_the_queue():
    appr = _approval()
    task = _task({"state": "pending", "approval_id": str(appr.id)})
    state = await decision.apply_decision(FakeSession(task), "t", appr, True)
    assert state["state"] == ui_mockup.APPROVED
    assert task.status == "queued" and task.properties["start_now"] is True
    # A mockup park is not a triage answer: the next run keeps triage's verdict.
    assert "resumed_by_owner" not in task.properties["triage"]
    assert "park" not in task.properties
    assert "mockup approved" in appr.resolution_note


async def test_first_reject_makes_one_revision_with_the_reason():
    appr = _approval(resolution_note="Too much padding\n(client said: phone)")
    task = _task({"state": "pending", "approval_id": str(appr.id)})
    state = await decision.apply_decision(FakeSession(task), "t", appr, False)
    assert state["state"] == ui_mockup.REVISE and state["revision"] == 1
    assert state["reason"] == "Too much padding"
    assert task.status == "queued"


async def test_second_reject_dismisses_the_task(monkeypatch):
    appr = _approval(payload={"task_id": TASK, "revision": 1}, resolution_note="Still wrong")
    task = _task({"state": "pending", "approval_id": str(appr.id), "reasons": ["first"]})
    logged = {}

    async def fake_record(session, tenant_id, task_id, what, **kw):
        logged.update(what=what, **kw)

    monkeypatch.setattr(outcome_log, "record_decision", fake_record)
    state = await decision.apply_decision(FakeSession(task), "t", appr, False)
    assert state["state"] == ui_mockup.DISMISSED and state["reasons"] == ["first", "Still wrong"]
    assert task.status == "cancelled" and task.properties["dismissed"]["decided_by"] == "owner"
    assert "park" not in task.properties
    assert logged == {"what": "dismissed", "decided_by": "owner", "note": "Still wrong"}


async def test_an_older_mockup_approval_leaves_the_task_alone():
    appr = _approval()
    task = _task({"state": "pending", "approval_id": str(uuid.uuid4())})
    assert await decision.apply_decision(FakeSession(task), "t", appr, True) is None
    assert task.status == "parked"


def test_a_mockup_park_is_a_parked_status():
    result = mockup_step.park_result({"approval_id": "a"}, "Waiting")
    assert dev_tasks.final_status(result) == dev_tasks.PARKED
    assert result.metadata["park"]["awaits_answer"] is True
    assert result.metadata["park"]["reason"] == ui_mockup.PARK_REASON


def test_approval_detail_says_who_decides_and_what_reject_does():
    first = mockup_step.approval_detail({"revision": 0}, "a new page")
    assert "one more mockup" in first and "delegates cannot" in first
    last = mockup_step.approval_detail({"revision": 1, "reason": "busy"}, "a new page")
    assert "dismissed" in last and "busy" in last


# ── The dispatcher step ───────────────────────────────────────────────


class _Gate(mockup_step.MockupMixin):
    """MockupMixin with the dispatcher's collaborators faked."""

    def __init__(self, props, saved, drive_ok=True, rendered=True):
        self.props, self.saved, self.drive_ok, self.rendered = props, saved, drive_ok, rendered
        self.filed = None
        self.resets = 0
        self.emitted = []
        self._session_factory = session_factory(FakeSession(None))

    async def _task_properties(self, run):
        return self.props

    async def _save_mockup_state(self, run, state):
        self.saved.append(state)

    def _mockup_event(self, run, text, **data):
        self.saved.append({"event": text})

    def _reset_worktree(self, run):
        self.resets += 1

    async def _drive(self, run, driver, packet, workdir, *, attempt, book_first):
        self.instruction_seen = packet.instruction
        (Path(workdir) / ui_mockup.page_path(DS, run.task_id)).parent.mkdir(
            parents=True, exist_ok=True
        )
        (Path(workdir) / ui_mockup.page_path(DS, run.task_id)).write_text("page")
        return DriverResult(success=self.drive_ok, error=None if self.drive_ok else "boom"), 1

    async def _book_spend(self, run, result, *, governor_too):
        return None

    async def _end_transaction(self, session):
        return None

    async def _emit(self, event, payload):
        self.emitted.append(payload)

    async def _file_mockup_approval(self, run, record, rendered):
        self.filed = record
        return {"approval_id": "appr-1", "title": "T", "detail": "D",
                "state": {**record, "approval_id": "appr-1"}}  # fmt: skip


def _run(tmp_path, instruction="Redesign the morning report card", ds=DS):
    return SimpleNamespace(
        tenant_id="t", task_id=TASK, instruction=instruction, task_type="code_change",
        continuation_round=0, seed=None, handoff=None, spec_first=False, worktree=tmp_path,
        workdir=tmp_path, driver=SimpleNamespace(name="claude_code"), session=None,
        packet=SimpleNamespace(instruction=instruction, project_context={"design_system": ds}),
        result=None, mockup_halted=False, mockup_landmarks=None,
    )  # fmt: skip


async def test_gate_without_a_design_system_says_unavailable_and_proceeds(tmp_path, monkeypatch):
    monkeypatch.setattr(sandbox, "enabled", lambda: True)
    saved: list = []
    run = _run(tmp_path, ds=None)
    assert await _Gate({}, saved)._mockup_gate(run) is False
    assert saved[0]["state"] == ui_mockup.UNAVAILABLE
    assert saved[0]["why"] == "mockup unavailable: this project has no design_system"
    assert run.packet.instruction == run.instruction and not run.mockup_halted


async def test_gate_small_ui_change_is_left_alone(tmp_path):
    saved: list = []
    run = _run(tmp_path, instruction="Fix the padding of the Save button")
    assert await _Gate({}, saved)._mockup_gate(run) is False
    assert saved == []


async def test_gate_makes_files_and_parks(tmp_path, monkeypatch):
    monkeypatch.setattr(sandbox, "enabled", lambda: True)

    async def fake_render(workdir, ctx, ds, page, title):
        return ui_mockup.parse_result(_result_line())

    monkeypatch.setattr(ui_mockup, "render", fake_render)
    gate = _Gate({}, [])
    run = _run(tmp_path)
    assert await gate._mockup_gate(run) is True
    assert "MOCKUP FIRST" in gate.instruction_seen
    assert run.packet.instruction == run.instruction  # restored for nothing else to see
    assert gate.filed["state"] == ui_mockup.PENDING and gate.filed["source"] == "page"
    assert run.mockup_halted and dev_tasks.final_status(run.result) == dev_tasks.PARKED
    assert gate.emitted[0]["kind"] == "ui_mockup" and gate.resets == 1


async def test_gate_proceeds_when_the_export_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(sandbox, "enabled", lambda: True)

    async def refused(workdir, ctx, ds, page, title):
        return None, "export refused: ERR_RENDER_NOT_ASTRYX"

    monkeypatch.setattr(ui_mockup, "render", refused)
    saved: list = []
    gate = _Gate({}, saved)
    run = _run(tmp_path)
    assert await gate._mockup_gate(run) is False
    failed = [s for s in saved if s.get("state") == ui_mockup.FAILED][0]
    assert "ERR_RENDER_NOT_ASTRYX" in failed["why"] and gate.resets == 1
    assert not run.mockup_halted


async def test_gate_revision_carries_the_owner_reason(tmp_path, monkeypatch):
    monkeypatch.setattr(sandbox, "enabled", lambda: True)

    async def fake_render(workdir, ctx, ds, page, title):
        return ui_mockup.parse_result(_result_line())

    monkeypatch.setattr(ui_mockup, "render", fake_render)
    props = {"ui_mockup": {"state": "revise", "revision": 1, "reason": "less padding",
                           "why": "a new page or a redesign"}}  # fmt: skip
    gate = _Gate(props, [])
    run = _run(tmp_path, instruction="Fix the counter")  # not wanted on its own
    assert await gate._mockup_gate(run) is True
    assert "less padding" in gate.instruction_seen and gate.filed["revision"] == 1


async def test_gate_pending_reparks_without_a_driver_call(tmp_path):
    gate = _Gate({"ui_mockup": {"state": "pending", "approval_id": "a"}}, [])
    run = _run(tmp_path)
    assert await gate._mockup_gate(run) is True
    assert not hasattr(gate, "instruction_seen")
    assert run.result.metadata["park"]["approval_id"] == "a"


async def test_gate_approved_puts_the_mockup_in_the_packet(tmp_path, monkeypatch):
    monkeypatch.setattr(sandbox, "enabled", lambda: True)

    async def html_of(session, tenant_id, task_id):
        return HTML

    async def restore(workdir, ctx, ds, html):
        return "export default function Restored() {}", {"edited": False}

    monkeypatch.setattr(ui_mockup, "html_of", html_of)
    monkeypatch.setattr(ui_mockup, "restore_source", restore)
    marks = [{"role": "heading", "text": "Morning report"}]
    props = {"ui_mockup": {"state": "approved", "landmarks": {"390": marks}, "source": "old"}}
    run = _run(tmp_path)
    assert await _Gate(props, [])._mockup_gate(run) is False
    assert "function Restored" in run.packet.instruction and "old" not in run.packet.instruction
    assert run.mockup_landmarks == marks


@pytest.mark.parametrize(
    "over",
    [{"spec_first": True}, {"continuation_round": 1}, {"task_type": "plan"}, {"worktree": None}],
)
async def test_gate_skips_runs_it_does_not_apply_to(tmp_path, over):
    run = _run(tmp_path)
    for k, v in over.items():
        setattr(run, k, v)
    gate = _Gate({"mockup_first": True}, [])
    assert await gate._mockup_gate(run) is False


# ── API ───────────────────────────────────────────────────────────────


async def test_api_maps_a_missing_reason_to_422(monkeypatch):
    from fastapi import HTTPException

    from life_graph.api import approvals as api

    class Svc:
        def __init__(self, session):
            pass

        async def resolve(self, *a, **k):
            raise svc_mod.ApprovalReasonRequiredError("Rejecting a ui_mockup needs a reason.")

    monkeypatch.setattr(api, "ApprovalService", Svc)
    with pytest.raises(HTTPException) as exc:
        await api._resolve("a", "reject", None, "t", FakeSession(None), decider="owner")
    assert exc.value.status_code == 422


@pytest.mark.parametrize(
    ("kind", "status", "csp"),
    [("mockup_html", 200, True), ("mockup", 200, False), ("screenshot", 404, False)],
)
async def test_mockup_file_endpoint_serves_only_mockup_kinds(monkeypatch, kind, status, csp):
    from fastapi import HTTPException

    from life_graph.api import drivers as api
    from life_graph.services.dev import ui_artifacts

    row = SimpleNamespace(
        kind=kind, data=b"x", content_type="text/html" if kind == "mockup_html" else "image/png",
        sha256="s",
    )  # fmt: skip

    async def fake_get(session, tenant_id, task_id, artifact_id):
        return row

    monkeypatch.setattr(ui_artifacts, "get", fake_get)
    monkeypatch.setattr(api, "async_session", session_factory(FakeSession(None)))
    monkeypatch.setattr(api, "get_current_tenant_id", lambda: "t")
    if status == 404:
        with pytest.raises(HTTPException) as exc:
            await api.get_dev_task_mockup_file(TASK, str(uuid.uuid4()))
        assert exc.value.status_code == 404
        return
    resp = await api.get_dev_task_mockup_file(TASK, str(uuid.uuid4()))
    assert resp.status_code == 200
    assert ("sandbox" in resp.headers.get("content-security-policy", "")) is csp

"""``ui-check`` in the agent's run (services/dev/ui_inrun.py, ui_check/cli.py).

race-app docs/research/2026-12-02-ui-capability-r2, wave 1 item 3. Unit tests
for who gets it, what is staged and mounted and how screenshots are cleaned
up; then, with docker and the claude-driver image, the CLI itself against the
ui_geometry fixture app -- including the proof that the browser refuses every
request that is not to the dev server, while the network around it is open.
"""

from __future__ import annotations

import dataclasses
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from life_graph.config import settings
from life_graph.services.dev import sandbox, task_runtime, ui_inrun
from life_graph.services.dev.ui_check import cli, findings

REPO = Path(__file__).resolve().parents[2]
FIXTURE = REPO / "tests" / "fixtures" / "ui_geometry"
RECIPE = {
    "dev_command": "node server.cjs . 4321",
    "base_url": "http://127.0.0.1:4321",
    "wait_for": "main",
    "routes": [{"name": "settings", "path": "/"}],
}
UI_TASK = "Make the settings page's Save button clearer"
CTX = {"ui_recipe": RECIPE}


@pytest.fixture
def task_mode(monkeypatch):
    monkeypatch.setattr(settings, "driver_claude_sandbox", "task")
    monkeypatch.setattr(settings, "driver_ui_check_enabled", True)


# ── who gets it ───────────────────────────────────────────


def test_a_ui_task_of_a_project_with_a_recipe_gets_it(task_mode):
    staged = ui_inrun.recipe_for("claude_code", UI_TASK, CTX)
    # The registry's recipe, plus the design-quality modes resolved for the project.
    assert staged is not None and set(staged["quality"]["rules"]) and staged["quality"]
    assert {k: v for k, v in staged.items() if k != "quality"} == RECIPE


@pytest.mark.parametrize(
    ("driver", "instruction", "ctx"),
    [
        ("codex", UI_TASK, CTX),  # the codex image has no browser
        ("claude_code", "Fix the retry loop in the sync worker", CTX),  # not a UI task
        ("claude_code", UI_TASK, {}),  # no recipe
        ("claude_code", UI_TASK, {"ui_recipe": {"base_url": "http://example.com"}}),  # invalid
        ("claude_code", UI_TASK, None),
    ],
)
def test_other_runs_do_not(task_mode, driver, instruction, ctx):
    assert ui_inrun.recipe_for(driver, instruction, ctx) is None


def test_not_outside_the_task_runtime_or_when_switched_off(task_mode, monkeypatch):
    monkeypatch.setattr(settings, "driver_claude_sandbox", "docker")
    assert ui_inrun.recipe_for("claude_code", UI_TASK, CTX) is None
    monkeypatch.setattr(settings, "driver_claude_sandbox", "task")
    monkeypatch.setattr(settings, "driver_ui_check_enabled", False)
    assert ui_inrun.recipe_for("claude_code", UI_TASK, CTX) is None


def test_the_note_tells_the_agent_to_run_it():
    assert "run `ui-check` to see measured UI findings while you work" in ui_inrun.NOTE


# ── what is staged and mounted ────────────────────────────


@pytest.fixture
def creds_root(tmp_path, monkeypatch):
    root = tmp_path / "driver-creds"
    monkeypatch.setattr(sandbox, "driver_creds_root", lambda: root)
    return root


def test_stage_holds_the_cli_and_the_registry_recipe_read_only(creds_root):
    dest = ui_inrun.stage(RECIPE)
    try:
        assert dest.parent == creds_root.resolve()
        names = sorted(p.name for p in dest.iterdir())
        assert names == [
            "check.cjs",
            "cli.py",
            "findings.py",
            "quality.cjs",
            "quality.py",
            "recipe.json",
            "ui_recipe.py",
        ]
        assert json.loads((dest / "recipe.json").read_text()) == RECIPE
        assert all(not os.access(p, os.W_OK) or os.geteuid() == 0 for p in dest.iterdir())
        assert (dest / "check.cjs").read_bytes() == (
            REPO / "life_graph/services/dev/ui_check/check.cjs"
        ).read_bytes()
    finally:
        ui_inrun.unstage(dest)
    assert not dest.exists()


def test_the_runtime_mounts_it_read_only_and_the_policy_accepts_it(
    creds_root, tmp_path, monkeypatch
):
    monkeypatch.setattr(sandbox, "allowed_bind_roots", lambda: (tmp_path.resolve(),))
    dest = ui_inrun.stage(RECIPE)
    work = tmp_path / "work"
    work.mkdir()
    req = task_runtime.RuntimeRequest(
        task_id="t1",
        tenant_id="ten",
        driver="claude_code",
        image="life-graph-claude-driver:test",
        command=("claude", "-p", "x"),
        workspace=work,
        ui_check=dest,
        git_metadata=False,
    )
    names = {
        "container": "lg-rt-x",
        "proxy": "lg-rt-egress-x",
        "network": f"{sandbox.RUNTIME_NETWORK_PREFIX}0123456789ab",
    }
    rt = task_runtime.DockerTaskRuntime(runner=None)
    try:
        spec = rt._driver_spec(req, names, {})
        bind = next(b for b in spec.binds if b.target == ui_inrun.TARGET)
        assert bind.read_only and bind.source == str(dest.resolve())
        plain = rt._driver_spec(dataclasses.replace(req, ui_check=None), names, {})
        assert all(b.target != ui_inrun.TARGET for b in plain.binds)
    finally:
        ui_inrun.unstage(dest)


def test_screenshots_are_removed_only_when_ui_check_wrote_them(tmp_path):
    shots = tmp_path / ".ui-check"
    shots.mkdir()
    (shots / "inbox-390-dark.png").write_bytes(b"png")
    assert ui_inrun.remove_shots(tmp_path) is False  # no marker: not ours
    (shots / ".lg-ui-check").write_text("x")
    assert ui_inrun.remove_shots(tmp_path) is True and not shots.exists()


def test_a_linked_shot_folder_is_never_followed(tmp_path):
    elsewhere = tmp_path / "src"
    elsewhere.mkdir()
    (elsewhere / ".lg-ui-check").write_text("x")
    (elsewhere / "keep.tsx").write_text("x")
    work = tmp_path / "work"
    work.mkdir()
    (work / ".ui-check").symlink_to(elsewhere)
    assert ui_inrun.remove_shots(work) is False
    assert (elsewhere / "keep.tsx").exists()


# ── the driver ────────────────────────────────────────────


@pytest.fixture
def driver_task_mode(task_mode, monkeypatch, creds_root):
    monkeypatch.setattr(settings, "driver_claude_code_auth", "oauth")
    monkeypatch.setattr(settings, "driver_claude_code_oauth_token", "sk-ant-oat01-" + "x" * 40)
    monkeypatch.setattr(settings, "driver_runtime_project_tools", False)


@pytest.mark.parametrize(
    ("instruction", "mounted"), [(UI_TASK, True), ("Fix the sync worker", False)]
)
async def test_the_driver_mounts_ui_check_for_ui_tasks_only(
    driver_task_mode, tmp_path, monkeypatch, instruction, mounted
):
    import uuid

    from life_graph.drivers.base import ContextPacket
    from life_graph.drivers.claude_code import ClaudeCodeDriver

    seen: dict = {}

    async def fake_run(req):
        seen["req"] = req
        seen["staged"] = sorted(p.name for p in req.ui_check.iterdir()) if req.ui_check else None
        # The agent took a screenshot during the run.
        (tmp_path / ".ui-check").mkdir()
        (tmp_path / ".ui-check" / ".lg-ui-check").write_text("x")
        return task_runtime.RuntimeOutcome(0, '{"result": "ok"}', "", {"runtime": "task"})

    monkeypatch.setattr(task_runtime.runtime, "run", fake_run)
    packet = ContextPacket(
        task_id=uuid.uuid4(),
        tenant_id="t1",
        task_type="code",
        instruction=instruction,
        project_context={"ui_recipe": RECIPE},
    )
    result = await ClaudeCodeDriver(binary="claude").dispatch(packet, tmp_path)
    req = seen["req"]
    if mounted:
        assert seen["staged"] and "recipe.json" in seen["staged"]
        assert req.tmp_size == settings.driver_ui_check_tmp_size
        prompt = req.command[req.command.index("--append-system-prompt") + 1]
        assert "REQUIRED" in prompt and "`ui-check`" in prompt
        settings_json = json.loads(req.command[req.command.index("--settings") + 1])
        hook = settings_json["hooks"]["Stop"][0]["hooks"][0]
        assert hook["command"] == "/usr/local/bin/ui-check --stop-gate"
        assert not req.ui_check.exists()  # unstaged after the run
        assert not (tmp_path / ".ui-check").exists()  # shots never reach the review
    else:
        assert req.ui_check is None and req.tmp_size == "512m"
        assert "--settings" not in req.command
    assert result.metadata.get("ui_check") is mounted


# ── the CLI's pieces ──────────────────────────────────────


def test_its_processes_get_no_proxy_variables(monkeypatch):
    for name in ("HTTP_PROXY", "https_proxy", "ALL_PROXY", "NO_PROXY"):
        monkeypatch.setenv(name, "http://lg-rt-egress-x:8080")
    env = cli.clean_env({"PORT": "4321"})
    assert not [k for k in env if k.lower().endswith("_proxy")]
    assert env["PORT"] == "4321"


def test_the_report_separates_new_from_known():
    new = [
        {
            "route": "inbox",
            "viewport": "390px dark",
            "check": "axe",
            "element": 'button "Save"',
            "size": "64x44px",
            "detail": "label-content-name-mismatch (serious): ...",
        }
    ]
    known = [{"route": "inbox", "viewport": "390px dark", "check": "tap_target"}] * 3
    text = cli.report(
        ["inbox"],
        new,
        known,
        compared=True,
        blocked=["fonts.example.com", "fonts.example.com"],
        shots=[".ui-check/inbox-390-dark.png"],
        aria=[("main on inbox at 390px dark", '- button "Save"')],
        seconds=4.2,
        memory_peak=2**30,
    )
    assert "New since the task started -- fix these (1):" in text
    assert "label-content-name-mismatch" in text
    assert "Known before this task" in text and "tap target too small 3" in text
    assert "refused requests that were not to the dev server: fonts.example.com" in text
    assert "container memory peak 1.0 GB" in text and "ARIA snapshot" in text


def test_the_plan_matches_the_verifiers_checks():
    from life_graph.services.dev import ui_geometry, ui_recipe

    recipe = ui_recipe.validate(RECIPE)
    ours = cli.build_plan(recipe, recipe["routes"], aria="main")
    theirs = ui_geometry.build_plan(recipe, recipe["routes"], mode="check")
    for key in ("base_url", "routes", "widths", "schemes", "local_storage", "allow", "mode"):
        assert ours[key] == theirs[key], key
    assert ours["aria"] == "main" and ours["shots"] is False


def test_findings_are_shared_with_the_verifier():
    from life_graph.services.dev import ui_geometry

    assert ui_geometry.format_findings is findings.format_findings
    assert ui_geometry.new_findings is findings.new_findings


# ── the Stop hook gate ─────────────────────────────────────


@pytest.fixture
def gate_repo(tmp_path, monkeypatch):
    work = tmp_path / "work"
    (work / "src").mkdir(parents=True)
    (work / "src" / "Card.tsx").write_text("export const A = 1;\n")
    _git(work, "init", "-q")
    _git(work, "add", ".")
    _git(work, "commit", "-qm", "base")
    state = tmp_path / "state"
    state.mkdir()
    monkeypatch.setattr(cli, "WORK", work)
    monkeypatch.setattr(cli, "STATE", state)
    from life_graph.services.dev import ui_recipe

    return work, state, ui_recipe.validate(RECIPE)


def test_the_gate_lets_a_run_without_ui_changes_finish(gate_repo):
    _work, _state, recipe = gate_repo
    assert cli.stop_gate(recipe, "{}") == 0


def test_the_gate_sends_an_unchecked_ui_change_back_once(gate_repo, capsys):
    work, state, recipe = gate_repo
    (work / "src" / "Card.tsx").write_text("export const A = 2;\n")
    assert cli.stop_gate(recipe, '{"stop_hook_active": false}') == 2
    assert "Run `ui-check` now" in capsys.readouterr().err
    # The CLI already sent it back once: never a loop.
    assert cli.stop_gate(recipe, '{"stop_hook_active": true}') == 0
    # Checked in this exact state: it may finish.
    fp = cli.fingerprint(cli.changed_files())
    (state / "calls.jsonl").write_text(json.dumps({"fingerprint": fp}) + "\n")
    assert cli.stop_gate(recipe, "{}") == 0
    # Edited again after the check: back to unchecked.
    (work / "src" / "Card.tsx").write_text("export const A = 3;\n")
    os.utime(work / "src" / "Card.tsx", (1, 1))
    assert cli.stop_gate(recipe, "{}") == 2


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_the_route_guard_lets_only_loopback_through():
    script = (
        "const m=require(process.argv[1]);"
        "console.log(JSON.stringify(process.argv.slice(2).map((u)=>m.isLoopback(u))))"
    )
    urls = [
        "http://127.0.0.1:4199/",
        "http://localhost:5173/@vite/client",
        "ws://127.0.0.1:4199/hmr",
        "http://example.com/",
        "https://api.anthropic.com/v1/messages",
        "http://lg-rt-egress-x:8080/",
        "http://10.0.0.5/",
        "http://127.0.0.1.nip.io/",
        "file:///etc/passwd",
    ]
    out = subprocess.run(
        ["node", "-e", script, str(REPO / "life_graph/services/dev/ui_check/check.cjs"), *urls],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert json.loads(out) == [True, True, True, False, False, False, False, False, False]


def test_the_image_carries_the_verifier_ui_pins():
    driver = (REPO / "docker/claude-driver/Dockerfile").read_text()
    ui = (REPO / "docker/verifier-ui/Dockerfile").read_text()
    pw = next(ln for ln in ui.splitlines() if ln.startswith("FROM mcr.microsoft.com/playwright"))
    assert pw.split()[1] in driver
    npm = next(ln for ln in ui.splitlines() if "npm install" in ln).split("--omit=dev")[1]
    assert npm.split("&&")[0].strip(" \\\n") in driver
    assert "COPY ui-check /usr/local/bin/ui-check" in driver


# ── the CLI in the driver image (docker) ──────────────────

_SCRIPT = r"""
set -e
cd /work
IP=$(hostname -i | awk '{print $1}')
mkdir -p /tmp/ext
(cd /tmp/ext && python3 -m http.server --bind "$IP" 4555 > /tmp/ext.log 2>&1 &)
sed "s/EXTERNAL/$IP:4555/" external.tmpl > index.html
for i in $(seq 1 50); do curl -s -o /dev/null "http://$IP:4555/" && break; sleep 0.1; done
echo "CONTROL_HITS=$(grep -c 'HTTP/1' /tmp/ext.log)"
# The task runtime's proxy variables, pointed at the "external" server: if anything
# used them, the server would see it.
export HTTP_PROXY="http://$IP:4555" HTTPS_PROXY="http://$IP:4555"
export http_proxy="$HTTP_PROXY" https_proxy="$HTTPS_PROXY"
echo "=== CALL 1"; ui-check
echo "=== CALL 2"; ui-check settings --aria main --shot
echo "=== MISMATCH"; cp mismatch.html index.html; ui-check
echo "EXTERNAL_HITS=$(grep -c 'HTTP/1' /tmp/ext.log)"
"""


def _image() -> str:
    return os.environ.get("LG_TEST_CLAUDE_DRIVER_IMAGE") or settings.driver_claude_sandbox_image


def _image_present(image: str) -> bool:
    try:
        res = subprocess.run(
            [
                "docker",
                "run",
                "--rm",
                "--entrypoint",
                "test",
                image,
                "-x",
                "/usr/local/bin/ui-check",
            ],
            capture_output=True,
            timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return res.returncode == 0


@pytest.fixture
def driver_image():
    image = _image()
    if shutil.which("docker") is None or not _image_present(image):
        pytest.skip(f"{image} with ui-check not built (docker/claude-driver/build.sh)")
    return image


def _git(root: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.email=t@example.com", "-c", "user.name=t", *args],
        cwd=root,
        check=True,
        capture_output=True,
    )


def test_ui_check_in_the_driver_image_refuses_every_external_request(
    driver_image, tmp_path, creds_root
):
    """The browser in the agent's container reaches the dev server and nothing else.

    The container here has an open network (unlike a task's, whose only way out is the
    egress proxy) and an "external" server on its own non-loopback address that it can
    reach (the control request). The page under test fetches, loads an image and a
    stylesheet, opens a WebSocket and sends a beacon to it and to example.com, with the
    proxy variables pointed at it. ui-check must report every one refused, and the
    external server must see no request but the control.
    """
    work = tmp_path / "work"
    work.mkdir()
    shutil.copy(FIXTURE / "server.cjs", work / "server.cjs")
    shutil.copy(FIXTURE / "fixed" / "index.html", work / "index.html")
    _git(work, "init", "-q")
    _git(work, "add", ".")
    _git(work, "commit", "-qm", "base")
    shutil.copy(FIXTURE / "external" / "index.html", work / "external.tmpl")
    shutil.copy(FIXTURE / "mismatch" / "index.html", work / "mismatch.html")
    stage = ui_inrun.stage(RECIPE)
    script = tmp_path / "run.sh"
    script.write_text(_SCRIPT)
    try:
        proc = subprocess.run(
            [
                "docker", "run", "--rm",
                "--user", f"{os.getuid()}:{os.getgid()}",
                "--read-only", "--cap-drop", "ALL",
                "--security-opt", "no-new-privileges:true",
                "--tmpfs", "/tmp:rw,nosuid,nodev,exec,size=2g,mode=1777",
                "--memory", "4g", "--memory-swap", "4g", "--pids-limit", "512",
                "-e", "HOME=/tmp",
                "-v", f"{work}:/work",
                "-v", f"{stage}:{ui_inrun.TARGET}:ro",
                "-v", f"{script}:/run.sh:ro",
                "--entrypoint", "bash", driver_image, "/run.sh",
            ],
            capture_output=True,
            text=True,
            timeout=600,
        )  # fmt: skip
    finally:
        ui_inrun.unstage(stage)
    out = proc.stdout
    assert proc.returncode == 0, out + proc.stderr
    assert "CONTROL_HITS=1" in out, out  # the external server was reachable
    assert "EXTERNAL_HITS=1" in out, out  # ...and the browser never reached it
    call1 = out.split("=== CALL 1")[1].split("=== CALL 2")[0]
    assert "refused requests that were not to the dev server" in call1, call1
    assert "4555" in call1 and "example.com" in call1, call1
    assert "No new layout or accessibility problems" in call1, call1
    call2 = out.split("=== CALL 2")[1].split("=== MISMATCH")[0]
    assert 'button "Save"' in call2 and "[box=" in call2, call2  # ARIA with boxes
    assert ".ui-check/settings-390-dark.png" in call2, call2
    mismatch = out.split("=== MISMATCH")[1]
    assert "New since the task started -- fix these" in mismatch, mismatch
    assert "label-content-name-mismatch" in mismatch, mismatch
    assert (work / ".ui-check" / "settings-390-dark.png").read_bytes()[:4] == b"\x89PNG"
    assert ui_inrun.remove_shots(work) and not (work / ".ui-check").exists()

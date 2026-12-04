"""Sandbox image health and bounded self-rebuild (services/sandbox_images.py).

On 2026-11-29 all four locally built sandbox images vanished overnight and
/health still said healthy. Every test here drives a fake docker/git runner:
no real image is inspected, built or removed.
"""

from __future__ import annotations

import io
import tarfile
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from life_graph.config import settings
from life_graph.services import sandbox_images as si

NOW = datetime(2026, 11, 30, 1, 0, tzinfo=UTC)
DRIVER = "life-graph-claude-driver:2725d12-cli2.1.328"
EGRESS = "life-graph-sandbox-egress:6ce846a"
VERIFIER = "life-graph-verifier:py3.12-821beec"
NODE = "life-graph-verifier:node22-2725d12"
UI = "life-graph-verifier:ui-2725d12"
QUALITY = "life-graph-verifier:quality-2725d12"


@pytest.fixture(autouse=True)
def _prod_like(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "driver_claude_sandbox", "task")
    monkeypatch.setattr(settings, "verifier_sandbox", "docker")
    monkeypatch.setattr(settings, "driver_claude_sandbox_image", DRIVER)
    monkeypatch.setattr(settings, "driver_runtime_egress_image", EGRESS)
    monkeypatch.setattr(settings, "verifier_sandbox_image", VERIFIER)
    monkeypatch.setattr(settings, "verifier_sandbox_node_image", NODE)
    monkeypatch.setattr(settings, "verifier_sandbox_ui_image", UI)
    monkeypatch.setattr(settings, "verifier_sandbox_quality_image", QUALITY)
    monkeypatch.setattr(settings, "sandbox_images_state_dir", str(tmp_path / "state"))
    monkeypatch.setattr(settings, "sandbox_images_auto_rebuild", True)
    monkeypatch.setattr(settings, "sandbox_images_check_enabled", True)
    monkeypatch.setattr(si, "_direct", None)


def _tar_bytes() -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tar:
        data = b"FROM scratch\n"
        info = tarfile.TarInfo("docker/verifier/Dockerfile")
        info.size = len(data)
        tar.addfile(info, io.BytesIO(data))
    return buf.getvalue()


class FakeDocker:
    """Images present in a set; git knows some commits; builds may fail."""

    def __init__(self, present=(), *, commits=("2725d12", "6ce846a", "821beec"), build_ok=True):
        self.present = set(present)
        self.commits = set(commits)
        self.build_ok = build_ok
        self.calls: list[tuple[list[str], str | None]] = []
        self.daemon_up = True

    async def __call__(self, argv, *, timeout, cwd=None):
        self.calls.append((argv, cwd))
        if argv[:3] == ["docker", "image", "inspect"]:
            if not self.daemon_up:
                return si.RunResult(1, "", "Cannot connect to the Docker daemon")
            image = argv[-1]
            if image in self.present:
                return si.RunResult(0, "sha256:abc\n", "")
            return si.RunResult(1, "", f"Error: No such image: {image}")
        if argv[0] == "git" and "rev-parse" in argv:
            sha = argv[-1].split("^")[0]
            return (
                si.RunResult(0, sha + "0" * (40 - len(sha)) + "\n", "")
                if sha in self.commits
                else si.RunResult(1, "", "")
            )
        if argv[0] == "git" and "archive" in argv:
            Path(argv[argv.index("-o") + 1]).write_bytes(_tar_bytes())
            return si.RunResult(0, "", "")
        if argv[:2] == ["docker", "build"] or argv[:2] == ["bash", "docker/claude-driver/build.sh"]:
            if not self.build_ok:
                return si.RunResult(1, "", "ERROR: failed to solve")
            tag = argv[argv.index("-t") + 1] if "-t" in argv else argv[-1]
            self.present.add(tag)
            return si.RunResult(0, "", "")
        raise AssertionError(f"unexpected command {argv}")

    def builds(self):
        return [
            a
            for a, _ in self.calls
            if a[:2] in (["docker", "build"], ["bash", "docker/claude-driver/build.sh"])
        ]


class Notes:
    def __init__(self):
        self.sent: list[tuple[str, str, str]] = []

    async def __call__(self, kind, title, body):
        self.sent.append((kind, title, body))


# ── parsing and configuration ──


@pytest.mark.parametrize(
    ("image", "sha"),
    [
        (DRIVER, "2725d12"),
        (EGRESS, "6ce846a"),
        (VERIFIER, "821beec"),
        (NODE, "2725d12"),
        ("registry.local:5000/life-graph-verifier:py3.12-821beec", "821beec"),
        ("life-graph-claude-driver:latest", None),
        ("life-graph-sandbox-egress:dev", None),
        ("life-graph-verifier", None),
    ],
)
def test_parse_sha(image, sha):
    assert si.parse_sha(image) == sha


def test_configured_follows_the_sandbox_settings(monkeypatch):
    assert [s.role for s in si.configured()] == [
        "claude_driver",
        "egress",
        "verifier",
        "verifier_node",
        "verifier_ui",
        "verifier_quality",
    ]
    monkeypatch.setattr(settings, "driver_claude_sandbox", "none")
    assert [s.role for s in si.configured()] == [
        "egress",
        "verifier",
        "verifier_node",
        "verifier_ui",
        "verifier_quality",
    ]
    monkeypatch.setattr(settings, "verifier_sandbox", "none")
    assert si.configured() == []


# ── check ──


@pytest.mark.asyncio
async def test_check_healthy_when_all_present():
    state = await si.check(FakeDocker([DRIVER, EGRESS, VERIFIER, NODE, UI, QUALITY]), now=NOW)
    assert state["status"] == "healthy"
    assert state["missing"] == []
    assert state["total"] == 6


@pytest.mark.asyncio
async def test_check_degraded_names_the_missing_image():
    state = await si.check(FakeDocker([DRIVER, EGRESS, VERIFIER, UI, QUALITY]), now=NOW)
    assert state["status"] == "degraded"
    assert state["missing"] == [NODE]
    assert state["images"]["verifier_node"] == {"image": NODE, "present": False}


@pytest.mark.asyncio
async def test_check_docker_unreachable_is_degraded_with_an_error():
    fake = FakeDocker()
    fake.daemon_up = False
    state = await si.check(fake, now=NOW)
    assert state["status"] == "degraded"
    assert "docker unreachable" in state["error"]


@pytest.mark.asyncio
async def test_check_disabled_without_a_sandbox(monkeypatch):
    monkeypatch.setattr(settings, "driver_claude_sandbox", "none")
    monkeypatch.setattr(settings, "verifier_sandbox", "none")
    fake = FakeDocker()
    state = await si.check(fake, now=NOW)
    assert state["status"] == "disabled"
    assert fake.calls == []


# ── ensure: rebuild ──


@pytest.mark.asyncio
async def test_missing_image_is_rebuilt_from_its_tag_commit_and_notified(tmp_path):
    fake = FakeDocker([DRIVER, EGRESS, NODE, UI, QUALITY])
    notes = Notes()
    state = await si.ensure(fake, notes, now=NOW, root=tmp_path, repo=tmp_path)
    assert state["status"] == "healthy"
    [build] = fake.builds()
    assert build[:6] == ["docker", "build", "--label", "life-graph.keep=true", "-t", VERIFIER]
    assert build[-1] == "docker/verifier"
    archive = next(a for a, _ in fake.calls if "archive" in a)
    assert archive[-1].startswith("821beec")
    assert [t for _, t, _ in notes.sent] == [f"Sandbox image rebuilt: {VERIFIER}"]
    assert state["rebuilds"][VERIFIER]["ok"] is True
    # the build ran in the extracted archive, which is cleaned up afterwards
    cwd = next(c for a, c in fake.calls if a[:2] == ["docker", "build"])
    assert cwd and not Path(cwd).exists()


@pytest.mark.asyncio
async def test_driver_and_egress_use_their_own_build_recipes(tmp_path):
    fake = FakeDocker([VERIFIER, NODE, UI, QUALITY])
    await si.ensure(fake, Notes(), now=NOW, root=tmp_path, repo=tmp_path)
    builds = fake.builds()
    assert ["bash", "docker/claude-driver/build.sh", DRIVER] in builds
    egress = next(b for b in builds if EGRESS in b)
    assert egress[-3:] == ["-f", "Dockerfile.egress", "."]


@pytest.mark.asyncio
async def test_one_attempt_per_image_per_hour(tmp_path):
    fake = FakeDocker([DRIVER, EGRESS, NODE, UI, QUALITY], build_ok=False)
    notes = Notes()
    first = await si.ensure(fake, notes, now=NOW, root=tmp_path, repo=tmp_path)
    assert first["status"] == "degraded"
    assert first["missing"] == [VERIFIER]
    assert len(fake.builds()) == 1
    await si.ensure(fake, notes, now=NOW + timedelta(minutes=15), root=tmp_path, repo=tmp_path)
    await si.ensure(fake, notes, now=NOW + timedelta(minutes=45), root=tmp_path, repo=tmp_path)
    assert len(fake.builds()) == 1, "no second attempt within the hour"
    await si.ensure(fake, notes, now=NOW + timedelta(minutes=61), root=tmp_path, repo=tmp_path)
    assert len(fake.builds()) == 2
    # the same failure is notified once, not on every attempt
    assert [t for _, t, _ in notes.sent] == [f"Sandbox image rebuild failed: {VERIFIER}"]
    assert "nothing runs without the sandbox" in notes.sent[0][2]


@pytest.mark.asyncio
async def test_unparseable_tag_stays_degraded_and_notifies(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "verifier_sandbox_image", "life-graph-verifier:latest")
    fake = FakeDocker([DRIVER, EGRESS, NODE, UI, QUALITY])
    notes = Notes()
    state = await si.ensure(fake, notes, now=NOW, root=tmp_path, repo=tmp_path)
    assert state["status"] == "degraded"
    assert fake.builds() == []
    assert "names no commit" in notes.sent[0][2]


@pytest.mark.asyncio
async def test_unknown_commit_stays_degraded(tmp_path):
    fake = FakeDocker([DRIVER, EGRESS, NODE, UI, QUALITY], commits=())
    notes = Notes()
    state = await si.ensure(fake, notes, now=NOW, root=tmp_path, repo=tmp_path)
    assert state["status"] == "degraded"
    assert fake.builds() == []
    assert "is not in" in notes.sent[0][2]


@pytest.mark.asyncio
async def test_a_held_lock_means_no_rebuild(tmp_path):
    fake = FakeDocker([DRIVER, EGRESS, NODE, UI, QUALITY])
    with si.rebuild_lock(tmp_path, now=NOW) as held:
        assert held
        state = await si.ensure(fake, Notes(), now=NOW, root=tmp_path, repo=tmp_path)
    assert fake.builds() == []
    assert state["rebuild"] == "another rebuild is running"
    assert not (tmp_path / si.LOCK_FILE).exists()


def test_a_stale_lock_is_taken_over(tmp_path):
    lock = tmp_path / si.LOCK_FILE
    lock.write_text("123")
    old = (NOW - timedelta(hours=3)).timestamp()
    import os

    os.utime(lock, (old, old))
    with si.rebuild_lock(tmp_path, now=NOW) as held:
        assert held


@pytest.mark.asyncio
async def test_auto_rebuild_off_only_notifies(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "sandbox_images_auto_rebuild", False)
    fake = FakeDocker([DRIVER, EGRESS, NODE, UI, QUALITY])
    notes = Notes()
    state = await si.ensure(fake, notes, now=NOW, root=tmp_path, repo=tmp_path)
    assert state["status"] == "degraded"
    assert fake.builds() == []
    assert notes.sent[0][1] == f"Sandbox images missing: {VERIFIER}"


# ── /health view ──


@pytest.mark.asyncio
async def test_health_view_uses_a_fresh_worker_result_and_hides_errors():
    si.save_state(
        {
            "status": "degraded",
            "checked_at": (datetime.now(UTC) - timedelta(minutes=5)).isoformat(),
            "total": 4,
            "missing": [VERIFIER],
            "images": {},
            "rebuilds": {VERIFIER: {"at": "x", "ok": False, "error": "/home/someone/path"}},
            "attempts": {VERIFIER: "x"},
        }
    )
    fake = FakeDocker()
    view = await si.health_view(fake)
    assert view["status"] == "degraded"
    assert view["missing"] == [VERIFIER]
    assert view["source"] == "worker"
    assert "attempts" not in view
    assert view["rebuilds"][VERIFIER] == {"at": "x", "ok": False}
    assert fake.calls == []


@pytest.mark.asyncio
async def test_health_view_checks_directly_when_the_worker_is_silent():
    view = await si.health_view(FakeDocker([DRIVER, EGRESS, VERIFIER, NODE, UI, QUALITY]))
    assert view["status"] == "healthy"
    assert view["source"] == "api"


@pytest.mark.asyncio
async def test_health_endpoint_degrades_on_a_missing_image(monkeypatch):
    import httpx
    from httpx import ASGITransport

    from life_graph.main import app

    async def missing(*_a, **_k):
        return {"status": "degraded", "total": 4, "missing": [VERIFIER]}

    monkeypatch.setattr(si, "health_view", missing)
    transport = ASGITransport(app=app, raise_app_exceptions=False)
    async with httpx.AsyncClient(transport=transport, base_url="http://t") as c:
        r = await c.get("/health")
    body = r.json()
    assert body["checks"]["sandbox_images"]["missing"] == [VERIFIER]
    assert body["status"] != "healthy"

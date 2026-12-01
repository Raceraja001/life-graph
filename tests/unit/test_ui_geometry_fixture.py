"""ui_geometry against a fixture app with the 2026-11-30 audit's kinds of problems.

tests/fixtures/ui_geometry/bad/index.html has a 31px button, a row that runs
off the side of a phone, a card that cuts its text off and a low-contrast
label; fixed/index.html is the same page with each one fixed. The check must
name every problem in the bad page, stay clean on the fixed one, and judge
only what a change introduced (a git repo whose commit is the fixed page and
whose working tree is the bad one, and the other way round).

Needs docker and the verifier-ui image (docker build -t life-graph-verifier:ui
docker/verifier-ui); skipped otherwise. No network: the page talks only to the
fixture's own server, inside the container.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from life_graph.config import settings
from life_graph.services.dev import ui_artifacts, ui_geometry, ui_recipe

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "ui_geometry"
RECIPE = {
    "dev_command": "node server.cjs . 4321",
    "base_url": "http://127.0.0.1:4321",
    "wait_for": "main",
    "routes": [{"name": "settings", "path": "/"}],
}
EXPECTED = {
    "tap_target": 'button.save "Save"',
    "overflow": "html",
    "offscreen": 'span "Filter five"',
    "clipped_text": "div.card",
    "axe": '.faint "Low-contrast label"',
}


def _image_present(image: str) -> bool:
    try:
        return (
            subprocess.run(
                ["docker", "image", "inspect", image], capture_output=True, timeout=30
            ).returncode
            == 0
        )
    except (OSError, subprocess.TimeoutExpired):
        return False


@pytest.fixture
def ui_sandbox(monkeypatch):
    if not _image_present(settings.verifier_sandbox_ui_image):
        pytest.skip(f"{settings.verifier_sandbox_ui_image} not built")
    monkeypatch.setattr(settings, "verifier_sandbox", "docker")

    async def no_store(*_a, **_k):
        return []

    monkeypatch.setattr(ui_artifacts, "store", no_store)


def _app(root: Path, page: str) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    shutil.copy(FIXTURE / "server.cjs", root / "server.cjs")
    shutil.copy(FIXTURE / page / "index.html", root / "index.html")
    return root


def _repo(root: Path, committed: str, working: str) -> Path:
    _app(root, committed)
    for args in (
        ["init", "-q"],
        ["config", "user.email", "t@example.com"],
        ["config", "user.name", "t"],
        ["add", "."],
        ["commit", "-qm", committed],
    ):
        subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)
    shutil.copy(FIXTURE / working / "index.html", root / "index.html")
    return root


async def _render(root: Path) -> list[dict]:
    recipe = ui_recipe.validate(RECIPE)
    plan = ui_geometry.build_plan(recipe, recipe["routes"], mode="check")
    result, tail = await ui_geometry.run_check(root, {}, recipe, plan)
    assert result and result.get("ok"), tail
    assert len(result["renders"]) == 4  # 390 / 1440 x dark / light
    return ui_geometry.findings_of(result)


async def test_catches_each_audit_style_problem(ui_sandbox, tmp_path):
    findings = await _render(_app(tmp_path / "bad", "bad"))
    phone = [f for f in findings if f["viewport"].startswith("390px")]
    for check, element in EXPECTED.items():
        assert any(f["check"] == check and f["element"].startswith(element) for f in phone), (
            check,
            findings,
        )
    tap = next(f for f in phone if f["check"] == "tap_target")
    assert tap["size"] == "31x31px" and tap["route"] == "settings"
    # 44px is a phone rule; contrast is not.
    desktop = [f for f in findings if f["viewport"].startswith("1440px")]
    assert not any(f["check"] == "tap_target" for f in desktop)
    assert any(f["check"] == "axe" for f in desktop)


async def test_the_fixed_page_is_clean(ui_sandbox, tmp_path):
    assert await _render(_app(tmp_path / "fixed", "fixed")) == []


async def test_a_change_that_introduces_the_problems_fails(ui_sandbox, tmp_path):
    repo = _repo(tmp_path / "regress", committed="fixed", working="bad")
    ok, evidence = await ui_geometry.verify(repo, {"ui_recipe": RECIPE})
    assert ok is False, evidence
    text = evidence["findings"]
    for needle in ("31x31px", "page scrolls sideways", "div.card", "color-contrast"):
        assert needle in text
    assert evidence["compared_with_base"] is True


async def test_a_change_that_fixes_them_passes(ui_sandbox, tmp_path):
    repo = _repo(tmp_path / "repair", committed="bad", working="fixed")
    ok, evidence = await ui_geometry.verify(repo, {"ui_recipe": RECIPE})
    assert ok is True, evidence

"""The design-quality rules (ui_check/quality.cjs) against planted violations.

tests/fixtures/ui_geometry/design/clean.html is a page none of the rules fires on;
violations.json plants one violation per rule into it. Every page is rendered in one
check.cjs pass (390px and 1440px, light): the clean page must have no design finding,
each planted page exactly its own rule. The token rules run with a fixture kit scale.
Then the verifier: a change that plants an enforced rule fails, a report-only one
passes with the finding in ``design_report``.

Needs docker and the verifier-ui image (docker build -t life-graph-verifier:ui
docker/verifier-ui); skipped otherwise.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from life_graph.config import settings
from life_graph.services.dev import ui_artifacts, ui_geometry, ui_recipe
from life_graph.services.dev.ui_check import quality

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "ui_geometry"
DESIGN = FIXTURE / "design"
VIOLATIONS = {
    k: v for k, v in json.loads((DESIGN / "violations.json").read_text()).items() if k[0] != "_"
}
SCALE = {
    "space": [4, 8, 16, 20, 24, 28, 32, 48, 64, 80],
    "radius": [0, 2, 5, 16, 32],
    "font_size": [12, 16, 17.6, 20, 24, 32, 40],
    "font_family": ["Fixture Sans"],
}
RECIPE = {
    "dev_command": "node server.cjs . 4321",
    "base_url": "http://127.0.0.1:4321",
    "wait_for": "main",
    "routes": [{"name": "page", "path": "/"}],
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


def page(rule: str | None) -> str:
    """clean.html, with *rule*'s violation planted."""
    html = (DESIGN / "clean.html").read_text()
    if rule is None:
        return html
    v = VIOLATIONS[rule]
    if v.get("remove"):
        assert v["remove"] in html, rule
        html = html.replace(v["remove"], "")
    html = html.replace("/*CSS*/", v.get("css", ""))
    return html.replace("<!--VIOLATION-->", v.get("html", ""))


def _site(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    shutil.copy(FIXTURE / "server.cjs", root / "server.cjs")
    (root / "clean.html").write_text(page(None))
    for rule in VIOLATIONS:
        (root / f"{rule}.html").write_text(page(rule))
    return root


def _plan(names: list[str], scale: dict | None) -> dict:
    recipe = ui_recipe.validate(RECIPE)
    assert recipe is not None
    routes = [{"name": n, "path": f"/{n}.html", "steps": [], "wait_for": None} for n in names]
    modes = {r: "enforce" for r in quality.RULES}
    plan = ui_geometry.build_plan(
        recipe, routes, mode="check", design=quality.plan_part(modes, scale)
    )
    plan.update(schemes=["light"], shots=False, shot_routes=[], settle_ms=100)
    return plan


async def _design_findings(root: Path, names: list[str], scale: dict | None) -> dict:
    recipe = ui_recipe.validate(RECIPE)
    result, tail = await ui_geometry.run_check(root, {}, recipe, _plan(names, scale))
    assert result and result.get("ok"), tail
    found: dict[str, set[str]] = {n: set() for n in names}
    for f in ui_geometry.findings_of(result):
        rule = quality.rule_of(str(f["check"]))
        if rule:
            found[f["route"]].add(rule)
    return found


async def test_each_planted_violation_is_found_and_the_clean_page_is_clean(ui_sandbox, tmp_path):
    root = _site(tmp_path / "site")
    plain = [r for r, v in VIOLATIONS.items() if not v.get("scale")]
    token = [r for r, v in VIOLATIONS.items() if v.get("scale")]
    found = await _design_findings(root, ["clean", *plain], None)
    found_scaled = await _design_findings(root, ["clean", *token], SCALE)
    assert found["clean"] == set(), found["clean"]
    assert found_scaled["clean"] == set(), found_scaled["clean"]
    wrong = {
        r: sorted((found_scaled if r in token else found)[r])
        for r in VIOLATIONS
        if (found_scaled if r in token else found)[r] != {r}
    }
    assert wrong == {}, wrong
    # Every rule of the registry has its planted page.
    assert set(VIOLATIONS) == set(quality.RULES)


def _repo(root: Path, committed: str, working: str) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    shutil.copy(FIXTURE / "server.cjs", root / "server.cjs")
    (root / "index.html").write_text(committed)
    for args in (
        ["init", "-q"],
        ["config", "user.email", "t@example.com"],
        ["config", "user.name", "t"],
        ["add", "."],
        ["commit", "-qm", "base"],
    ):
        subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)
    (root / "index.html").write_text(working)
    return root


async def test_an_enforced_rule_fails_and_a_report_only_one_does_not(ui_sandbox, tmp_path):
    nested = page("nested-cards")
    # A kit app enforces nested-cards: a change that adds a nested card fails.
    repo = _repo(tmp_path / "kit", page(None), nested)
    ok, evidence = await ui_geometry.verify(
        repo, {"ui_recipe": RECIPE, "house_rules": "1", "design_system": {"kind": "shadcn"}}
    )
    assert ok is False, evidence
    assert "card inside a card" in evidence["findings"]
    assert "nested-cards" in evidence["design_rules"]["enforce"]
    # An existing project only reports it.
    repo = _repo(tmp_path / "existing", page(None), nested)
    ok, evidence = await ui_geometry.verify(repo, {"ui_recipe": RECIPE})
    assert ok is True, evidence
    assert "card inside a card" in evidence["design_report"]
    # Unless its recipe turns the rule on.
    on = {**RECIPE, "quality": {"rules": {"nested-cards": "enforce"}}}
    repo = _repo(tmp_path / "opted-in", page(None), nested)
    ok, evidence = await ui_geometry.verify(repo, {"ui_recipe": on})
    assert ok is False, evidence

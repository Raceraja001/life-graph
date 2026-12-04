"""A new app's private GitHub repository (services/design/new_app_github.py)."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from life_graph.config import settings
from life_graph.services.design import new_app, new_app_github


class FakeGh:
    """Records every command; answers like a signed-in gh unless told otherwise."""

    def __init__(self, visibility: str = "PRIVATE", fail: str | None = None):
        self.calls: list[list[str]] = []
        self.visibility = visibility
        self.fail = fail

    async def __call__(self, argv: list[str]) -> tuple[int, str]:
        self.calls.append(argv)
        joined = " ".join(argv)
        if self.fail and self.fail in joined:
            return 1, f"{self.fail}: boom"
        if argv[1:3] == ["api", "user"]:
            return 0, "octo\n"
        if argv[1:3] == ["repo", "view"]:
            return 0, f"{self.visibility}\n"
        return 0, ""


@pytest.fixture(autouse=True)
def _gh_installed(monkeypatch):
    monkeypatch.setattr(new_app_github.shutil, "which", lambda _: "/usr/bin/gh")
    monkeypatch.setattr(settings, "design_new_app_github_owner", "")


async def test_creates_a_private_repo_and_pushes_over_https(tmp_path):
    gh = FakeGh()
    repo = await new_app_github.create_private_repo(tmp_path, "habit-tracker", "Habits", gh)
    assert repo.url == "https://github.com/octo/habit-tracker" and repo.note == ""
    create = next(c for c in gh.calls if c[1:3] == ["repo", "create"])
    assert create[3] == "octo/habit-tracker" and "--private" in create
    assert [
        "git",
        "remote",
        "add",
        "origin",
        "https://github.com/octo/habit-tracker.git",
    ] in gh.calls
    assert gh.calls[-1] == ["git", "push", "-q", "-u", "origin", "main"]


async def test_never_asks_for_a_public_or_internal_repo(tmp_path):
    gh = FakeGh()
    await new_app_github.create_private_repo(tmp_path, "x", "x", gh)
    flat = " ".join(" ".join(c) for c in gh.calls)
    assert "--public" not in flat and "--internal" not in flat and "--visibility" not in flat


async def test_a_repo_that_does_not_read_back_private_gets_nothing_pushed(tmp_path):
    gh = FakeGh(visibility="PUBLIC")
    repo = await new_app_github.create_private_repo(tmp_path, "x", "x", gh)
    assert repo.url is None and "PUBLIC, not PRIVATE" in repo.note
    assert not any(c[:2] == ["git", "push"] or c[:2] == ["git", "remote"] for c in gh.calls)


@pytest.mark.parametrize("step", ["repo create", "git push", "api user"])
async def test_a_failed_step_is_a_note_not_an_error(tmp_path, step):
    repo = await new_app_github.create_private_repo(tmp_path, "x", "x", FakeGh(fail=step))
    assert repo.url is None and repo.note


async def test_no_gh_installed_is_a_note(tmp_path, monkeypatch):
    monkeypatch.setattr(new_app_github.shutil, "which", lambda _: None)
    gh = FakeGh()
    repo = await new_app_github.create_private_repo(tmp_path, "x", "x", gh)
    assert repo.url is None and "not installed" in repo.note and gh.calls == []


async def test_configured_owner_skips_the_lookup(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "design_new_app_github_owner", "my-org")
    gh = FakeGh()
    repo = await new_app_github.create_private_repo(tmp_path, "x", "x", gh)
    assert repo.url == "https://github.com/my-org/x"
    assert not any(c[1:3] == ["api", "user"] for c in gh.calls)


def test_default_is_on_and_the_request_can_override(monkeypatch):
    assert type(settings).model_fields["design_new_app_github"].default is True
    monkeypatch.setattr(settings, "design_new_app_github", True)
    assert new_app_github.wanted(None) and not new_app_github.wanted(False)
    monkeypatch.setattr(settings, "design_new_app_github", False)
    assert not new_app_github.wanted(None) and new_app_github.wanted(True)


def test_registration_switches_to_pr_mode_github_with_a_repo():
    local = new_app.registration("A", Path("/x/a"), None)
    assert local["pr_mode"] == "local" and "git_url" not in local
    remote = new_app.registration("A", Path("/x/a"), None, "https://github.com/octo/a")
    assert remote["pr_mode"] == "github" and remote["git_url"] == "https://github.com/octo/a"


def test_ci_template_needs_no_secrets_and_runs_the_app_checks(tmp_path):
    new_app_github.write_ci(tmp_path)
    text = (tmp_path / new_app_github.CI_PATH).read_text()
    assert "secrets." not in text.split("\nname:", 1)[1]  # past the header comment
    flow = yaml.safe_load(text)
    steps = flow["jobs"]["check"]["steps"]
    runs = [s.get("run", "") for s in steps]
    assert "npm run check" in runs and "npm run build" in runs
    assert all("@" in s["uses"] for s in steps if "uses" in s)  # pinned actions
    assert flow["permissions"] == {"contents": "read"}


def test_template_ignores_env_files():
    lines = (new_app.template_dir() / ".gitignore").read_text().splitlines()
    assert ".env" in lines and ".env.*" in lines

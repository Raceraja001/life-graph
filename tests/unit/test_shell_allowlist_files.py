"""The read-only shell never prints protected files and never writes one."""

from __future__ import annotations

import json
import subprocess

import pytest

from life_graph.config import settings

CANARY = "canary-value-123"


@pytest.fixture
def root(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "tool_fs_roots", str(tmp_path / "root"))
    monkeypatch.setattr(settings, "tool_shell_enabled", True)
    monkeypatch.setattr(settings, "tool_shell_mode", "allowlist")
    monkeypatch.setattr(settings, "tool_privileged_tenants", "")
    base = tmp_path / "root"
    (base / "app").mkdir(parents=True)
    (base / "empty").mkdir()
    (base / "app" / ".env").write_text(f"KEY={CANARY}\n")
    (base / "app" / "a.py").write_text("KEY = 'ordinary'\n")
    (tmp_path / "outside.txt").write_text(f"{CANARY}\n")
    (base / "app" / "link").symlink_to(tmp_path / "outside.txt")
    subprocess.run(["git", "init", "-q", str(base / "app")], check=True)
    return base


async def _run(command: str, cwd) -> str:
    from life_graph.tools.terminal import run_command

    return await run_command(command, str(cwd))


@pytest.mark.parametrize(
    "command",
    [
        "grep -r KEY {root}/app",
        "grep -r --include=.env KEY {root}/app",
        "grep -r KEY {root}/app --include=.e*",
        "grep -R canary {root}/app",
        "grep -e. {root}/../outside.txt",
        "grep -he canary {root}/../outside.txt",
        "git diff --no-index {root}/empty {root}/app",
        "git diff {root}/empty {root}/app",
        "date -f {root}/app/.env",
    ],
)
async def test_protected_files_stay_unread(root, command):
    for cwd in (root, root / "app"):
        assert CANARY not in await _run(command.format(root=root), cwd)


@pytest.mark.parametrize("command", ["ss -tD {root}/new", "tree -o {root}/new {root}/app"])
async def test_reporting_commands_write_nothing(root, command):
    assert "not allowed" in await _run(command.format(root=root), root)
    assert not (root / "new").exists()


@pytest.mark.parametrize(
    "command",
    [
        "grep -rn KEY {root}/app",
        "grep -rn --include=*.py KEY {root}/app",
        "grep -n -e KEY {root}/app/a.py",
    ],
)
async def test_ordinary_grep_still_works(root, command):
    out = json.loads(await _run(command.format(root=root), root))
    assert out["exit_code"] == 0 and "ordinary" in out["stdout"]


async def test_ordinary_reports_still_work(root):
    for command in ("git diff HEAD~1 -- a.py", "git diff a.py", "date -u +%F", "ss -ltn"):
        assert "not allowed" not in await _run(command, root / "app")

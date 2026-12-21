"""Qwen Code driver (drivers/qwen_code.py): argv, run-scoped settings, events, dispatch."""

from __future__ import annotations

import json
import stat
import uuid

import pytest

from life_graph.config import settings
from life_graph.drivers import qwen_code
from life_graph.drivers.base import ContextPacket
from life_graph.drivers.qwen_code import (
    EXCLUDED_TOOLS,
    QwenCodeDriver,
    QwenEventParser,
    qwen_argv,
    runs_locally,
    system_settings,
)
from life_graph.drivers.verify_chain import runs_on_local_model


def _packet(tmp_path, allowed_tools=None, task_type="code_change"):
    return ContextPacket(
        task_id=uuid.uuid4(),
        tenant_id="t1",
        task_type=task_type,
        instruction="add remove()",
        project_context={"path": str(tmp_path), "isolation": False},
        allowed_tools=allowed_tools,
    )


# The shape of a real 0.30.8 run on qwen4 (2026-12-21), trimmed.
REAL_RUN = "\n".join(
    json.dumps(e)
    for e in [
        {
            "type": "system",
            "subtype": "init",
            "session_id": "123f18d9-de5c-42d2-92ff-2629885d4143",
            "model": "qwen4",
            "tools": ["read_file", "edit", "write_file", "mcp__lg_tests__run_tests"],
            "mcp_servers": [{"name": "lg_tests", "status": "connected"}],
        },
        {
            "type": "assistant",
            "message": {
                "content": [
                    {"type": "text", "text": "I'll read the file."},
                    {
                        "type": "tool_use",
                        "id": "c1",
                        "name": "read_file",
                        "input": {"file_path": "/w/a.py"},
                    },
                ]
            },
        },
        {
            "type": "user",
            "message": {
                "content": [{"type": "tool_result", "tool_use_id": "c1", "content": "x = 1\n"}]
            },
        },
        {
            "type": "assistant",
            "message": {
                "content": [
                    {
                        "type": "tool_use",
                        "id": "c2",
                        "name": "run_shell_command",
                        "input": {"command": "pytest"},
                    }
                ]
            },
        },
        {
            "type": "user",
            "message": {
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": "c2",
                        "is_error": True,
                        "content": [{"type": "text", "text": "Tool not found"}],
                    }
                ]
            },
        },
        {"type": "assistant", "message": {"content": [{"type": "text", "text": "Done."}]}},
        {
            "type": "result",
            "subtype": "success",
            "is_error": False,
            "session_id": "123f18d9-de5c-42d2-92ff-2629885d4143",
            "num_turns": 3,
            "usage": {
                "input_tokens": 16241,
                "output_tokens": 386,
                "cache_read_input_tokens": 10846,
                "total_tokens": 16627,
            },
        },
    ]
)


def test_parser_maps_a_real_run():
    parser = QwenEventParser()
    parser.feed_text(REAL_RUN)
    run = parser.run
    assert run.completed is True
    assert run.session_id == "123f18d9-de5c-42d2-92ff-2629885d4143"
    assert run.model == "qwen4"
    assert run.texts == ["I'll read the file.", "Done."]
    assert run.turns == 2
    assert run.usage == {
        "input_tokens": 16241,
        "cached_input_tokens": 10846,
        "output_tokens": 386,
        "total_tokens": 16627,
    }
    kinds = [s["kind"] for s in run.steps]
    assert kinds == ["text", "tool_call", "tool_result", "tool_call", "tool_result", "text"]
    assert run.steps[4]["is_error"] is True and run.steps[4]["content"] == "Tool not found"
    assert parser.mcp == [{"name": "lg_tests", "status": "connected"}]


def test_parser_reports_a_failed_result():
    parser = QwenEventParser()
    parser.feed(json.dumps({"type": "result", "subtype": "error_max_turns", "is_error": True}))
    assert parser.run.completed is False
    assert "error_max_turns" in parser.run.final_error


def test_argv_never_yolo_and_plan_when_read_only():
    argv = qwen_argv("qwen", read_only=False, wall_seconds=600, model_name="qwen4")
    assert argv[0] == "qwen" and argv[-1] == "600s"  # the prompt goes on stdin
    assert argv[argv.index("--approval-mode") + 1] == "auto-edit"
    assert argv[argv.index("--allowed-mcp-server-names") + 1] == "lg_tests"
    assert argv[argv.index("--max-wall-time") + 1] == "600s"
    assert "--yolo" not in argv and "yolo" not in argv
    assert "--resume" not in argv
    ro = qwen_argv("qwen", read_only=True, wall_seconds=60, model_name="", resume="abc-1234")
    assert ro[ro.index("--approval-mode") + 1] == "plan"
    assert ro[ro.index("--resume") + 1] == "abc-1234"
    assert "-m" not in ro


def test_settings_exclude_shell_and_web_and_serve_tests_only_with_the_sandbox(
    tmp_path, monkeypatch
):
    from life_graph.services.dev import sandbox

    packet = _packet(tmp_path, ["code_edit", "run_tests"])
    monkeypatch.setattr(sandbox, "enabled", lambda: True)
    data = system_settings(packet, tmp_path, read_only=False)
    for tool in ("run_shell_command", "exec", "web_fetch", "web_search", "agent"):
        assert tool in data["tools"]["exclude"]
        assert tool not in data["tools"]["core"]
    assert "write_file" in data["tools"]["core"]
    assert data["telemetry"]["enabled"] is False
    assert data["privacy"]["usageStatisticsEnabled"] is False
    assert data["hooksConfig"]["enabled"] is False
    server = data["mcpServers"]["lg_tests"]
    assert server["args"][:2] == ["-I", "-c"]
    assert server["env"]["LG_RUN_TESTS_WORKDIR"] == str(tmp_path)

    read_only = system_settings(packet, tmp_path, read_only=True)
    assert "mcpServers" not in read_only
    assert not {"edit", "write_file"} & set(read_only["tools"]["core"])
    monkeypatch.setattr(sandbox, "enabled", lambda: False)
    assert "mcpServers" not in system_settings(packet, tmp_path, read_only=False)
    assert "mcpServers" not in system_settings(
        _packet(tmp_path, ["code_edit"]), tmp_path, read_only=False
    )


def test_every_excluded_tool_is_a_name_not_a_pattern():
    assert all(t.replace("_", "").isalpha() for t in EXCLUDED_TOOLS)


@pytest.mark.parametrize(
    ("base", "local"),
    [
        ("http://127.0.0.1:11435/v1", True),
        ("http://localhost:11434/v1", True),
        ("http://172.17.192.1:11436/v1", True),
        ("https://dashscope.aliyuncs.com/compatible-mode/v1", False),
        ("http://8.8.8.8/v1", False),
        ("", False),
    ],
)
def test_runs_locally(base, local):
    assert runs_locally(base) is local


def test_billing_and_budget_follow_the_endpoint(monkeypatch):
    monkeypatch.setattr(settings, "driver_qwen_code_api_base", "http://127.0.0.1:11435/v1")
    assert QwenCodeDriver().billing == "local"
    assert runs_on_local_model("qwen_code", None) is True
    monkeypatch.setattr(settings, "driver_qwen_code_api_base", "https://api.example.com/v1")
    assert QwenCodeDriver().billing == "api"
    assert runs_on_local_model("qwen_code", None) is False


def test_endpoint_and_model_default_to_the_resident_model(monkeypatch):
    monkeypatch.setattr(settings, "driver_qwen_code_api_base", "")
    monkeypatch.setattr(settings, "driver_qwen_code_model", "")
    monkeypatch.setattr(settings, "local_resident_api_base", "http://127.0.0.1:11435/v1")
    monkeypatch.setattr(settings, "local_resident_model", "qwen4")
    assert qwen_code.api_base() == "http://127.0.0.1:11435/v1"
    assert qwen_code.model() == "qwen4"


async def test_unavailable_when_off_or_not_installed(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "driver_qwen_code_enabled", False)
    assert await QwenCodeDriver(binary="/bin/true").available() is False
    monkeypatch.setattr(settings, "driver_qwen_code_enabled", True)
    monkeypatch.setattr(settings, "driver_qwen_code_api_base", "http://127.0.0.1:11435/v1")
    monkeypatch.setattr(settings, "driver_qwen_code_model", "qwen4")
    assert await QwenCodeDriver(binary=str(tmp_path / "no-qwen")).available() is False


def _fake_qwen(tmp_path, runs: list[str]):
    """A fake `qwen`: records each call, prints the next canned run."""
    seen = tmp_path / "seen.jsonl"
    counter = tmp_path / "count"
    canned = tmp_path / "runs.json"
    canned.write_text(json.dumps(runs))
    fake = tmp_path / "qwen"
    fake.write_text(
        "#!/usr/bin/env python3\n"
        "import json, os, sys\n"
        f"n = int(open({str(counter)!r}).read()) if os.path.exists({str(counter)!r}) else 0\n"
        f"open({str(counter)!r}, 'w').write(str(n + 1))\n"
        "s = os.environ.get('QWEN_CODE_SYSTEM_SETTINGS_PATH')\n"
        f"rec = {{'argv': sys.argv[1:], 'home': os.environ.get('HOME'), 'settings': s,"
        f" 'settings_body': json.load(open(s)), 'base': os.environ.get('OPENAI_BASE_URL'),"
        f" 'key_set': bool(os.environ.get('OPENAI_API_KEY')),"
        f" 'db_url': os.environ.get('LIFE_GRAPH_DATABASE_URL'), 'stdin': sys.stdin.read()}}\n"
        f"open({str(seen)!r}, 'a').write(json.dumps(rec) + '\\n')\n"
        f"print(json.load(open({str(canned)!r}))[min(n, {len(runs) - 1})])\n"
    )
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    return fake, seen


async def test_dispatch_runs_headless_with_settings_outside_the_worktree(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "driver_qwen_code_api_base", "http://127.0.0.1:11435/v1")
    monkeypatch.setattr(settings, "driver_qwen_code_model", "qwen4")
    monkeypatch.setenv("LIFE_GRAPH_DATABASE_URL", "postgresql://secret")
    fake, seen = _fake_qwen(tmp_path, [REAL_RUN])
    work = tmp_path / "work"
    work.mkdir()

    result = await QwenCodeDriver(binary=str(fake)).dispatch(_packet(work, ["code_edit"]), work)

    call = json.loads(seen.read_text().splitlines()[0])
    assert result.success is True, result.error
    assert result.output == "I'll read the file.\n\nDone."
    assert call["argv"][call["argv"].index("-m") + 1] == "qwen4"
    assert "add remove()" in call["stdin"] and "add remove()" not in " ".join(call["argv"])
    assert "cannot run shell commands" in call["stdin"]
    assert call["base"] == "http://127.0.0.1:11435/v1" and call["key_set"] is True
    assert call["db_url"] is None  # allowlisted environment, not the API's
    assert not call["home"].startswith(str(work)) and not call["settings"].startswith(str(work))
    assert "run_shell_command" in call["settings_body"]["tools"]["exclude"]
    meta = result.metadata
    assert meta["driver"] == "qwen_code" and meta["billing"] == "local"
    assert meta["session_id"] == "123f18d9-de5c-42d2-92ff-2629885d4143"
    assert meta["usage"]["total_tokens"] == 16627
    assert meta["exit_status"] == "ok" and meta["host_shell"] == "excluded"
    assert len(meta["steps"]) == 6
    assert list(work.iterdir()) == []  # nothing of the driver's own in the worktree


async def test_a_failing_self_check_resumes_the_same_session(tmp_path, monkeypatch):
    from life_graph.drivers import self_check

    monkeypatch.setattr(settings, "driver_qwen_code_api_base", "http://127.0.0.1:11435/v1")
    monkeypatch.setattr(settings, "driver_qwen_code_model", "qwen4")
    feedback = iter(["tests failed: test_x", None])

    async def fake_check(cwd, ctx, instruction):
        return next(feedback)

    monkeypatch.setattr(self_check, "check", fake_check)
    fake, seen = _fake_qwen(tmp_path, [REAL_RUN, REAL_RUN])
    work = tmp_path / "work"
    work.mkdir()

    result = await QwenCodeDriver(binary=str(fake)).dispatch(_packet(work, ["code_edit"]), work)

    calls = [json.loads(line) for line in seen.read_text().splitlines()]
    assert result.success is True
    assert len(calls) == 2 and result.metadata["self_checks"] == 1
    second = calls[1]["argv"]
    assert second[second.index("--resume") + 1] == "123f18d9-de5c-42d2-92ff-2629885d4143"
    assert calls[1]["stdin"] == "tests failed: test_x"
    assert calls[0]["home"] == calls[1]["home"]  # the session lives in that home


async def test_a_plan_runs_read_only_without_self_checks(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "driver_qwen_code_api_base", "http://127.0.0.1:11435/v1")
    monkeypatch.setattr(settings, "driver_qwen_code_model", "qwen4")
    fake, seen = _fake_qwen(tmp_path, [REAL_RUN])
    work = tmp_path / "work"
    work.mkdir()

    result = await QwenCodeDriver(binary=str(fake)).dispatch(
        _packet(work, ["code_read"], task_type="plan"), work
    )

    call = json.loads(seen.read_text().splitlines()[0])
    assert result.success is True
    assert call["argv"][call["argv"].index("--approval-mode") + 1] == "plan"
    assert "read-only" in call["stdin"]
    assert result.metadata["read_only"] is True and result.metadata["self_checks"] == 0


async def test_wall_time_exit_is_a_timeout(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "driver_qwen_code_api_base", "http://127.0.0.1:11435/v1")
    monkeypatch.setattr(settings, "driver_qwen_code_model", "qwen4")
    fake = tmp_path / "qwen"
    fake.write_text('#!/bin/sh\necho \'{"type":"system","subtype":"init"}\'\nexit 55\n')
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    work = tmp_path / "work"
    work.mkdir()

    result = await QwenCodeDriver(binary=str(fake)).dispatch(_packet(work, ["code_edit"]), work)

    assert result.success is False and "timed out" in result.error
    assert result.metadata["exit_status"] == "timeout"


def test_default_code_persona_is_qwen_and_its_pin_is_this_driver():
    from pathlib import Path

    assert settings.dev_default_code_persona == "code-fixer-qwen"
    persona = (
        Path(qwen_code.__file__).parent.parent
        / "kernel"
        / "builtin_personas"
        / "23-code-fixer-qwen.md"
    ).read_text()
    assert "name: code-fixer-qwen" in persona and "driver: qwen_code" in persona


@pytest.mark.parametrize("blank", ["", "   ", "\t\n"])
def test_a_blank_setting_falls_back_to_the_resident_model(monkeypatch, blank):
    # A whitespace-only value used to count as set and resolve to "", which
    # made the driver silently unavailable (review of task 8ca6c2eb).
    monkeypatch.setattr(settings, "driver_qwen_code_api_base", blank)
    monkeypatch.setattr(settings, "driver_qwen_code_model", blank)
    monkeypatch.setattr(settings, "local_resident_api_base", " http://127.0.0.1:11435/v1 ")
    monkeypatch.setattr(settings, "local_resident_model", "qwen4")
    assert qwen_code.api_base() == "http://127.0.0.1:11435/v1"
    assert qwen_code.model() == "qwen4"


def test_nothing_set_anywhere_is_empty(monkeypatch):
    for name in (
        "driver_qwen_code_api_base",
        "driver_qwen_code_model",
        "local_resident_api_base",
        "local_resident_model",
    ):
        monkeypatch.setattr(settings, name, "  ")
    assert qwen_code.api_base() == "" and qwen_code.model() == ""

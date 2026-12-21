"""Qwen Code as a dev-task engine: ``qwen -o stream-json`` on a local model.

Qwen Code (``@qwen-code/qwen-code``, Apache-2.0) is Qwen's coding CLI. It
replaced code-fixer-local as the default code engine on 2026-12-21, after
the harness benchmark (``~/harness-bench``, eight hidden-tested multi-file
tasks x2 on qwen4): Qwen Code 16/16, median 73 s, no timeouts, ~620k
tokens per run; dsh 15/16; OpenCode 15/16 with ~1.77M tokens.

One headless process per round, in the task's worktree, the prompt on stdin
(never on argv: a prompt or self-check feedback starting with "-" would be read
as a flag, and argv is visible to every local user), JSON lines on stdout.

Flags verified against ``qwen --help`` of 0.30.8 and real runs on qwen4
(2026-12-21)::

    qwen --auth-type openai -m <model> -o stream-json
         --approval-mode auto-edit|plan
         --allowed-mcp-server-names lg_tests
         --max-wall-time <s>s [--resume <session id>]   < prompt
    env: HOME=<run-scoped home>  QWEN_CODE_SYSTEM_SETTINGS_PATH=<run-scoped file>
         OPENAI_BASE_URL=<local endpoint>  OPENAI_API_KEY=<"local" or the key>

- **Local model.** The endpoint defaults to the resident local model
  (``local_resident_api_base`` / ``local_resident_model``; on this machine the
  Basalt bridge on 127.0.0.1:11435 serving qwen4). The code goes nowhere
  else, so the run is billed ``local``; an endpoint that is not on this
  machine or a private network makes it ``api``.
- **Run-scoped home and system settings.** ``HOME`` is a fresh directory, so
  the owner's ``~/.qwen`` (settings, extensions, memories, hooks, logins) is
  never read. System settings take precedence over workspace settings, so a
  ``.qwen/settings.json`` inside the worktree cannot turn anything back on
  (checked: with a workspace file allowing the shell, the shell stayed
  excluded). They allow only the file tools, exclude the shell, web, agent,
  worktree, cron, messaging and memory tools, disable hooks, auto-update,
  usage statistics and telemetry.
- **No host shell.** The host is not sandboxed for this driver (as for
  OpenCode). Tests run through the sandbox-only ``run_tests`` tool over MCP
  (``tools/run_tests_mcp.py``, the same server OpenCode uses), and the
  harness itself runs the tests the agent changed after each round
  (``drivers/self_check.py``), continuing the session with ``--resume``.
- **Approval mode from the task mode.** A plan (or a persona with no write
  tool) runs ``plan``; everything else ``auto-edit``. Never ``--yolo``: in
  ``auto-edit`` anything that is not an edit needs a confirmation a headless
  run cannot give, so it is refused (checked with the shell left in).
- **No other MCP servers.** ``--allowed-mcp-server-names`` lists only
  ``lg_tests``; a server a workspace file defines is blocked.

Event stream (Claude-Code style): ``system/init {session_id, model, tools,
mcp_servers}``, ``assistant {message.content[text|tool_use]}``, ``user
{message.content[tool_result]}``, ``result {subtype, is_error, usage,
num_turns}``. Exit 55 is a hit ``--max-wall-time``.
"""

from __future__ import annotations

import json
import logging
import os
import shutil
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

from life_graph.config import settings
from life_graph.drivers import self_check
from life_graph.drivers.base import ContextPacket, DriverResult
from life_graph.drivers.cli_driver import (
    MAX_OUTPUT_CHARS,
    EventParser,
    _LiveSteps,
    needs_read_only,
)
from life_graph.drivers.cli_run import CliRun, cli_env, resolve_binary, run_cli
from life_graph.drivers.endpoints import is_local_endpoint, qwen_code_api_base, qwen_code_model
from life_graph.drivers.local import NO_NET_CHANGE_NUDGE
from life_graph.drivers.opencode import _can_run_tests, _run_tests_status, run_tests_mcp_command
from life_graph.drivers.opencode import run_tests_mcp_env as _mcp_env
from life_graph.drivers.steps import number
from life_graph.drivers.workdir import diff_against_head, remove_worktree, resolve_workdir

logger = logging.getLogger(__name__)

MCP_SERVER = "lg_tests"
MCP_TOOL = f"mcp__{MCP_SERVER}__run_tests"

# Built-in tools a run may use (ToolNames in 0.30.8). tool_search/tool_call
# (deferred-tool lookup) and prune_tool_result come with the CLI and stay.
CORE_TOOLS = ("read_file", "edit", "write_file", "grep_search", "glob", "list_directory")
READ_ONLY_CORE_TOOLS = ("read_file", "grep_search", "glob", "list_directory")

# Excluded as well as not listed: what reaches a shell, the network, another
# agent or process, the owner's memories, or outside the worktree.
EXCLUDED_TOOLS = (
    "run_shell_command",
    "exec",
    "monitor",
    "web_fetch",
    "web_search",
    "agent",
    "background_agent",
    "skill",
    "enter_worktree",
    "exit_worktree",
    "send_message",
    "list_agents",
    "task_stop",
    "cron_create",
    "cron_list",
    "cron_delete",
    "loop_wakeup",
    "save_memory",
    "manage_memory",
    "search_memory",
    "report_findings",
    "record_artifact",
    "get_goal",
    "update_goal",
    "autofix_pr",
)

# Qwen Code's exit code for a run that hit --max-wall-time or another cap.
EXIT_BUDGET = 55

MAX_TOOL_OUTPUT_CHARS = 16_000

# Seconds kept back from --max-wall-time so the CLI stops (and prints its
# result) before the harness's hard kill.
WALL_MARGIN_SECONDS = 15


def api_base() -> str:
    return qwen_code_api_base()


def model() -> str:
    return qwen_code_model()


def runs_locally(base: str | None = None) -> bool:
    """True when the model endpoint is on this machine or a private network."""
    return is_local_endpoint(base if base is not None else api_base())


def system_settings(packet: ContextPacket, workdir: Path, *, read_only: bool) -> dict:
    """The run-scoped system settings file's content."""
    data: dict = {
        "tools": {
            "core": list(READ_ONLY_CORE_TOOLS if read_only else CORE_TOOLS),
            "exclude": list(EXCLUDED_TOOLS),
        },
        "hooksConfig": {"enabled": False},
        "general": {"disableAutoUpdate": True, "disableUpdateNag": True},
        "privacy": {"usageStatisticsEnabled": False},
        "telemetry": {"enabled": False},
        "context": {"fileName": ["AGENTS.md", "QWEN.md"]},
    }
    if not read_only and _can_run_tests(packet):
        command = run_tests_mcp_command()
        data["mcpServers"] = {
            MCP_SERVER: {
                "command": command[0],
                "args": command[1:],
                "env": _mcp_env(packet, workdir),
                "timeout": 600_000,
                "trust": True,
            }
        }
    return data


def qwen_argv(
    binary: str,
    *,
    read_only: bool,
    wall_seconds: int,
    model_name: str,
    resume: str | None = None,
) -> list[str]:
    argv = [binary, "--auth-type", "openai", "-o", "stream-json"]
    if model_name:
        argv += ["-m", model_name]
    argv += ["--approval-mode", "plan" if read_only else "auto-edit"]
    argv += ["--allowed-mcp-server-names", MCP_SERVER]
    argv += ["--max-wall-time", f"{max(1, wall_seconds)}s"]
    if resume:
        argv += ["--resume", resume]
    return argv


def _content_text(content: object) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            str(c.get("text") or "") for c in content if isinstance(c, dict) and c.get("text")
        )
    return "" if content is None else json.dumps(content, default=str)


class QwenEventParser(EventParser):
    """``qwen -o stream-json`` lines -> steps, text, session id, usage."""

    def __init__(self) -> None:
        super().__init__()
        self.tools: list[str] = []
        self.mcp: list[dict] = []
        self.subtype: str = ""

    def on_event(self, event: dict) -> list[dict]:
        run = self.run
        etype = event.get("type")
        steps: list[dict] = []
        if etype == "system" and event.get("subtype") == "init":
            run.session_id = event.get("session_id") or run.session_id
            run.model = event.get("model") or run.model
            self.tools = [str(t) for t in event.get("tools") or []]
            self.mcp = [m for m in event.get("mcp_servers") or [] if isinstance(m, dict)]
            return steps
        message = event.get("message") if isinstance(event.get("message"), dict) else {}
        content = message.get("content") if isinstance(message.get("content"), list) else []
        if etype == "assistant":
            for part in content:
                if not isinstance(part, dict):
                    continue
                if part.get("type") == "text" and (part.get("text") or "").strip():
                    text = part["text"].strip()
                    run.texts.append(text)
                    steps.append({"kind": "text", "content": text})
                elif part.get("type") == "tool_use":
                    run.turns += 1
                    steps.append(
                        {
                            "kind": "tool_call",
                            "tool": part.get("name"),
                            "content": json.dumps(part.get("input"), default=str),
                            "ref": part.get("id"),
                        }
                    )
        elif etype == "user":
            for part in content:
                if isinstance(part, dict) and part.get("type") == "tool_result":
                    step = {
                        "kind": "tool_result",
                        "content": _content_text(part.get("content"))[:MAX_TOOL_OUTPUT_CHARS],
                        "ref": part.get("tool_use_id"),
                    }
                    if part.get("is_error"):
                        step["is_error"] = True
                    steps.append(step)
        elif etype == "result":
            run.session_id = event.get("session_id") or run.session_id
            usage = event.get("usage") if isinstance(event.get("usage"), dict) else {}
            run.add_usage(
                input_tokens=usage.get("input_tokens"),
                cached_input_tokens=usage.get("cache_read_input_tokens"),
                output_tokens=usage.get("output_tokens"),
                total_tokens=usage.get("total_tokens"),
            )
            self.subtype = str(event.get("subtype") or "")
            if self.subtype == "success" and not event.get("is_error"):
                run.completed = True
            else:
                run.completed = False
                run.final_error = (
                    str(event.get("result") or event.get("error") or "").strip()
                    or f"qwen run ended: {self.subtype or 'error'}"
                )
                steps.append({"kind": "error", "content": run.final_error})
        return steps


class QwenCodeDriver:
    """Qwen Code headless mode, as an AgentDriver."""

    name = "qwen_code"
    max_concurrency = 1  # one local model

    def __init__(self, binary: str | None = None) -> None:
        self._binary_override = binary

    @property
    def binary(self) -> str:
        return self._binary_override or settings.driver_qwen_code_bin

    @property
    def dispatch_timeout(self) -> int:
        return settings.driver_qwen_code_timeout_seconds

    @property
    def billing(self) -> str:
        return "local" if runs_locally() else "api"

    async def available(self) -> bool:
        if not settings.driver_qwen_code_enabled:
            logger.debug("qwen_code unavailable: off (driver_qwen_code_enabled=false)")
            return False
        if not api_base() or not model():
            logger.debug("qwen_code unavailable: no model endpoint configured")
            return False
        found = resolve_binary(self.binary) is not None
        if not found:
            logger.debug("qwen_code unavailable: %r not found", self.binary)
        return found

    async def describe(self) -> dict:
        return {
            "enabled": settings.driver_qwen_code_enabled,
            "billing": self.billing,
            "installed": resolve_binary(self.binary) is not None,
            "binary": resolve_binary(self.binary),
            "model": model() or None,
            "local": runs_locally(),
        }

    def capabilities(self) -> list[str]:
        return ["code", "code_change", "test", "refactor", "docs"]

    def cost_per_task(self) -> float:
        return 0.0

    def _env(self, binary: str, home: Path, settings_file: Path) -> dict[str, str]:
        extra = {
            "HOME": str(home),
            "QWEN_CODE_SYSTEM_SETTINGS_PATH": str(settings_file),
            "OPENAI_BASE_URL": api_base(),
            "OPENAI_API_KEY": settings.driver_qwen_code_api_key or "local",
            "NO_COLOR": "1",
        }
        return cli_env(binary, extra)

    @staticmethod
    def _prompt(packet: ContextPacket, *, read_only: bool) -> str:
        parts = []
        if packet.persona_system_prompt:
            parts.append(packet.persona_system_prompt)
        parts.append(packet.instruction)
        if read_only:
            parts.append("Do not modify any files: this run is read-only.")
            return "\n\n".join(parts)
        parts.append(
            "Work only inside the current directory: it is an isolated copy of the "
            "project. Your changes are verified by the project's own tests after you "
            "finish, so make the change complete, then stop."
        )
        tests = (
            f"To run tests, use the run_tests tool ({MCP_TOOL}) and fix what fails."
            if _can_run_tests(packet)
            else "You cannot run tests here either."
        )
        parts.append(
            f"You cannot run shell commands. {tests} Do not write runner or scratch "
            "files: change only the files the task needs, including any new test file "
            "it names."
        )
        return "\n\n".join(parts)

    async def dispatch(
        self, packet: ContextPacket, workdir: Path, timeout: int = 300
    ) -> DriverResult:
        start = time.monotonic()
        binary = resolve_binary(self.binary)
        if binary is None:
            return DriverResult(
                success=False,
                error=f"qwen_code binary {self.binary!r} not found",
                duration_ms=int((time.monotonic() - start) * 1000),
                metadata={"exit_status": "not_installed", "driver": self.name},
            )
        read_only = needs_read_only(packet)
        cwd, worktree = await resolve_workdir(packet, workdir)
        scratch = Path(tempfile.mkdtemp(prefix="lg-qwen-"))
        try:
            home = scratch / "home"
            home.mkdir()
            settings_file = scratch / "system-settings.json"
            settings_file.write_text(json.dumps(system_settings(packet, cwd, read_only=read_only)))
            os.chmod(settings_file, 0o600)
            env = self._env(binary, home, settings_file)
            try:
                rounds = await self._rounds(
                    packet, cwd, binary, env, read_only=read_only, deadline=start + timeout
                )
            except FileNotFoundError:
                return DriverResult(
                    success=False,
                    error=f"qwen_code binary {binary!r} not found",
                    duration_ms=int((time.monotonic() - start) * 1000),
                    metadata={"exit_status": "not_installed", "driver": self.name},
                )
            return self._result(
                rounds,
                packet,
                cwd,
                isolated=worktree is not None,
                read_only=read_only,
                timeout=timeout,
                duration_ms=int((time.monotonic() - start) * 1000),
            )
        finally:
            shutil.rmtree(scratch, ignore_errors=True)
            if worktree is not None:
                await remove_worktree(packet, worktree)

    async def _rounds(
        self,
        packet: ContextPacket,
        cwd: Path,
        binary: str,
        env: dict[str, str],
        *,
        read_only: bool,
        deadline: float,
    ) -> _Rounds:
        """Run the CLI, then self-check rounds that resume its session."""
        state = _Rounds()
        prompt = self._prompt(packet, read_only=read_only)
        while True:
            remaining = max(1, int(deadline - time.monotonic()))
            parser = QwenEventParser()
            argv = qwen_argv(
                binary,
                read_only=read_only,
                wall_seconds=max(1, remaining - WALL_MARGIN_SECONDS),
                model_name=model(),
                resume=state.session_id,
            )
            run = await run_cli(
                argv,
                cwd=cwd,
                env=env,
                timeout=remaining,
                stdin=prompt,
                on_stdout_line=_LiveSteps(packet, parser, self.name),
            )
            if parser.run.lines == 0:
                parser.feed_text(run.out.decode(errors="replace"))
            state.add(parser, run)
            if state.timed_out or not state.success or read_only or not state.session_id:
                return state
            if state.self_checks >= self_check.MAX_SELF_CHECKS:
                return state
            # The harness runs the tests the agent added or changed and, if
            # they fail, continues the same session with the output.
            feedback = await self_check.check(cwd, packet.project_context or {}, packet.instruction)
            if (
                not feedback
                and packet.task_type in ("code", "code_change")
                and (cwd / ".git").exists()
                and not await diff_against_head(cwd)
            ):
                feedback = NO_NET_CHANGE_NUDGE
            if not feedback or time.monotonic() > deadline - 60:
                return state
            state.self_checks += 1
            prompt = feedback

    def _result(
        self,
        rounds: _Rounds,
        packet: ContextPacket,
        cwd: Path,
        *,
        isolated: bool,
        read_only: bool,
        timeout: int,
        duration_ms: int,
    ) -> DriverResult:
        metadata: dict = {
            "driver": self.name,
            "billing": self.billing,
            "model": rounds.model or model() or None,
            "session_id": rounds.session_id,
            "num_turns": rounds.turns,
            "usage": rounds.usage or None,
            "steps": number(rounds.steps, tool_names=True),
            "workdir": str(cwd),
            "isolated": isolated,
            "read_only": read_only,
            "approval_mode": "plan" if read_only else "auto-edit",
            "host_shell": "excluded",
            "self_checks": rounds.self_checks,
            "run_tests": "not offered: read-only" if read_only else _run_tests_status(packet),
        }
        if rounds.mcp:
            metadata["mcp_servers"] = rounds.mcp
        output = "\n\n".join(rounds.texts)[-MAX_OUTPUT_CHARS:]
        if rounds.timed_out:
            metadata["exit_status"] = "timeout"
            return DriverResult(
                success=False,
                output=output,
                error=f"qwen_code timed out after {timeout}s",
                duration_ms=duration_ms,
                metadata=metadata,
            )
        if rounds.success:
            metadata["exit_status"] = "ok"
            return DriverResult(
                success=True, output=output, cost_usd=0.0, duration_ms=duration_ms,
                metadata=metadata,
            )  # fmt: skip
        metadata["exit_status"] = "failed"
        error = rounds.final_error or rounds.stderr[-2000:] or "qwen_code failed"
        return DriverResult(
            success=False, output=output, error=error, duration_ms=duration_ms,
            metadata=metadata,
        )  # fmt: skip


@dataclass
class _Rounds:
    """What every round of one dispatch added up to."""

    steps: list[dict] = field(default_factory=list)
    texts: list[str] = field(default_factory=list)
    usage: dict = field(default_factory=dict)
    turns: int = 0
    self_checks: int = 0
    session_id: str | None = None
    model: str | None = None
    mcp: list[dict] = field(default_factory=list)
    timed_out: bool = False
    success: bool = False
    final_error: str = ""
    stderr: str = ""

    def add(self, parser: QwenEventParser, run: CliRun) -> None:
        parsed = parser.run
        self.steps += parsed.steps
        self.texts += parsed.texts
        for key, value in parsed.usage.items():
            self.usage[key] = self.usage.get(key, 0) + value
        self.turns += parsed.turns
        self.session_id = parsed.session_id or self.session_id
        self.model = parsed.model or self.model
        self.mcp = parser.mcp or self.mcp
        self.timed_out = run.timed_out or run.returncode == EXIT_BUDGET
        self.success = not self.timed_out and run.returncode == 0 and parsed.completed
        self.final_error = parsed.final_error
        self.stderr = run.err.decode(errors="replace").strip()

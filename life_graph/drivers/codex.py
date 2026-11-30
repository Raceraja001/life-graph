"""OpenAI Codex CLI as a dev-task engine: ``codex exec --json`` on the host.

One headless process per dispatch, prompt on stdin, JSON lines on stdout,
in the task's worktree (drivers/cli_driver.py has the common flow). Flags
verified against ``codex exec --help`` of codex-cli 0.172.0 (2026-11-27), and
every ``-c`` override below was checked to load with that version's config
validation (``codex -c ... features list``, which errors on a bad value):

    codex exec --json --color never --ignore-user-config
               -s read-only|workspace-write
               -c approval_policy="never"
               -c sandbox_workspace_write.network_access=false
               -c web_search="disabled"
               -c features.<browser_use|computer_use|in_app_browser|apps|plugins|
                           image_generation|hooks|memories|goals>=false
               [--skip-git-repo-check]  (only for a scratch dir, never a project)
               [-m <driver_codex_model>]
               -

- **Sandbox from the task mode.** A plan (or a persona with no write tool)
  runs ``read-only``; everything else ``workspace-write``. ``exec`` cannot ask
  for approval, so the policy is "never": a command outside the sandbox fails
  rather than prompting. Never passed: ``--dangerously-bypass-approvals-and-
  sandbox``, ``--add-dir``, ``--cd``, ``--worktree``, ``--remote``, ``--trust``.
- **Nothing from the user's config.** ``--ignore-user-config`` keeps the
  owner's ``~/.codex/config.toml`` (its MCP servers, plugins, profiles) out of
  an unattended run; auth still comes from ``CODEX_HOME``. Features that reach
  the network or the desktop are switched off with ``-c features.X=false``,
  not ``--disable X``: the latter fails the run on a feature name a later
  version drops.
- **Host shell.** Codex cannot run without its shell, and its sandbox limits
  writes and network but not reads, so on the host it could read anything
  this user can and send it to the model. On the host it therefore runs only
  when ``driver_allow_host_shell`` says the host is a disposable dev box;
  otherwise the dispatch is refused.
- **Task runtime** (``driver_codex_sandbox="task"``). The same per-task
  container claude_code runs in (services/dev/task_runtime.py, image
  docker/codex-driver): an internal network whose only way out is the egress
  proxy (``driver_codex_runtime_egress_allowlist``: the OpenAI hosts only),
  the worktree (read-only for a read-only run) plus the project's read-only
  dependency mounts, no host path, no host or ``LIFE_GRAPH_*`` environment.
  The login is the run's codex **agent account**: its own home under
  ``driver_accounts_home_root`` (signed in by the owner from race-app's
  device-code flow), mounted read-write at ``/codex-home`` as ``CODEX_HOME``.
  Never the owner's ``~/.codex``; no account, no run. One run per home at a
  time (a host file lock), so two containers never refresh one login's
  rotating refresh token concurrently.
  Inside, ``-s danger-full-access``: upstream says the bypass is "intended
  solely for running in environments that are externally sandboxed" (``codex
  exec --help``), and Codex's own Linux sandbox (bubblewrap + user
  namespaces) cannot start in this container -- no capabilities, docker's
  seccomp profile, no-new-privileges -- so ``workspace-write`` would fail
  every shell command ("No permissions to create a new namespace", checked
  2026-11-30). The container is the sandbox.

Event stream (``exec --json``): ``thread.started {thread_id}``,
``turn.started``, ``item.started|updated|completed {item}``, ``turn.completed
{usage}``, ``turn.failed {error}``, ``error {message}``; rate-limit snapshots
arrive as ``token_count`` records (bare, under ``msg``, or as an ``event_msg``
payload). Item types: agent_message, reasoning, command_execution,
file_change, mcp_tool_call, web_search, todo_list, error. Mapping rebuilt from
race-app ``agents/runtimes/codex-parser.ts`` / ``codex-items.ts``.
"""

from __future__ import annotations

import asyncio
import contextlib
import fcntl
import json
import os
import time
from pathlib import Path
from typing import TYPE_CHECKING

from life_graph.config import settings
from life_graph.drivers.base import DriverResult
from life_graph.drivers.cli_driver import EventParser, SubscriptionCliDriver
from life_graph.drivers.cli_failure import normalize_reset
from life_graph.drivers.cli_run import CliRun, exit_code_login_check
from life_graph.services.dev import sandbox
from life_graph.services.dev.sandbox import SandboxUnavailableError

if TYPE_CHECKING:
    from collections.abc import AsyncIterator, Callable

    from life_graph.drivers import accounts_hook
    from life_graph.drivers.base import ContextPacket

LOGIN_HINT = "run `codex login`"

# Features off for an unattended run: each reaches the network, the desktop
# or state outside the worktree. Checked to exist in codex-cli 0.172.0.
DISABLED_FEATURES = (
    "browser_use",
    "computer_use",
    "in_app_browser",
    "apps",
    "plugins",
    "image_generation",
    "hooks",
    "memories",
    "goals",
)

MAX_TOOL_OUTPUT_CHARS = 16_000


#: Codex's own sandbox mode inside the task runtime (see the module docstring).
TASK_SANDBOX_MODE = "danger-full-access"


def _mode(read_only: bool, sandbox_mode: str | None) -> str:
    return sandbox_mode or ("read-only" if read_only else "workspace-write")


def codex_argv(
    binary: str,
    *,
    read_only: bool,
    model: str = "",
    in_git_repo: bool = True,
    sandbox_mode: str | None = None,
) -> list[str]:
    """The ``codex exec`` command line for one run (the prompt goes on stdin).

    *sandbox_mode* overrides the mode derived from *read_only* (the task
    runtime passes :data:`TASK_SANDBOX_MODE`).
    """
    argv = [binary, "exec", "--json", "--color", "never", "--ignore-user-config"]
    argv += ["-s", _mode(read_only, sandbox_mode)]
    argv += ["-c", 'approval_policy="never"']
    argv += ["-c", "sandbox_workspace_write.network_access=false"]
    argv += ["-c", 'web_search="disabled"']
    for feature in DISABLED_FEATURES:
        argv += ["-c", f"features.{feature}=false"]
    if not in_git_repo:
        # The dispatcher's scratch dir (no project): Codex refuses a non-git
        # directory otherwise. A project worktree always has .git.
        argv.append("--skip-git-repo-check")
    if model:
        argv += ["-m", model]
    argv.append("-")
    return argv


def codex_resume_argv(
    binary: str,
    session_id: str,
    *,
    read_only: bool,
    model: str = "",
    in_git_repo: bool = True,
    sandbox_mode: str | None = None,
) -> list[str]:
    """``codex exec resume <thread> -``: continue a thread (Phase 3b).

    ``codex exec resume --help`` (0.172.0) has no ``-s``/``--color``: the
    exec-level flags go before ``resume`` (parsed there; verified), and the
    sandbox is also set as ``-c sandbox_mode=...`` after it, which the
    resume subcommand does take (checked with codex's config validation).
    The thread must live in the same ``CODEX_HOME`` it was started in.
    """
    mode = _mode(read_only, sandbox_mode)
    argv = [binary, "exec", "--json", "--color", "never", "-s", mode, "resume"]
    argv += ["--ignore-user-config", "-c", f'sandbox_mode="{mode}"']
    argv += ["-c", 'approval_policy="never"']
    argv += ["-c", "sandbox_workspace_write.network_access=false"]
    argv += ["-c", 'web_search="disabled"']
    for feature in DISABLED_FEATURES:
        argv += ["-c", f"features.{feature}=false"]
    if not in_git_repo:
        argv.append("--skip-git-repo-check")
    if model:
        argv += ["-m", model]
    argv += [session_id, "-"]
    return argv


def rate_limit_snapshot(raw: object) -> tuple[list[dict], bool, list[str]] | None:
    """A Codex ``rate_limits`` snapshot -> (windows, rejected, reset times).

    Accepts both spellings Codex uses (snake_case in exec/rollout records,
    camelCase over app-server). A window at 100% or a
    ``rate_limit_reached_type`` means the limit was hit; the resets returned
    are those of the windows at 100%, else of every window. None when the
    snapshot has no usable window.
    """
    if not isinstance(raw, dict):
        return None

    def pick(rec: dict, *keys: str) -> object:
        return next((rec[k] for k in keys if rec.get(k) is not None), None)

    windows: list[dict] = []
    for slot in ("primary", "secondary"):
        rec = raw.get(slot)
        if not isinstance(rec, dict):
            continue
        used = pick(rec, "used_percent", "usedPercent")
        if not isinstance(used, (int, float)) or isinstance(used, bool):
            continue
        minutes = pick(rec, "window_minutes", "windowDurationMins", "window_duration_mins")
        window = {
            "slot": slot,
            "used_percent": float(used),
            "window_minutes": minutes if isinstance(minutes, int) else None,
            "resets_at": normalize_reset(pick(rec, "resets_at", "resetsAt")),
        }
        windows.append(window)
    reached = pick(raw, "rate_limit_reached_type", "rateLimitReachedType")
    if not windows and not reached:
        return None
    full = [w for w in windows if w["used_percent"] >= 100]
    rejected = bool(reached) or bool(full)
    resets = sorted(w["resets_at"] for w in (full or windows) if w["resets_at"])
    return windows, rejected, resets


def _token_count(event: dict) -> dict | None:
    """The ``token_count`` record in any of its three envelopes, else None."""
    if event.get("type") == "token_count":
        return event
    msg = event.get("msg")
    if isinstance(msg, dict) and msg.get("type") == "token_count":
        return msg
    payload = event.get("payload")
    is_payload = isinstance(payload, dict) and payload.get("type") == "token_count"
    return payload if event.get("type") == "event_msg" and is_payload else None


def _mcp_result_text(item: dict) -> str:
    error = item.get("error")
    if isinstance(error, dict) and error.get("message"):
        return str(error["message"])
    result = item.get("result")
    content = result.get("content") if isinstance(result, dict) else None
    if isinstance(content, list):
        return "\n".join(
            str(b.get("text", "")) if b.get("type") == "text" else f"[{b.get('type')}]"
            for b in content
            if isinstance(b, dict)
        )
    return "" if result is None else json.dumps(result, default=str)


def _tool_view(item: dict) -> tuple[str, str, str, bool] | None:
    """(tool name, input JSON, output, failed) for a tool-like item, else None."""
    status = item.get("status")
    failed = status in ("failed", "declined")
    itype = item.get("type")
    if itype == "command_execution":
        code = item.get("exit_code")
        output = str(
            item.get("aggregated_output") or ("(declined)" if status == "declined" else "")
        )
        failed = failed or (isinstance(code, int) and code != 0)
        return "shell", json.dumps({"command": item.get("command")}), output, failed
    if itype == "file_change":
        changes = [c for c in item.get("changes") or [] if isinstance(c, dict)]
        summary = [{"path": c.get("path"), "kind": c.get("kind") or "update"} for c in changes]
        output = "patch failed" if failed else f"{len(changes)} file(s) changed"
        return "apply_patch", json.dumps({"changes": summary}), output, failed
    if itype == "mcp_tool_call":
        server, tool = item.get("server") or "", item.get("tool") or "tool"
        error = item.get("error")
        failed = failed or (isinstance(error, dict) and bool(error.get("message")))
        name = f"{server}.{tool}" if server else str(tool)
        return name, json.dumps(item.get("arguments"), default=str), _mcp_result_text(item), failed
    if itype == "web_search":
        return "web_search", json.dumps({"query": item.get("query")}), "", failed
    return None


class CodexEventParser(EventParser):
    """``codex exec --json`` lines -> steps, summary text, thread id, usage, limits."""

    def __init__(self) -> None:
        super().__init__()
        self._open_calls: set[str] = set()
        self._last_todo = ""

    def on_event(self, event: dict) -> list[dict]:
        run = self.run
        tc = _token_count(event)
        if tc is not None:
            self._limits(tc.get("rate_limits") or tc.get("rateLimits"))
            return []
        etype = event.get("type")
        if etype == "thread.started":
            run.session_id = event.get("thread_id") or run.session_id
            return []
        if etype in ("item.started", "item.updated", "item.completed"):
            item = event.get("item")
            if isinstance(item, dict):
                return self._item(etype.split(".", 1)[1], item)
            return []
        if etype == "turn.completed":
            run.turns += 1
            run.completed = True
            usage = event.get("usage") or {}
            if isinstance(usage, dict):
                run.add_usage(
                    input_tokens=usage.get("input_tokens"),
                    cached_input_tokens=usage.get("cached_input_tokens"),
                    output_tokens=usage.get("output_tokens"),
                )
            self._limits(event.get("rate_limits"))
            return []
        if etype == "turn.failed":
            run.completed = False
            error = event.get("error")
            message = str((error or {}).get("message") or "") if isinstance(error, dict) else ""
            run.final_error = message.strip() or (run.warnings[-1] if run.warnings else "")
            run.final_error = run.final_error or "codex turn failed"
            return [{"kind": "error", "content": run.final_error, "at": None}]
        if etype == "error":
            message = str(event.get("message") or "").strip()
            if not message:
                return []
            run.warnings.append(message)
            return [{"kind": "error", "content": message, "at": None}]
        return []

    def _limits(self, raw: object) -> None:
        snap = rate_limit_snapshot(raw)
        if snap is None:
            return
        windows, rejected, resets = snap
        self.run.rate_limits = windows
        if rejected:
            self.run.rate_limit_rejected = True
            self.run.rate_limit_resets = resets

    def _item(self, phase: str, item: dict) -> list[dict]:
        itype = item.get("type")
        ref = item.get("id") or None
        if itype == "agent_message":
            text = str(item.get("text") or "").strip()
            if phase != "completed" or not text:
                return []
            self.run.texts.append(text)
            return [{"kind": "text", "content": text, "at": None}]
        if itype == "reasoning":
            text = str(item.get("text") or "").strip()
            if phase != "completed" or not text:
                return []
            return [{"kind": "thinking", "content": text, "at": None}]
        if itype == "todo_list":
            lines = [
                f"[{'x' if t.get('completed') is True else ' '}] {t.get('text')}"
                for t in item.get("items") or []
                if isinstance(t, dict) and str(t.get("text") or "").strip()
            ]
            text = "Plan:\n" + "\n".join(lines) if lines else ""
            if not text or text == self._last_todo:
                return []
            self._last_todo = text
            return [{"kind": "thinking", "content": text, "at": None}]
        if itype == "error":
            message = str(item.get("message") or "").strip()
            if phase != "completed" or not message:
                return []
            self.run.warnings.append(message)
            return [{"kind": "error", "content": message, "at": None}]
        view = _tool_view(item)
        if view is None:
            return []
        tool, content, output, failed = view
        call = {"kind": "tool_call", "tool": tool, "content": content, "ref": ref, "at": None}
        if phase == "started":
            if ref:
                self._open_calls.add(ref)
            return [call]
        if phase != "completed":
            return []
        opened = bool(ref) and ref in self._open_calls
        self._open_calls.discard(ref or "")
        result: dict = {
            "kind": "tool_result",
            "tool": tool,
            "content": output[:MAX_TOOL_OUTPUT_CHARS],
            "ref": ref,
            "at": None,
        }
        if failed:
            result["is_error"] = True
        return [result] if opened else [call, result]


def task_mode() -> bool:
    """Whether the codex driver runs in the per-task runtime (driver_codex_sandbox)."""
    return settings.driver_codex_sandbox == "task"


NO_ACCOUNT = (
    "the codex task runtime needs a codex agent account: create one (race-app → Agent "
    "accounts, or POST /kernel/agent-accounts with driver=codex), sign it in from the "
    "phone's device-code flow, and set driver_accounts_enabled=true. The host's own "
    "~/.codex is never used"
)

#: How often a run waiting for another run's home lock looks again (seconds).
HOME_LOCK_POLL = 1.0


def account_home(lease: accounts_hook.AccountLease) -> Path:
    """The run's codex account home, re-checked (private, under the accounts root).

    Raises:
        SandboxUnavailableError: no account, or its home is not usable.
    """
    from life_graph.services.agent_accounts import homes

    if not lease.active or lease.env is None:
        raise SandboxUnavailableError(NO_ACCOUNT)
    try:
        return homes.checked_home(lease.env.overlay.get("CODEX_HOME"))
    except homes.HomeError as exc:
        raise SandboxUnavailableError(f"codex account {lease.name!r}: {exc}") from exc


@contextlib.asynccontextmanager
async def home_lock(home: Path, timeout: float) -> AsyncIterator[float]:
    """Hold an exclusive lock on *home* (``<home>.lock``, across processes).

    Codex rotates the ChatGPT refresh token when it refreshes (manager.rs:
    ``refresh_token_reused`` ends the login), so two containers sharing one
    home must never refresh at once: runs on one account are serialized.
    Yields the seconds spent waiting.

    Raises:
        SandboxUnavailableError: the lock was not free within *timeout*.
    """
    lock_path = home.with_name(f"{home.name}.lock")
    fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
    start = time.monotonic()
    try:
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() - start >= timeout:
                    raise SandboxUnavailableError(
                        f"codex account home is busy with another run (waited {int(timeout)}s)"
                    ) from None
                await asyncio.sleep(HOME_LOCK_POLL)
        yield time.monotonic() - start
    finally:
        with contextlib.suppress(OSError):
            fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)


def container_command(argv: list[str], prompt: str, *, resume: bool) -> tuple[str, ...]:
    """The host argv as the container runs it.

    The image's own binary instead of the host path, and the prompt as the
    last argument after ``--`` instead of on stdin (the runtime has no stdin;
    ``--`` keeps a prompt that starts with ``-`` from reading as a flag). A
    resume's session id moves after the ``--`` too, before the prompt.
    """
    if not argv or argv[-1] != "-":
        raise ValueError("codex argv must end with '-' (the stdin prompt)")
    head = [sandbox.CODEX_CLI, *argv[1:-1]]
    tail: list[str] = []
    if resume:
        tail.append(head.pop())
    return (*head, "--", *tail, prompt)


class CodexDriver(SubscriptionCliDriver):
    """Codex ``exec`` mode, as an AgentDriver."""

    name = "codex"
    login_hint = LOGIN_HINT

    @property
    def enabled(self) -> bool:
        return settings.driver_codex_enabled

    @property
    def binary(self) -> str:
        return self._binary_override or settings.driver_codex_bin

    @property
    def model(self) -> str:
        return settings.driver_codex_model

    @property
    def dispatch_timeout(self) -> int:
        return settings.driver_codex_timeout_seconds

    def env_extra(self) -> dict[str, str]:
        # Where Codex keeps its login: a location, not a credential.
        home = os.environ.get("CODEX_HOME")
        return {"CODEX_HOME": home} if home else {}

    async def login_check(self, path: str, env: dict[str, str]) -> bool | None:
        # Exit code only: `codex login status` prints how it is signed in,
        # and with an API key that line names the key.
        return await exit_code_login_check(["login", "status"], path, env)

    async def available(self) -> bool:
        """Task mode: enabled is enough here -- the host's own login is never used,
        and a dispatch without a signed-in codex account refuses (NO_ACCOUNT)."""
        if task_mode():
            return self.enabled
        return await super().available()

    async def describe(self) -> dict:
        info = await super().describe()
        info["sandbox"] = settings.driver_codex_sandbox
        if task_mode():
            info["image"] = settings.driver_codex_sandbox_image
            # The host login check is not this driver's login in task mode.
            info["logged_in"] = None
            info["login"] = "codex agent account (driver_accounts_enabled)"
        return info

    def refusal(self, packet: ContextPacket) -> DriverResult | None:
        if task_mode() or settings.driver_allow_host_shell:
            return None
        return DriverResult(
            success=False,
            error=(
                "The codex driver runs on the host, and Codex always has a shell that can "
                "read any file this user can: set driver_allow_host_shell=true on a "
                "disposable dev box, or run it in the task runtime "
                "(driver_codex_sandbox=task)"
            ),
            metadata={"exit_status": "refused_host_shell", "driver": self.name},
        )

    def build_argv(
        self,
        binary: str,
        cwd: Path,
        *,
        read_only: bool,
        scratch: Path,
        model: str = "",
        resume: str | None = None,
    ) -> tuple[list[str], dict[str, str]]:
        task = task_mode()
        # In the container Codex's repo-trust check guards nothing (the
        # container is the boundary) and a worktree whose git metadata could
        # not be mounted must still run.
        in_git = (cwd / ".git").exists() and not task
        mode = TASK_SANDBOX_MODE if task else None
        if resume:
            argv = codex_resume_argv(
                binary, resume, read_only=read_only, model=model, in_git_repo=in_git,
                sandbox_mode=mode,
            )  # fmt: skip
        else:
            argv = codex_argv(
                binary, read_only=read_only, model=model, in_git_repo=in_git, sandbox_mode=mode
            )
        return argv, {}

    def boundary(self) -> str:
        return "task" if task_mode() else "host"

    def run_binary(self) -> str | None:
        # Task mode runs the image's binary; the host need not have one.
        return sandbox.CODEX_CLI if task_mode() else super().run_binary()

    async def run_process(
        self,
        argv: list[str],
        *,
        cwd: Path,
        env: dict[str, str],
        timeout: int,
        stdin: str,
        on_stdout_line: Callable[[str], None],
        packet: ContextPacket,
        lease: accounts_hook.AccountLease,
        read_only: bool,
        audit: dict,
    ) -> CliRun:
        if not task_mode():
            return await super().run_process(
                argv, cwd=cwd, env=env, timeout=timeout, stdin=stdin,
                on_stdout_line=on_stdout_line, packet=packet, lease=lease,
                read_only=read_only, audit=audit,
            )  # fmt: skip
        # *env* is the host's allowlisted environment: deliberately unused.
        home = account_home(lease)
        async with home_lock(home, timeout) as waited:
            if waited >= 1:
                audit["home_lock_wait_s"] = round(waited, 1)
            return await self._run_in_task_runtime(
                argv, cwd=cwd, timeout=timeout, prompt=stdin, home=home, lease=lease,
                packet=packet, read_only=read_only, audit=audit,
                on_stdout_line=on_stdout_line,
            )  # fmt: skip

    async def _run_in_task_runtime(
        self,
        argv: list[str],
        *,
        cwd: Path,
        timeout: int,
        prompt: str,
        home: Path,
        lease: accounts_hook.AccountLease,
        packet: ContextPacket,
        read_only: bool,
        audit: dict,
        on_stdout_line: Callable[[str], None],
    ) -> CliRun:
        """``codex exec`` in its per-task runtime (services/dev/task_runtime.py)."""
        from life_graph.drivers import claude_code as cc
        from life_graph.services.dev import sandbox_deps, task_runtime

        # An api_key account's key goes by NAME only (docker reads the value
        # from its own environment); a subscription login lives in the home.
        key = lease.env.overlay.get("CODEX_API_KEY") if lease.env else None
        secret_env = {"CODEX_API_KEY": key} if key else {}
        container_env = {
            "CODEX_HOME": sandbox.CODEX_HOME_TARGET,
            # Agent-run Python must not leave __pycache__ in the landed diff.
            "PYTHONDONTWRITEBYTECODE": "1",
            **cc._TOOL_CACHE_ENV,
        }
        notes: list[str] = []
        tool_env, tool_note = await cc._project_tool_env(cwd, packet)
        venv = tool_env if isinstance(tool_env, Path) else None
        deps = tool_env if isinstance(tool_env, sandbox_deps.DepsPlan) else None
        if venv is not None:
            container_env.update(cc._PROJECT_ENV_VARS)
        if deps is not None:
            container_env.update(cc._deps_env(deps))
            notes.append(cc._deps_note(deps))
        if cc._git_mountable(cwd):
            notes.append(cc.GIT_NOTE)
        if read_only:
            notes.append("The working directory is mounted READ-ONLY for this run.")
        text = "\n\n".join([prompt, *notes]) if notes else prompt
        resume = "resume" in argv
        audit["tool_env"] = tool_note
        audit["login"] = "api_key" if key else "account_home"
        req = task_runtime.RuntimeRequest(
            task_id=str(packet.task_id) if packet.task_id else "unknown",
            tenant_id=str(packet.tenant_id) if packet.tenant_id else "unknown",
            driver=self.name,
            image=settings.driver_codex_sandbox_image,
            command=container_command(argv, text, resume=resume),
            workspace=cwd,
            workspace_read_only=read_only,
            account_home=home,
            tool_env=venv,
            read_only_binds=tuple((m.source, m.target) for m in deps.mounts) if deps else (),
            env=container_env,
            secret_env=secret_env,
            egress_allowlist=tuple(settings.driver_codex_runtime_egress_allowlist_list),
            memory=settings.driver_codex_sandbox_memory,
            cpus=settings.driver_codex_sandbox_cpus,
            pids_limit=settings.driver_runtime_pids_limit,
            timeout=timeout,
            on_stdout_line=on_stdout_line,
        )
        try:
            outcome = await task_runtime.runtime.run(req)
        except SandboxUnavailableError as exc:
            meta = getattr(exc, "runtime_metadata", None)
            if meta:
                audit["runtime"] = meta
            if "timed out" in str(exc):
                return CliRun(None, b"", str(exc).encode(), timed_out=True)
            raise
        audit["runtime"] = outcome.metadata
        return CliRun(outcome.returncode, outcome.stdout.encode(), outcome.stderr.encode())

    def new_parser(self) -> CodexEventParser:
        return CodexEventParser()

    def run_metadata(self, *, read_only: bool) -> dict:
        if task_mode():
            return {
                "sandbox": TASK_SANDBOX_MODE,
                # The task runtime is the boundary: no host shell, and the only
                # host files are the worktree and the account's own home.
                "host_shell": "none",
                "host_files": "worktree_and_account_home",
            }
        return {
            "sandbox": "read-only" if read_only else "workspace-write",
            "host_shell": "codex_sandbox",
            # Codex's sandbox confines writes and network, not reads.
            "host_files": "read_unconfined",
        }

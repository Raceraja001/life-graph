"""The codex driver in the per-task runtime (driver_codex_sandbox="task").

Against a fake docker (tests/unit/test_task_runtime.py:FakeDocker): what the
codex container is given -- the worktree, its agent account's own CODEX_HOME,
the OpenAI-only egress allowlist -- and what it is refused: the owner's
~/.codex, any other host path, the API process's environment, a run without
an account. The real-docker boundary is scripts/runtime_security_probe.py.
"""

from __future__ import annotations

import json
import os
import uuid
from pathlib import Path

import pytest

from life_graph.config import settings
from life_graph.drivers import accounts_hook, codex
from life_graph.drivers.base import ContextPacket
from life_graph.drivers.codex import CodexDriver
from life_graph.services import sandbox_images
from life_graph.services.agent_accounts import homes
from life_graph.services.agent_accounts.env import AccountEnv
from life_graph.services.dev import sandbox, task_runtime
from life_graph.services.dev.sandbox import Bind, SandboxPolicyError, SandboxSpec
from tests.unit.test_task_runtime import FakeDocker

CODEX_OK = "\n".join(
    json.dumps(e)
    for e in (
        {"type": "thread.started", "thread_id": "0199a213-81c0-7800-8aa1-bbab2a035a53"},
        {"type": "item.completed", "item": {"id": "1", "type": "agent_message", "text": "done"}},
        {"type": "turn.completed", "usage": {"input_tokens": 3, "output_tokens": 1}},
    )
)


@pytest.fixture
def env(tmp_path, monkeypatch):
    """Task mode on; bind roots, the accounts root and a fake docker under tmp."""
    monkeypatch.setattr("tempfile.gettempdir", lambda: str(tmp_path / "tmp"))
    monkeypatch.setattr(settings, "verifier_sandbox_cache_dir", str(tmp_path / "cache" / "envs"))
    monkeypatch.setattr(settings, "driver_accounts_home_root", str(tmp_path / "agent-homes"))
    monkeypatch.setattr(settings, "driver_codex_sandbox", "task")
    monkeypatch.setattr(settings, "driver_codex_enabled", True)
    monkeypatch.setattr(settings, "driver_allow_host_shell", False)
    monkeypatch.setattr(settings, "driver_runtime_project_tools", False)
    monkeypatch.setattr(settings, "driver_codex_sandbox_image", "life-graph-codex-driver:test")
    worktree = tmp_path / "tmp" / "lg-tenants" / "t1" / "lg_dispatch_x" / "wt_1"
    worktree.mkdir(parents=True)
    (worktree / "README.md").write_text("hi\n")
    docker = FakeDocker(**{"run driver": sandbox.SandboxResult(0, CODEX_OK, "")})
    monkeypatch.setattr(task_runtime, "runtime", task_runtime.DockerTaskRuntime(docker))
    account = uuid.uuid4()
    home = homes.ensure_home("t1", "codex", account)
    return {"worktree": worktree, "docker": docker, "home": home, "account": account}


def _lease(
    home: Path | None, account=None, kind="subscription", key=None
) -> accounts_hook.AccountLease:
    lease = accounts_hook.AccountLease(driver="codex", tenant_id="t1")
    if home is None:
        return lease
    overlay = {"CODEX_HOME": str(home)}
    if key:
        overlay["CODEX_API_KEY"] = key
    lease.account_id, lease.name, lease.kind = account or uuid.uuid4(), "codex-lg", kind
    lease.env = AccountEnv(driver="codex", kind=kind, overlay=overlay)
    return lease


def _use_lease(monkeypatch, lease):
    async def acquire(*_a, **_k):
        return lease

    async def release(*_a, **_k):
        return None

    monkeypatch.setattr(accounts_hook, "acquire", acquire)
    monkeypatch.setattr(accounts_hook, "release", release)


def _packet(path: Path, **kw) -> ContextPacket:
    return ContextPacket(
        task_id=uuid.uuid4(),
        tenant_id="t1",
        task_type=kw.pop("task_type", "code_change"),
        instruction="append 'ok' to README.md",
        project_context={"path": str(path), "isolation": False},
        **kw,
    )


def _mounts(argv: list[str]) -> list[str]:
    return [argv[i + 1] for i, a in enumerate(argv) if a == "--mount"]


# ── The command line ───────────────────────────────────────────


def test_task_mode_runs_codex_unsandboxed_inside_the_container(env, tmp_path):
    argv, _ = CodexDriver().build_argv(
        "/usr/local/bin/codex", env["worktree"], read_only=False, scratch=tmp_path
    )
    assert argv[argv.index("-s") + 1] == "danger-full-access"
    assert "--skip-git-repo-check" in argv
    # Still never the bypass flag, still no approvals, still no web search.
    assert "--dangerously-bypass-approvals-and-sandbox" not in argv
    assert 'approval_policy="never"' in argv and 'web_search="disabled"' in argv
    cmd = codex.container_command(argv, "-p looks like a flag", resume=False)
    assert cmd[0] == sandbox.CODEX_CLI
    assert cmd[-2:] == ("--", "-p looks like a flag")


def test_resume_puts_the_session_after_the_separator(env, tmp_path):
    sid = "0199a213-81c0-7800-8aa1-bbab2a035a53"
    argv, _ = CodexDriver().build_argv(
        "codex", env["worktree"], read_only=True, scratch=tmp_path, resume=sid
    )
    assert 'sandbox_mode="danger-full-access"' in argv
    cmd = codex.container_command(argv, "go on", resume=True)
    assert cmd[-3:] == ("--", sid, "go on")


def test_host_mode_is_unchanged(env, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "driver_codex_sandbox", "none")
    argv, _ = CodexDriver().build_argv("codex", env["worktree"], read_only=False, scratch=tmp_path)
    assert argv[argv.index("-s") + 1] == "workspace-write"
    assert CodexDriver().refusal(_packet(env["worktree"])) is not None  # host shell refused
    monkeypatch.setattr(settings, "driver_codex_sandbox", "task")
    assert CodexDriver().refusal(_packet(env["worktree"])) is None


# ── A dispatch ─────────────────────────────────────────────────


async def test_no_account_fails_closed_before_docker(env, monkeypatch):
    _use_lease(monkeypatch, _lease(None))
    # Even with the owner's login sitting in the environment.
    monkeypatch.setenv("CODEX_HOME", str(Path.home() / ".codex"))
    result = await CodexDriver().dispatch(_packet(env["worktree"]), env["worktree"])
    assert not result.success
    assert result.metadata["exit_status"] == "sandbox_unavailable"
    assert "agent account" in result.error and "~/.codex is never used" in result.error
    assert env["docker"].calls == []


async def test_dispatch_mounts_only_the_worktree_and_the_account_home(env, monkeypatch):
    _use_lease(monkeypatch, _lease(env["home"], env["account"]))
    monkeypatch.setenv("CODEX_HOME", str(Path.home() / ".codex"))
    monkeypatch.setenv("LIFE_GRAPH_DATABASE_URL", "postgresql://u:p@db/x")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-should-never-leak-0123456789")
    result = await CodexDriver().dispatch(_packet(env["worktree"]), env["worktree"])
    assert result.success, result.error
    assert result.output == "done"
    md = result.metadata
    assert md["boundary"] == "task" and md["sandbox"] == "danger-full-access"
    assert md["login"] == "account_home"
    assert md["runtime"]["image"] == "life-graph-codex-driver:test"
    assert md["runtime"]["egress_allowlist"] == ["chatgpt.com", "auth.openai.com", "api.openai.com"]

    argv = env["docker"].first("run driver")
    joined = " ".join(argv)
    mounts = _mounts(argv)
    assert len(mounts) == 2
    assert f"type=bind,source={env['worktree'].resolve()},target=/work" in mounts
    assert f"type=bind,source={env['home']},target=/codex-home" in mounts  # read-write
    assert "-v" not in argv
    # Nothing of the host's environment, the owner's home or the app's config.
    assert "LIFE_GRAPH_" not in joined
    assert ".codex" not in joined and "sk-should-never-leak" not in joined
    assert "OPENAI_API_KEY" not in joined
    assert argv[argv.index("-e") :].count("CODEX_HOME=/codex-home") == 1
    assert env["docker"].envs[env["docker"].calls.index(argv)] is None  # no secret by name
    # The prompt is the last argument, after the separator.
    assert argv[-2] == "--" and "append 'ok' to README.md" in argv[-1]
    assert sandbox.CODEX_CLI in argv


async def test_proxy_allows_only_the_openai_hosts(env, monkeypatch):
    _use_lease(monkeypatch, _lease(env["home"]))
    await CodexDriver().dispatch(_packet(env["worktree"]), env["worktree"])
    proxy = env["docker"].first("run proxy")
    origins = [proxy[i + 1] for i, a in enumerate(proxy) if a == "--allowed-origin"]
    assert origins == [
        "https://chatgpt.com",
        "https://auth.openai.com",
        "https://api.openai.com",
    ]
    assert not any("anthropic" in o or "npmjs" in o or "pypi" in o for o in origins)


async def test_a_plan_mounts_the_worktree_read_only(env, monkeypatch):
    _use_lease(monkeypatch, _lease(env["home"]))
    await CodexDriver().dispatch(_packet(env["worktree"], task_type="plan"), env["worktree"])
    mounts = _mounts(env["docker"].first("run driver"))
    assert f"type=bind,source={env['worktree'].resolve()},target=/work,readonly" in mounts


async def test_an_api_key_account_passes_its_key_by_name_only(env, monkeypatch):
    key = "sk-proj-" + "a" * 40
    _use_lease(monkeypatch, _lease(env["home"], kind="api_key", key=key))
    result = await CodexDriver().dispatch(_packet(env["worktree"]), env["worktree"])
    assert result.success, result.error
    argv = env["docker"].first("run driver")
    assert key not in " ".join(argv)
    assert "CODEX_API_KEY" in argv  # -e NAME, value from the docker client's env
    assert env["docker"].envs[env["docker"].calls.index(argv)] == {"CODEX_API_KEY": key}


async def test_an_unsafe_account_home_is_refused(env, monkeypatch):
    os.chmod(env["home"], 0o755)
    _use_lease(monkeypatch, _lease(env["home"]))
    result = await CodexDriver().dispatch(_packet(env["worktree"]), env["worktree"])
    assert result.metadata["exit_status"] == "sandbox_unavailable"
    assert not env["docker"].has("run driver")


async def test_a_timeout_is_reported_as_one(env, monkeypatch):
    async def slow(_argv):
        raise sandbox.SandboxUnavailableError("sandboxed command timed out after 5s")

    env["docker"].overrides["run driver"] = slow
    _use_lease(monkeypatch, _lease(env["home"]))
    result = await CodexDriver().dispatch(_packet(env["worktree"]), env["worktree"], timeout=5)
    assert result.metadata["exit_status"] == "timeout"


# ── The validator's account-home rule ──────────────────────────


def _spec(env, home_source: str, target: str = sandbox.CODEX_HOME_TARGET) -> SandboxSpec:
    return SandboxSpec(
        name="lg-rt-0123456789abcdef",
        image="life-graph-codex-driver:test",
        role="driver",
        user="1000:1000",
        network="lg-rt-net-0123456789abcdef",
        binds=(
            Bind(str(env["worktree"].resolve()), sandbox.WORK),
            Bind(home_source, target, account_home=True),
        ),
    )


def test_validator_accepts_a_private_codex_account_home(env):
    sandbox.validate_spec(_spec(env, str(env["home"])))


@pytest.mark.parametrize(
    "case",
    ["owner_codex", "claude_home", "wrong_target", "group_readable", "symlink", "root_itself"],
)
def test_validator_refuses_anything_else_as_an_account_home(env, tmp_path, case):
    target = sandbox.CODEX_HOME_TARGET
    if case == "owner_codex":
        src = tmp_path / "home" / ".codex"
        src.mkdir(parents=True, mode=0o700)
    elif case == "claude_home":
        src = homes.ensure_home("t1", "claude_code", uuid.uuid4())
    elif case == "wrong_target":
        src, target = env["home"], "/root/.codex"
    elif case == "group_readable":
        src = homes.ensure_home("t1", "codex", uuid.uuid4())
        os.chmod(src, 0o750)
    elif case == "symlink":
        src = env["home"].with_name("link")
        src.symlink_to(env["home"])
    else:
        src = homes.root()
    with pytest.raises(SandboxPolicyError):
        sandbox.validate_spec(_spec(env, str(src), target))


def test_an_account_home_is_not_an_ordinary_bind(env):
    # Without the account_home type, the accounts root is outside every bind root.
    spec = _spec(env, str(env["home"]))
    plain = SandboxSpec(**{**spec.__dict__, "binds": (spec.binds[0], Bind(str(env["home"]), "/x"))})
    with pytest.raises(SandboxPolicyError, match="outside the runtime's bind roots"):
        sandbox.validate_spec(plain)


# ── One run per home ───────────────────────────────────────────


async def test_runs_on_one_home_are_serialized(env, monkeypatch):
    monkeypatch.setattr(codex, "HOME_LOCK_POLL", 0.01)
    async with codex.home_lock(env["home"], timeout=1):
        with pytest.raises(sandbox.SandboxUnavailableError, match="busy"):
            async with codex.home_lock(env["home"], timeout=0.05):
                pass
    async with codex.home_lock(env["home"], timeout=0.05) as waited:
        assert waited < 0.05
    # The lock file sits beside the home, not in the mounted directory.
    assert not any(p.name.endswith(".lock") for p in env["home"].iterdir())


# ── Sandbox images (PR #504's health check and self-heal) ──────


def test_the_codex_image_is_a_configured_sandbox_image(env, monkeypatch):
    monkeypatch.setattr(settings, "driver_claude_sandbox", "none")
    monkeypatch.setattr(settings, "verifier_sandbox", "none")
    specs = {s.role: s for s in sandbox_images.configured()}
    assert set(specs) == {"codex_driver", "egress"}
    assert specs["codex_driver"].image == "life-graph-codex-driver:test"
    assert sandbox_images._build_argv(specs["codex_driver"]) == [
        "bash",
        "docker/codex-driver/build.sh",
        "life-graph-codex-driver:test",
    ]
    monkeypatch.setattr(settings, "driver_codex_sandbox", "none")
    assert sandbox_images.configured() == []


def test_the_image_pins_match_the_claude_image():
    repo = Path(__file__).resolve().parents[2]
    claude = (repo / "docker/claude-driver/Dockerfile").read_text()
    codex_df = (repo / "docker/codex-driver/Dockerfile").read_text()
    for line in claude.splitlines():
        # The Playwright stage is ui-check's (claude_code UI tasks only), not codex's.
        if line.startswith(("FROM ", "RUN pip install")) and " AS playwright" not in line:
            assert line in codex_df.splitlines(), line
    build = (repo / "docker/codex-driver/build.sh").read_text()
    assert "--label life-graph.keep=true" in build
    # Only the binaries are copied in; never anything from a CODEX_HOME.
    copies = [ln for ln in build.splitlines() if ln.strip().startswith("cp ")]
    assert len(copies) == 3 and not any(".codex" in c or "auth" in c for c in copies)

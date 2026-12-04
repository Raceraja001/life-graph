"""Container sandbox for the verifier chain.

A verifier that runs a project's tests executes whatever code the agent just
wrote — ``conftest.py`` is arbitrary Python — and it used to do so on the
host, as the Life Graph user, with every credential that user can read. The
worktree isolation in :mod:`life_graph.drivers.workdir` separates the agent's
*files* from the live checkout; it does nothing about *execution*.

With ``LIFE_GRAPH_VERIFIER_SANDBOX=docker`` each check runs in a throwaway
container instead, in two phases:

1. **Setup** (registries only). Installs the project's dependencies into a
   venv keyed by the image, the setup command and the dependency manifests.
   The worktree is mounted read-only and nothing from the host besides it is
   visible. The manifests are agent-edited, so they are checked first
   (:mod:`setup_guard`: no direct URL, VCS, index override or outside path
   unless the registry's ``sandbox_setup_allow`` says so), and the container
   sits on an internal network whose only way out is the task runtime's
   egress proxy, allowing just the toolchain's package registries
   (``verifier_setup_egress_*``). A build script that phones home reaches
   nothing else. The venv is built under a temporary name and renamed into
   place only on success, so a half-built or concurrent setup is never reused.
2. **Check** (``--network none``). Worktree and venv both read-only, root
   filesystem read-only, all capabilities dropped, no privilege escalation,
   memory/CPU/PID limits, host uid. A read-only worktree also means test code
   cannot rewrite files after they were checked but before they are landed.

The setup command comes from the project registry
(``Project.scan_metadata["sandbox_setup"]``), never from the worktree — the
agent controls the worktree.

Anything that stops the sandbox from running is reported as
:class:`SandboxUnavailableError`, which verifiers turn into *inconclusive*: a
check that did not run is never a pass.

The second half of this module is the **errand sandbox chassis**: a
:class:`SandboxSpec` describing a container, a :func:`validate_spec` that
refuses any spec which would hand an errand a way out (a host mount, the
docker socket, privileged or host networking, anything credential-shaped in
the environment), and a :class:`SandboxManager` that starts, stops and
inspects those containers through an injectable runner. The two images it
describes live in ``Dockerfile.browser`` and ``Dockerfile.workspace``, and
``compose.sandbox.yaml`` declares the same two containers for a human to
bring up by hand; :func:`compose_violations` checks that file against the
very same policy, so the reviewed-by-hand path and the programmatic path
cannot drift apart.
"""

from __future__ import annotations

import asyncio
import contextlib
import hashlib
import ipaddress
import logging
import os
import re
import shutil
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Protocol

from life_graph.config import settings
from life_graph.services.agent_accounts import homes
from life_graph.services.dev import sandbox_budget, sandbox_git

if TYPE_CHECKING:
    from life_graph.services.dev.sandbox_deps import DepsPlan

logger = logging.getLogger(__name__)

WORK = "/work"
VENV = "/venv"
# Where docker/claude-driver/Dockerfile installs the CLI.
DRIVER_CLI = "/usr/local/bin/claude"
# Where docker/codex-driver/Dockerfile installs the CLI, and where a codex task
# runtime mounts the run's agent-account home (CODEX_HOME).
CODEX_CLI = "/usr/local/bin/codex"
CODEX_HOME_TARGET = "/codex-home"

# Files whose content decides what the setup phase installs.
_MANIFESTS: tuple[str, ...] = (
    "uv.lock",
    "pyproject.toml",
    "requirements.txt",
    "requirements-dev.txt",
)

# Used when the project registry names no setup command. Installs
# dependencies only: the project itself is imported from /work via PYTHONPATH,
# which keeps the worktree read-only during setup.
DEFAULT_SETUP = (
    "if [ -f uv.lock ]; then uv sync --frozen --no-install-project; "
    f"elif [ -f requirements.txt ]; then uv pip install --python {VENV}/bin/python "
    "-r requirements.txt; "
    "fi"
)

# Always runs before the setup command. System site-packages keep the image's
# pytest/ruff visible as a fallback for projects that don't install their own.
_CREATE_VENV = (
    f"set -e; uv venv --quiet --allow-existing --system-site-packages "
    f"--python /usr/local/bin/python3 {VENV}; "
)

SETUP_TIMEOUT = 900

# ── Node toolchain ───────────────────────────────────────────
#
# A project whose registry sets ``sandbox_toolchain: node`` is checked in the
# Node image instead. Its dependencies cannot go in /work/node_modules (the
# worktree is mounted read-only, by design), so setup installs them into a
# cached directory, and checks mount that at /node_modules: Node's module
# resolution walks up from /work to /, so `import "vitest"` in /work/tests
# finds /node_modules/vitest with no config at all.
NODE_DEPS = "/node_modules"
_NODE_MANIFESTS: tuple[str, ...] = (
    "package.json",
    "package-lock.json",
    "npm-shrinkwrap.json",
)
# Runs in the cache directory after the manifests are copied there. npm only:
# a pnpm/yarn lockfile falls back to `npm install` from package.json.
NODE_DEFAULT_SETUP = (
    "if [ -f package-lock.json ] || [ -f npm-shrinkwrap.json ]; "
    "then npm ci --no-audit --no-fund --loglevel=error; "
    "else npm install --no-audit --no-fund --loglevel=error; fi"
)


def node_toolchain(ctx: dict) -> bool:
    """Whether the project registry put this project on the Node toolchain."""
    return (ctx.get("sandbox_toolchain") or "").strip().lower() == "node"


# ── Bun toolchain (workspaces) ───────────────────────────────
#
# ``sandbox_toolchain: bun`` (decision record: race-app
# docs/research/2026-11-28-bun-sandbox/04-decision.md). Checks run in the Node
# image, which carries a pinned Bun binary. Bun's isolated linker gives every
# workspace its own node_modules, so setup installs from the manifests only
# (root package.json, the lockfile, each workspace package.json: see
# sandbox_bun.py) and checks mount each node_modules read-only at the same
# path under /work (sandbox_deps.deps_mounts), in place: no /tmp copy.
BUN_DEFAULT_SETUP = "bun install --frozen-lockfile --ignore-scripts"
# Printed after the setup command; the ready check reads it back.
_BUN_READY_MARK = "LG_BUN_READY"
# Env for every Bun container: a writable install cache and no telemetry
# (checks have no network, so a crash reporter would only wait).
BUN_ENV: dict[str, str] = {"BUN_INSTALL_CACHE_DIR": "/tmp/.bun", "DO_NOT_TRACK": "1"}


def bun_toolchain(ctx: dict) -> bool:
    """Whether the project registry put this project on the Bun toolchain."""
    return (ctx.get("sandbox_toolchain") or "").strip().lower() == "bun"


# ── JVM toolchain (Gradle: Kotlin, Java, Android) ────────────
#
# A project whose registry sets ``sandbox_toolchain: jvm`` is checked in the
# JVM image. Setup (network on) runs the project's Gradle wrapper on a copy of
# the worktree with a cached Gradle home: the wrapper downloads Gradle, an init
# script of ours resolves every configuration, and the build files are
# compiled. It never runs the tests — test code never sees the network. Checks
# (network off) mount that home read-only, read dependencies through
# GRADLE_RO_DEP_CACHE, and run Gradle from the cached distribution, offline, on
# a copy of the worktree under /tmp (Gradle writes build/ next to the code).
GRADLE_RO = "/gradle-ro"
_GRADLE_MANIFESTS: tuple[str, ...] = (
    "settings.gradle.kts",
    "settings.gradle",
    "build.gradle.kts",
    "build.gradle",
    "app/build.gradle.kts",
    "app/build.gradle",
    "gradle.properties",
    "gradle/libs.versions.toml",
    "gradle/wrapper/gradle-wrapper.properties",
)
# Resolves every resolvable configuration of every project, so the offline
# check finds each dependency in the cache. Ours, not the worktree's.
_GRADLE_RESOLVE_ALL = """\
allprojects {
    tasks.register("lgResolveAll") {
        doLast {
            configurations.findAll { it.canBeResolved }.each { c ->
                try { c.resolve() } catch (Exception ignored) { }
            }
        }
    }
}
"""
# Bump when the setup recipe below changes (it is part of the cache key).
_GRADLE_SETUP_VERSION = "3"
# Kotlin's compiler daemon is a separate process the sandbox cannot keep.
_GRADLE_FLAGS = "--no-daemon --console=plain -Pkotlin.compiler.execution.strategy=in-process"
_GRADLE_JVMARGS = "-Dorg.gradle.jvmargs=-Xmx2g"
# The Android plugin writes ~/.android and Java reads user.home from the
# image's passwd (/home/ubuntu, read-only here): both go to the writable /tmp.
_JVM_HOME_ENV = (
    "-e",
    "ANDROID_USER_HOME=/tmp/.android",
    "-e",
    "JAVA_TOOL_OPTIONS=-Duser.home=/tmp",
)
# What runs `gradle` in a check: the distribution the setup downloaded.
_GRADLE_BIN = f"$(ls -d {GRADLE_RO}/wrapper/dists/*/*/gradle-*/bin/gradle | head -1)"


def jvm_toolchain(ctx: dict) -> bool:
    """Whether the project registry put this project on the JVM (Gradle) toolchain."""
    return (ctx.get("sandbox_toolchain") or "").strip().lower() == "jvm"


def _is_android(workdir: Path) -> bool:
    """An Android build: the plugin by id, or through the version catalogue
    (``alias(libs.plugins.android.application)``, which names no id)."""
    markers = ("com.android", "plugins.android.", "plugins.android.application")
    for name in ("app/build.gradle.kts", "app/build.gradle", "build.gradle.kts", "build.gradle"):
        f = workdir / name
        if f.is_file() and not f.is_symlink():
            text = f.read_text(errors="replace")
            if any(m in text for m in markers):
                return True
    return False


class SandboxUnavailableError(Exception):
    """The sandbox could not run the check. The message explains why."""


@dataclass
class SandboxResult:
    """Outcome of a command run inside the sandbox."""

    returncode: int
    stdout: str
    stderr: str


def enabled() -> bool:
    return settings.verifier_sandbox == "docker"


def driver_sandbox_enabled() -> bool:
    """Whether the claude_code driver is meant to run in a container ("docker" or "task").

    "docker" still counts, so that mode is never treated as the host: it is
    fenced, and every dispatch in it fails closed
    (:func:`refuse_legacy_driver_sandbox`).
    """
    return settings.driver_claude_sandbox in ("docker", "task")


def task_runtime_enabled() -> bool:
    """Whether the claude_code driver uses the per-task runtime (task_runtime.py)."""
    return settings.driver_claude_sandbox == "task"


def driver_creds_root() -> Path:
    """Where :func:`stage_credentials` puts its throwaway copies."""
    return _cache_root().parent / "driver-creds"


def _cache_root() -> Path:
    raw = settings.verifier_sandbox_cache_dir or "~/.cache/life-graph/verifier-envs"
    return Path(raw).expanduser()


def _limits(*, memory: str, cpus: str) -> list[str]:
    """The ceilings of a check container; *cpus* is capped to its share of the
    host budget (sandbox_budget.container_cpus), and its weight is lowered."""
    return [
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges",
        "--pids-limit",
        "512",
        "--memory",
        memory,
        "--cpus",
        sandbox_budget.container_cpus(cpus),
        *sandbox_budget.cpu_share_args(),
        "--user",
        f"{os.getuid()}:{os.getgid()}",
    ]


async def _kill_container(container: str | None) -> None:
    if not container:
        return
    killer = await asyncio.create_subprocess_exec(
        "docker",
        "kill",
        container,
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.DEVNULL,
    )
    await killer.wait()


async def _exec(
    argv: list[str],
    timeout: int,
    container: str | None = None,
    env: dict | None = None,
    on_stdout_line=None,
) -> SandboxResult:
    """Run a docker CLI command, killing the container itself on timeout.

    Killing the ``docker run`` client does not stop the container it started,
    so a timed-out check would keep running unattended without the explicit
    ``docker kill``.

    A foreground ``docker run`` (a check or a setup) first takes one of the
    host-wide slots (sandbox_budget.verify_slot); *timeout* starts once it has
    one. Detached starts and other docker commands do not wait.
    """
    if argv[:2] == ["docker", "run"] and "--detach" not in argv:
        async with sandbox_budget.verify_slot(container or "check"):
            return await _exec_now(argv, timeout, container, env, on_stdout_line)
    return await _exec_now(argv, timeout, container, env, on_stdout_line)


async def _exec_now(
    argv: list[str],
    timeout: int,
    container: str | None,
    env: dict | None,
    on_stdout_line,
) -> SandboxResult:
    try:
        proc = await asyncio.create_subprocess_exec(
            *argv,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            # Extra variables for the docker CLI itself (e.g. a key passed to
            # the container by name); the parent environment is kept.
            env={**os.environ, **env} if env else None,
            limit=16 * 1024 * 1024,  # a streamed line can be a whole file read
        )
    except FileNotFoundError as exc:
        raise SandboxUnavailableError("docker CLI not found") from exc
    try:
        from life_graph.drivers.host_exec import communicate_streaming

        out, err = await communicate_streaming(proc, timeout, on_stdout_line)
    except TimeoutError:
        await _kill_container(container)
        proc.kill()
        await proc.communicate()
        raise SandboxUnavailableError(f"sandboxed command timed out after {timeout}s") from None
    except (asyncio.CancelledError, Exception) as exc:
        # Cancelled, or reading its output failed (e.g. a line over the pipe
        # limit): the container must not be left running -- killing the docker
        # client alone does not stop it.
        await _kill_container(container)
        with contextlib.suppress(ProcessLookupError):
            proc.kill()
        if isinstance(exc, asyncio.CancelledError):
            raise
        raise SandboxUnavailableError(f"reading the sandboxed command failed: {exc}") from exc
    return SandboxResult(
        returncode=proc.returncode if proc.returncode is not None else -1,
        stdout=out.decode("utf-8", errors="replace"),
        stderr=err.decode("utf-8", errors="replace"),
    )


async def _image_id() -> str:
    image = settings.verifier_sandbox_image
    res = await _exec(["docker", "image", "inspect", "--format", "{{.Id}}", image], timeout=30)
    if res.returncode != 0:
        raise SandboxUnavailableError(
            f"sandbox image {image!r} not available — build it with "
            f"`docker build -t {image} docker/verifier`"
        )
    return res.stdout.strip()


def _env_key(
    workdir: Path, image_id: str, setup: str, manifests: tuple[str, ...] = _MANIFESTS
) -> str:
    h = hashlib.sha256()
    h.update(image_id.encode())
    h.update(b"\0" + setup.encode())
    for name in manifests:
        f = workdir / name
        h.update(b"\0" + name.encode() + b"\0")
        if f.is_file() and not f.is_symlink():
            h.update(f.read_bytes())
    return h.hexdigest()[:24]


_setup_locks: dict[str, asyncio.Lock] = {}


def _check_manifests(
    workdir: Path,
    toolchain: str,
    allow,
    gradle_manifests: tuple[str, ...] = (),
    manifests: tuple[str, ...] = (),
) -> None:
    """Refuse setup for manifests that fetch from outside the allowed registries.

    Runs before the cache lookup, so a cached env is never handed out for
    manifests the policy refuses. See :mod:`setup_guard`.
    """
    from life_graph.services.dev import setup_guard

    setup_guard.check(
        workdir, toolchain, allow, gradle_manifests=gradle_manifests, manifests=manifests
    )


@contextlib.asynccontextmanager
async def _setup_egress(toolchain: str, allow):
    """The setup container's network: internal, out only via the egress proxy.

    Yields a :class:`task_runtime.SetupEgress`. The proxy relays only to the
    toolchain's registries (``verifier_setup_egress_<toolchain>``) plus the
    project registry's ``sandbox_setup_allow`` hosts.
    """
    from life_graph.services.dev import setup_guard, task_runtime

    hosts = setup_guard.egress_hosts(toolchain, allow)
    async with task_runtime.runtime.setup_egress(hosts) as egress:
        yield egress


# Loopback is the only destination that bypasses the egress proxy. Without a
# NO_PROXY, a project's tests that start a server on 127.0.0.1 and call it
# were sent to the proxy and failed (race-app, 2026-11-28). Both spellings are
# set because tools differ on which one they read.
LOOPBACK_NO_PROXY: tuple[str, ...] = ("localhost", "127.0.0.1", "::1")
NO_PROXY_KEYS: tuple[str, ...] = ("NO_PROXY", "no_proxy")


def _is_loopback_entry(entry: str) -> bool:
    """True when a NO_PROXY entry names only loopback (``localhost``, ``127.0.0.0/8``, ``::1``)."""
    if entry.lower() == "localhost":
        return True
    try:
        return ipaddress.ip_network(entry.strip("[]"), strict=False).is_loopback
    except ValueError:
        return False


def loopback_no_proxy(existing: str | None = None) -> str:
    """The NO_PROXY value for a proxied sandbox container: loopback, nothing else.

    *existing* (a NO_PROXY already configured) is merged in, but only its
    loopback entries survive: anything else would be a destination that skips
    the proxy, and dropping it is logged.
    """
    entries = list(LOOPBACK_NO_PROXY)
    seen = {e.lower() for e in entries}
    dropped: list[str] = []
    for raw in (existing or "").split(","):
        entry = raw.strip()
        if not entry or entry.lower().strip("[]") in seen:
            continue
        if _is_loopback_entry(entry):
            entries.append(entry)
            seen.add(entry.lower().strip("[]"))
        else:
            dropped.append(entry)
    if dropped:
        logger.warning("NO_PROXY: non-loopback entries not passed to the sandbox: %s", dropped)
    return ",".join(entries)


def proxy_env(proxy_url: str, existing: dict[str, str] | None = None) -> dict[str, str]:
    """The proxy variables for a sandbox container behind *proxy_url*.

    ``HTTP(S)_PROXY`` in both spellings, plus ``NO_PROXY``/``no_proxy`` set to
    the loopback set (merged with any loopback entries already in *existing*).
    """
    current = existing or {}
    merged = ",".join(current[k] for k in NO_PROXY_KEYS if current.get(k))
    no_proxy = loopback_no_proxy(merged)
    env = {name: proxy_url for name in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy")}
    env.update(dict.fromkeys(NO_PROXY_KEYS, no_proxy))
    return env


def _setup_net_args(egress, toolchain: str) -> list[str]:
    """``docker run`` arguments that put a setup container behind *egress*.

    The network is what enforces it (no route but the proxy); the proxy
    variables are what make the tools use the proxy at all.
    """
    url = egress.proxy_url
    args = ["--network", egress.network]
    for key in sorted(egress.labels):
        args += ["--label", f"{key}={egress.labels[key]}"]
    args += ["--label", f"{RUNTIME_LABEL}.role=setup"]
    for name, value in proxy_env(url).items():
        args += ["-e", f"{name}={value}"]
    if toolchain in ("node", "bun"):
        args += ["-e", f"npm_config_proxy={url}", "-e", f"npm_config_https_proxy={url}"]
    return args


def _jvm_proxy_options(egress) -> str:
    """JVM system properties for the proxy: the wrapper and Gradle ignore *_PROXY."""
    host, port = egress.proxy_host, egress.proxy_port
    return (
        f"-Dhttps.proxyHost={host} -Dhttps.proxyPort={port} "
        f"-Dhttp.proxyHost={host} -Dhttp.proxyPort={port}"
    )


async def prepare_env(workdir: Path, setup: str | None = None, *, allow=None) -> Path:
    """Return a host directory holding the project's venv, building it if needed.

    *allow* is the project registry's ``sandbox_setup_allow``: extra hosts
    (and ``path``) the manifests and the setup's egress may use.

    Raises:
        SandboxUnavailableError: docker or the image is missing, setup failed,
            or the manifests were refused (:class:`setup_guard.SetupRefusedError`).
    """
    _check_manifests(workdir, "python", allow)
    image_id = await _image_id()
    command = setup or DEFAULT_SETUP
    key = _env_key(workdir, image_id, command)
    root = _cache_root()
    ready = root / key

    lock = _setup_locks.setdefault(key, asyncio.Lock())
    async with lock:
        if ready.is_dir():
            return ready

        root.mkdir(parents=True, exist_ok=True)
        partial = root / f"{key}.partial-{uuid.uuid4().hex[:8]}"
        partial.mkdir()
        (partial / ".uv-cache").mkdir()
        try:
            async with _setup_egress("python", allow) as egress:
                container = egress.container
                argv = [
                    "docker",
                    "run",
                    "--rm",
                    "--name",
                    container,
                    *_setup_net_args(egress, "python"),
                    *_limits(
                        memory=settings.verifier_sandbox_memory,
                        cpus=settings.verifier_sandbox_cpus,
                    ),
                    "-e",
                    "HOME=/tmp",
                    "-e",
                    f"UV_CACHE_DIR={VENV}/.uv-cache",
                    "-e",
                    "UV_LINK_MODE=copy",
                    "-e",
                    f"UV_PROJECT_ENVIRONMENT={VENV}",
                    "-e",
                    "UV_PYTHON_DOWNLOADS=never",
                    "-v",
                    f"{workdir}:{WORK}:ro",
                    "-v",
                    f"{partial}:{VENV}",
                    "-w",
                    WORK,
                    "--entrypoint",
                    "sh",
                    settings.verifier_sandbox_image,
                    "-c",
                    _CREATE_VENV + command,
                ]
                res = await _exec(argv, timeout=SETUP_TIMEOUT, container=container)
            if res.returncode != 0:
                raise SandboxUnavailableError(
                    f"sandbox setup failed (exit {res.returncode}): "
                    f"{(res.stderr or res.stdout)[-800:]}"
                )
            shutil.rmtree(partial / ".uv-cache", ignore_errors=True)
            try:
                partial.rename(ready)
            except OSError:
                # Another process finished the same env first; use theirs.
                shutil.rmtree(partial, ignore_errors=True)
        except BaseException:
            shutil.rmtree(partial, ignore_errors=True)
            raise
    return ready


async def _node_image_id() -> str:
    image = settings.verifier_sandbox_node_image
    res = await _exec(["docker", "image", "inspect", "--format", "{{.Id}}", image], timeout=30)
    if res.returncode != 0:
        raise SandboxUnavailableError(
            f"node sandbox image {image!r} not available — build it with "
            f"`docker build -t {image} docker/verifier-node`"
        )
    return res.stdout.strip()


async def prepare_node_env(workdir: Path, setup: str | None = None, *, allow=None) -> Path:
    """Return a host directory holding the project's ``node_modules``, installing if needed.

    The manifests are copied out of the read-only worktree into the cache
    directory and installed there, with network (setup is the only phase that
    has it). Keyed by image, setup command and manifest contents, like the
    Python venv cache.

    Raises:
        SandboxUnavailableError: docker or the image is missing, no
            package.json, the install failed, or the manifests were refused.
    """
    if not (workdir / "package.json").is_file() or (workdir / "package.json").is_symlink():
        raise SandboxUnavailableError("node toolchain, but the project has no package.json")
    _check_manifests(workdir, "node", allow)
    image_id = await _node_image_id()
    command = setup or NODE_DEFAULT_SETUP
    key = "node-" + _env_key(workdir, image_id, command, _NODE_MANIFESTS)
    root = _cache_root()
    ready = root / key

    lock = _setup_locks.setdefault(key, asyncio.Lock())
    async with lock:
        if (ready / "node_modules").is_dir():
            _mark_used(root, key, workdir, "node")
            return ready
        root.mkdir(parents=True, exist_ok=True)
        partial = root / f"{key}.partial-{uuid.uuid4().hex[:8]}"
        partial.mkdir()
        copy = " ".join(
            f"if [ -f {WORK}/{m} ] && [ ! -L {WORK}/{m} ]; then cp {WORK}/{m} /deps/; fi;"
            for m in _NODE_MANIFESTS
        )
        try:
            async with _setup_egress("node", allow) as egress:
                container = egress.container
                argv = [
                    "docker",
                    "run",
                    "--rm",
                    "--name",
                    container,
                    *_setup_net_args(egress, "node"),
                    *_limits(
                        memory=settings.verifier_sandbox_memory,
                        cpus=settings.verifier_sandbox_cpus,
                    ),
                    "-e",
                    "HOME=/tmp",
                    "-e",
                    "npm_config_cache=/tmp/.npm",
                    "-e",
                    "npm_config_update_notifier=false",
                    "-v",
                    f"{workdir}:{WORK}:ro",
                    "-v",
                    f"{partial}:/deps",
                    "-w",
                    "/deps",
                    "--entrypoint",
                    "sh",
                    settings.verifier_sandbox_node_image,
                    "-c",
                    f"set -e; {copy} {command}",
                ]
                res = await _exec(argv, timeout=SETUP_TIMEOUT, container=container)
            if res.returncode != 0 or not (partial / "node_modules").is_dir():
                raise SandboxUnavailableError(
                    f"node sandbox setup failed (exit {res.returncode}): "
                    f"{(res.stderr or res.stdout)[-800:]}"
                )
            try:
                partial.rename(ready)
            except OSError:
                shutil.rmtree(partial, ignore_errors=True)
        except BaseException:
            shutil.rmtree(partial, ignore_errors=True)
            raise
        _mark_used(root, key, workdir, "node")
    gc_envs_quietly()
    return ready


async def prepare_bun_env(workdir: Path, setup: str | None = None, *, allow=None) -> Path:
    """Return a host directory holding a Bun project's installed workspaces, installing if needed.

    The manifests -- root ``package.json``, ``bun.lock``/``bun.lockb`` and every
    workspace ``package.json`` the root's ``workspaces`` globs expand to
    (:mod:`sandbox_bun`) -- are copied on the host into a ``.partial-``
    directory at their relative paths; the setup container sees only that
    directory, never the worktree. ``bun install --frozen-lockfile
    --ignore-scripts`` (or the registry's ``sandbox_setup``) runs there behind
    the egress proxy (``verifier_setup_egress_bun``). Install scripts never
    run: ``npm_config_ignore_scripts=true`` is set whatever the setup command
    says, unless the registry's ``sandbox_setup_allow`` lists ``scripts``.

    Before the atomic rename the env must pass the ready check
    (:func:`sandbox_bun.ready_problems`): ``bun --version`` works and every
    workspace's dependencies are installed. Otherwise nothing is published.

    Keyed ``"bun-" + _env_key(...)`` over image, setup and the expanded
    manifests; same per-key lock and atomic rename as the other toolchains.

    Raises:
        SandboxUnavailableError: no package.json or lockfile, unsafe
            workspace globs, refused manifests, docker or the image missing,
            the install failed, or the result is not ready.
    """
    from life_graph.services.dev import sandbox_bun, setup_guard

    workspaces = sandbox_bun.expand_workspaces(workdir)
    names = sandbox_bun.manifests(workdir, workspaces)
    command = setup or BUN_DEFAULT_SETUP
    if setup is None and not any(
        sandbox_bun.regular_file(workdir, n) for n in sandbox_bun.LOCKFILES
    ):
        raise SandboxUnavailableError(
            "bun toolchain, but the project has no bun.lock: --frozen-lockfile needs one"
        )
    _check_manifests(workdir, "bun", allow, manifests=names)
    scripts = setup_guard.allows_scripts(allow)
    image_id = await _node_image_id()
    recipe = f"{command}\0scripts={int(scripts)}"
    key = "bun-" + _env_key(workdir, image_id, recipe, names)
    root = _cache_root()
    ready = root / key

    lock = _setup_locks.setdefault(key, asyncio.Lock())
    async with lock:
        if (ready / "node_modules").is_dir():
            _mark_used(root, key, workdir, "bun")
            return ready
        root.mkdir(parents=True, exist_ok=True)
        partial = root / f"{key}.partial-{uuid.uuid4().hex[:8]}"
        partial.mkdir()
        try:
            sandbox_bun.copy_manifests(workdir, names, partial)
            # What is installed must be what was keyed (and scanned).
            if _env_key(partial, image_id, recipe, names) != key.removeprefix("bun-"):
                raise SandboxUnavailableError("bun setup: the manifests changed while copying")
            env = [f"{k}={v}" for k, v in sorted({**BUN_ENV, "HOME": "/tmp"}.items())]
            if not scripts:
                env.append("npm_config_ignore_scripts=true")
            async with _setup_egress("bun", allow) as egress:
                container = egress.container
                argv = [
                    "docker",
                    "run",
                    "--rm",
                    "--name",
                    container,
                    *_setup_net_args(egress, "bun"),
                    *_limits(
                        memory=settings.verifier_sandbox_memory,
                        cpus=settings.verifier_sandbox_cpus,
                    ),
                    *(arg for e in env for arg in ("-e", e)),
                    "-v",
                    f"{partial}:/deps",
                    "-w",
                    "/deps",
                    "--entrypoint",
                    "sh",
                    settings.verifier_sandbox_node_image,
                    "-c",
                    f'set -e; {command}; echo "{_BUN_READY_MARK} $(bun --version)"',
                ]
                res = await _exec(argv, timeout=SETUP_TIMEOUT, container=container)
            if res.returncode != 0:
                raise SandboxUnavailableError(
                    f"bun sandbox setup failed (exit {res.returncode}): "
                    f"{(res.stderr or res.stdout)[-800:]}"
                )
            mark = re.findall(rf"^{_BUN_READY_MARK} (\S+)\s*$", res.stdout, re.M)
            problems = sandbox_bun.ready_problems(partial, workspaces, mark[-1] if mark else None)
            if problems:
                raise SandboxUnavailableError(
                    "bun sandbox setup is not ready, nothing was published: " + "; ".join(problems)
                )
            try:
                partial.rename(ready)
            except OSError:
                shutil.rmtree(partial, ignore_errors=True)
        except BaseException:
            shutil.rmtree(partial, ignore_errors=True)
            raise
        _mark_used(root, key, workdir, "bun")
    gc_envs_quietly()
    return ready


# ── Cache GC (bun-* and node-* envs) ─────────────────────────
#
# One full dependency tree per lockfile fills the disk. Each published env has
# a sidecar ``<key>.lg-meta.json`` naming the projects that used it; its mtime
# is the last use (touched on every prepare). Per project and toolchain the
# newest ``verifier_sandbox_env_keep`` envs stay; older ones go once unused for
# ``verifier_sandbox_env_gc_grace_hours`` and only while no setup holds their
# lock. The grace period is what protects an env a running check still mounts:
# every check calls prepare first, which marks it used.
_GC_ENV = re.compile(r"^(bun|node)-[0-9a-f]{24}$")
_META_SUFFIX = ".lg-meta.json"


def _project_id(workdir: Path) -> str:
    """Which repository *workdir* belongs to: its git common dir (shared by
    every worktree of one repo), hashed. ``"?"`` when it is not a git checkout."""
    dotgit = workdir / ".git"
    try:
        if dotgit.is_file():
            raw = dotgit.read_text(errors="replace").strip()
            common = raw.removeprefix("gitdir:").strip()
            common = re.sub(r"/worktrees/[^/]+/?$", "", common)
        elif dotgit.is_dir():
            common = str(dotgit.resolve())
        else:
            return "?"
    except OSError:
        return "?"
    return hashlib.sha256(common.encode()).hexdigest()[:12]


def _mark_used(root: Path, key: str, workdir: Path, toolchain: str) -> None:
    """Record that *workdir*'s project used env *key* now (best effort)."""
    import json
    import time

    meta = root / f"{key}{_META_SUFFIX}"
    try:
        data = json.loads(meta.read_text()) if meta.is_file() else {}
    except (OSError, ValueError):
        data = {}
    projects = set(data.get("projects") or []) | {_project_id(workdir)}
    try:
        meta.write_text(json.dumps({"toolchain": toolchain, "projects": sorted(projects)}))
        now = time.time()
        os.utime(meta, (now, now))
    except OSError as exc:
        logger.warning("could not record use of sandbox env %s: %s", key, exc)


def gc_envs(
    root: Path | None = None,
    *,
    keep: int | None = None,
    grace_seconds: float | None = None,
    now: float | None = None,
) -> list[str]:
    """Remove old ``bun-*``/``node-*`` envs; return the names removed.

    Keeps the newest *keep* per (project, toolchain); removes the rest once
    unused for *grace_seconds*, never while their setup lock is held. Also
    removes ``.partial-``/``.gc-`` leftovers older than the grace period. An
    env without a sidecar counts as project ``"?"``, last used at its mtime.
    """
    import json
    import time

    root = root or _cache_root()
    keep = settings.verifier_sandbox_env_keep if keep is None else keep
    if grace_seconds is None:
        grace_seconds = settings.verifier_sandbox_env_gc_grace_hours * 3600
    now = time.time() if now is None else now
    if not root.is_dir():
        return []
    envs: dict[str, tuple[str, float, list[str]]] = {}
    leftovers: list[Path] = []
    for entry in root.iterdir():
        if entry.is_symlink() or not entry.is_dir():
            continue
        if ".partial-" in entry.name or ".gc-" in entry.name:
            if _GC_ENV.match(entry.name.split(".", 1)[0]):
                leftovers.append(entry)
            continue
        m = _GC_ENV.match(entry.name)
        if not m:
            continue
        meta = root / f"{entry.name}{_META_SUFFIX}"
        try:
            projects = list(json.loads(meta.read_text()).get("projects") or ["?"])
            used = meta.stat().st_mtime
        except (OSError, ValueError, AttributeError):
            projects, used = ["?"], entry.stat().st_mtime
        envs[entry.name] = (m.group(1), used, projects)
    kept: set[str] = set()
    groups: dict[tuple[str, str], list[tuple[float, str]]] = {}
    for name, (toolchain, used, projects) in envs.items():
        for project in projects:
            groups.setdefault((str(project), toolchain), []).append((used, name))
    for members in groups.values():
        kept.update(name for _, name in sorted(members, reverse=True)[: max(keep, 0)])
    removed: list[str] = []
    for name, (_, used, _) in sorted(envs.items()):
        lock = _setup_locks.get(name)
        if name in kept or now - used < grace_seconds or (lock is not None and lock.locked()):
            continue
        # Renamed first (atomic): from here no prepare can hand it out, and the
        # bind validator refuses ".gc-" paths.
        doomed = root / f"{name}.gc-{uuid.uuid4().hex[:8]}"
        try:
            (root / name).rename(doomed)
        except OSError:
            continue
        shutil.rmtree(doomed, ignore_errors=True)
        with contextlib.suppress(OSError):
            (root / f"{name}{_META_SUFFIX}").unlink()
        removed.append(name)
    for entry in leftovers:
        lock = _setup_locks.get(entry.name.split(".", 1)[0])
        try:
            old = now - entry.stat().st_mtime >= max(grace_seconds, SETUP_TIMEOUT)
        except OSError:
            continue
        if old and not (lock is not None and lock.locked()):
            shutil.rmtree(entry, ignore_errors=True)
            removed.append(entry.name)
    return removed


def gc_envs_quietly() -> None:
    """:func:`gc_envs`, never raising: GC must not fail the check that triggered it."""
    try:
        removed = gc_envs()
    except Exception as exc:  # noqa: BLE001 -- best effort by design
        logger.warning("sandbox env GC failed: %s", exc)
        return
    if removed:
        logger.info("sandbox env GC removed %s", ", ".join(removed))


async def _jvm_image_id() -> str:
    image = settings.verifier_sandbox_jvm_image
    res = await _exec(["docker", "image", "inspect", "--format", "{{.Id}}", image], timeout=30)
    if res.returncode != 0:
        raise SandboxUnavailableError(
            f"jvm sandbox image {image!r} not available — build it with "
            f"`docker build -t {image} docker/verifier-jvm`"
        )
    return res.stdout.strip()


async def prepare_gradle_env(workdir: Path, setup: str | None = None, *, allow=None) -> Path:
    """Return a host directory holding a Gradle home with the project's
    distribution and dependencies, filling it if needed.

    Two Gradle runs: first our init script resolves every configuration (on
    its own, so nothing else can stop it: Gradle rejects a whole command line
    for one unknown task name); then *setup* — the registry's
    ``sandbox_setup``, by default the unit tests' compile
    (``compileDebugUnitTestKotlin`` for Android, ``testClasses`` otherwise) —
    which fetches what resolving alone does not (aapt2). A failing compile
    does not fail setup — the check reports it — but a wrapper that
    downloaded nothing does.

    Raises:
        SandboxUnavailableError: docker or the image is missing, no Gradle
            wrapper, or the wrapper could not fetch Gradle.
    """
    wrapper = workdir / "gradlew"
    if not wrapper.is_file() or wrapper.is_symlink():
        raise SandboxUnavailableError("jvm toolchain, but the project has no gradlew wrapper")
    _check_manifests(workdir, "jvm", allow, _GRADLE_MANIFESTS)
    image_id = await _jvm_image_id()
    tasks = setup or ("compileDebugUnitTestKotlin" if _is_android(workdir) else "testClasses")
    # The recipe version is in the key: a changed recipe never reuses a home
    # an older one filled (the first one reused an empty, failed setup).
    key = "jvm-" + _env_key(
        workdir, image_id, f"{_GRADLE_SETUP_VERSION}\0{tasks}", _GRADLE_MANIFESTS
    )
    root = _cache_root()
    ready = root / key

    lock = _setup_locks.setdefault(key, asyncio.Lock())
    async with lock:
        if (ready / "wrapper" / "dists").is_dir():
            return ready
        root.mkdir(parents=True, exist_ok=True)
        partial = root / f"{key}.partial-{uuid.uuid4().hex[:8]}"
        partial.mkdir()
        (partial / "lg-resolve.gradle").write_text(_GRADLE_RESOLVE_ALL)
        gradle = f"./gradlew {_GRADLE_FLAGS} {_GRADLE_JVMARGS}"
        script = (
            f"cp -a {WORK}/. /tmp/work/ && cd /tmp/work && rm -f local.properties && chmod +x gradlew && "
            f"{gradle} -I /gradle/lg-resolve.gradle lgResolveAll; "
            f"{gradle} --continue {tasks}; "
            "ls -d /gradle/wrapper/dists/*/*/gradle-* >/dev/null"
        )
        try:
            async with _setup_egress("jvm", allow) as egress:
                container = egress.container
                argv = [
                    "docker",
                    "run",
                    "--rm",
                    "--name",
                    container,
                    *_setup_net_args(egress, "jvm"),
                    *_limits(
                        memory=settings.verifier_sandbox_jvm_memory,
                        cpus=settings.verifier_sandbox_cpus,
                    ),
                    "--tmpfs",
                    "/tmp:rw,exec,size=4g",
                    "-e",
                    "HOME=/tmp",
                    "-e",
                    "GRADLE_USER_HOME=/gradle",
                    "-e",
                    "ANDROID_USER_HOME=/tmp/.android",
                    # The check's -Duser.home plus the proxy: Java ignores *_PROXY.
                    "-e",
                    f"JAVA_TOOL_OPTIONS=-Duser.home=/tmp {_jvm_proxy_options(egress)}",
                    "-v",
                    f"{workdir}:{WORK}:ro",
                    "-v",
                    f"{partial}:/gradle",
                    "--entrypoint",
                    "sh",
                    settings.verifier_sandbox_jvm_image,
                    "-c",
                    script,
                ]
                res = await _exec(argv, timeout=SETUP_TIMEOUT, container=container)
            if res.returncode != 0 or not (partial / "wrapper" / "dists").is_dir():
                raise SandboxUnavailableError(
                    f"jvm sandbox setup failed (exit {res.returncode}): "
                    f"{(res.stderr or res.stdout)[-800:]}"
                )
            try:
                partial.rename(ready)
            except OSError:
                shutil.rmtree(partial, ignore_errors=True)
        except BaseException:
            shutil.rmtree(partial, ignore_errors=True)
            raise
    return ready


def gradle_tasks(command: str | None, default: str = "test") -> list[str]:
    """The Gradle arguments of a registry test command: "./gradlew test" and
    "gradle test" both mean ``["test"]`` (the check runs Gradle itself)."""
    import shlex

    argv = shlex.split(command) if command else []
    if argv and argv[0] in ("./gradlew", "gradlew", "gradle"):
        argv = argv[1:]
    return argv or [default]


# Owner decision D25 (2026-11-25): the old "docker" driver mode is fenced, not
# kept as a rollback. It ran the claude CLI on docker's default bridge (open
# network, the host reachable on its gateway) and skipped validate_spec.
LEGACY_DRIVER_SANDBOX_FENCED = (
    "driver_claude_sandbox=docker is switched off: that mode ran the agent on docker's "
    "open default network and skipped the container policy check. Set "
    "LIFE_GRAPH_DRIVER_CLAUDE_SANDBOX=task (the per-task runtime). To roll back, use the "
    "previous task image tag (docs/OPERATIONS.md, 'Rollback')"
)


def refuse_legacy_driver_sandbox() -> None:
    """Raise :class:`SandboxUnavailableError` when the fenced "docker" mode is set.

    Called before any login is staged or container started, so a stale
    ``.env`` fails the dispatch closed (``sandbox_unavailable``) instead of
    running the agent on an open network. It never falls back to the host.
    """
    if settings.driver_claude_sandbox == "docker":
        raise SandboxUnavailableError(LEGACY_DRIVER_SANDBOX_FENCED)


async def run_driver(*_args: object, **_kwargs: object) -> SandboxResult:
    """Fenced: the old open-network driver container no longer runs.

    It used to start the claude CLI with ``docker run`` on the default
    bridge, outside :func:`validate_spec`. The per-task runtime
    (``services/dev/task_runtime.py``, ``driver_claude_sandbox=task``) is the
    only container path for the driver now. Kept as a stub so any caller
    left behind fails closed with a clear message.

    Raises:
        SandboxUnavailableError: always.
    """
    raise SandboxUnavailableError(LEGACY_DRIVER_SANDBOX_FENCED)


async def stage_credentials(source: Path) -> Path:
    """Copy the CLI's OAuth token into a fresh throwaway directory.

    *source* is the real ``~/.claude/.credentials.json``. The container gets
    only this copy — never a mount of the live ``~/.claude`` — and the
    caller MUST remove the returned directory once the dispatch finishes
    (success or failure): it holds a live, usable credential.

    Raises:
        SandboxUnavailableError: no credentials file to stage — the driver
            would otherwise run unauthenticated, which is not a sandboxing
            concern to swallow silently.
    """
    if not source.is_file():
        raise SandboxUnavailableError(f"no claude CLI credentials at {source}")
    staged = driver_creds_root() / uuid.uuid4().hex
    staged.mkdir(parents=True)
    shutil.copy2(source, staged / ".credentials.json")
    os.chmod(staged / ".credentials.json", 0o600)
    return staged


async def run(
    argv: list[str],
    workdir: Path,
    *,
    venv: Path | None = None,
    node_deps: Path | None = None,
    gradle_home: Path | None = None,
    deps: DepsPlan | None = None,
    timeout: int = 120,
    extra_ro: dict[Path, str] | None = None,
    tmp_size: str | None = None,
    writable: bool = False,
    image: str | None = None,
    memory: str | None = None,
    network: str = "none",
) -> SandboxResult:
    """Run *argv* in the check-phase sandbox with *workdir* mounted at ``/work``.

    *network* is ``none`` for every check that runs code. The one exception is
    the quality image's osv-scanner (services/dev/quality/runner.py), which
    reads copies of the lockfiles (never the worktree) and asks osv.dev and
    deps.dev about their packages: ``bridge`` there.

    *image* replaces the image the dependency arguments chose (the UI check
    runs the Bun/Node layout in ``verifier_sandbox_ui_image``, which carries
    the same Bun and Node plus a browser); *memory* replaces the memory limit.
    Every other restriction (no network, read-only root, no capabilities)
    stays.

    *writable* mounts the worktree read-write, for a fix written back by a
    trusted tool from the image (mechanical_autofix's ruff); everything else
    about the container (no network, read-only root, no capabilities) stays.

    *extra_ro* mounts more host directories read-only (host path -> container
    path), e.g. the generated mutants of the mutation check; *tmp_size* raises
    the /tmp tmpfs for a check that copies the project there.

    Arguments that are paths must be relative to *workdir* (or under ``/work``):
    host paths do not exist inside the container. With *node_deps* (from
    :func:`prepare_node_env`) the Node image runs instead, with those
    dependencies at /node_modules and their binaries on PATH. With
    *gradle_home* (from :func:`prepare_gradle_env`) the JVM image runs and
    *argv* is Gradle's arguments (e.g. ``["test"]``): Gradle runs offline from
    the cached distribution, reading dependencies read-only. With *deps* (a
    :class:`~sandbox_deps.DepsPlan` from :func:`sandbox_deps.deps_mounts`,
    the Bun toolchain) the Node image runs *in place* on the read-only
    worktree, each planned ``node_modules`` mounted read-only at its path
    under ``/work`` (the plan pre-created those mountpoints) and the plan's
    PATH entries and env applied.

    Raises:
        SandboxUnavailableError: the container could not run or timed out.
    """
    path = "/usr/local/bin:/usr/bin:/bin"
    image_override, memory_override = image, memory
    image = settings.verifier_sandbox_image
    mounts = ["-v", f"{workdir}:{WORK}" + ("" if writable else ":ro")]
    if venv is not None:
        mounts += ["-v", f"{venv}:{VENV}:ro"]
        path = f"{VENV}/bin:{path}"
    for host, inside in (extra_ro or {}).items():
        mounts += ["-v", f"{host}:{inside}:ro"]
    entry, args = argv[0], argv[1:]
    tmp_size = tmp_size or "512m"
    if node_deps is not None:
        mounts += ["-v", f"{node_deps / 'node_modules'}:{NODE_DEPS}:ro"]
        path = f"{NODE_DEPS}/.bin:{path}"
        image = settings.verifier_sandbox_node_image
        # Node tooling writes next to the project: vitest's results cache and
        # Vite's cache under ./node_modules, jest's cache, Next's .next. The
        # worktree mount stays read-only, so the check runs in a throwaway
        # copy under /tmp instead. Resolution still walks up to /node_modules.
        entry, args, tmp_size = (
            "sh",
            ["-c", 'cp -a /work/. /tmp/work/ && cd /tmp/work && exec "$@"', "sh", *argv],
            "2g",
        )
    env: list[str] = []
    if deps is not None:
        # Parents before children: docker mounts in argv order.
        for m in sorted(deps.mounts, key=lambda m: (m.target.count("/"), m.target)):
            if not m.target.startswith(f"{WORK}/") or ".." in m.target.split("/"):
                raise SandboxUnavailableError(f"deps mount target {m.target!r} is not under /work")
            mounts += ["-v", f"{m.source}:{m.target}:ro"]
        path = ":".join([*deps.path_prepend, path])
        image = settings.verifier_sandbox_node_image
        tmp_size = "1g"
        for k, val in sorted(deps.env.items()):
            env += ["-e", f"{k}={val}"]
    memory = settings.verifier_sandbox_memory
    if gradle_home is not None:
        mounts += ["-v", f"{gradle_home}:{GRADLE_RO}:ro"]
        image = settings.verifier_sandbox_jvm_image
        memory = settings.verifier_sandbox_jvm_memory
        # A writable Gradle home of its own; dependencies come read-only from
        # the setup's cache, so a test run cannot poison it for the next one.
        env = [
            "-e",
            "GRADLE_USER_HOME=/tmp/gradle",
            "-e",
            f"GRADLE_RO_DEP_CACHE={GRADLE_RO}/caches",
            *_JVM_HOME_ENV,
        ]
        entry, args, tmp_size = (
            "sh",
            [
                "-c",
                "cp -a /work/. /tmp/work/ && cd /tmp/work && rm -f local.properties && "
                f'exec {_GRADLE_BIN} --offline {_GRADLE_FLAGS} {_GRADLE_JVMARGS} "$@"',
                "sh",
                *argv,
            ],
            "3g",
        )
    image = image_override or image
    memory = memory_override or memory
    container = f"lg-verify-{uuid.uuid4().hex[:12]}"
    docker_argv = [
        "docker",
        "run",
        "--rm",
        "--name",
        container,
        "--network",
        network if network in ("none", "bridge") else "none",
        "--read-only",
        "--tmpfs",
        f"/tmp:rw,exec,size={tmp_size}",
        *_limits(memory=memory, cpus=settings.verifier_sandbox_cpus),
        *sandbox_budget.xdist_env(sandbox_budget.container_cpus()),
        "-e",
        "HOME=/tmp",
        *env,
        "-e",
        f"PATH={path}",
        "-e",
        f"PYTHONPATH={WORK}:{WORK}/src",
        "-e",
        "PYTHONDONTWRITEBYTECODE=1",
        *mounts,
        "-w",
        WORK,
        "--entrypoint",
        entry,
        image,
        *args,
    ]
    res = await _exec(docker_argv, timeout=timeout, container=container)
    # 125: docker itself failed (bad flag, daemon down); 126/127: entrypoint
    # missing. None of these say anything about the agent's code.
    if res.returncode in (125, 126, 127) and not res.stdout:
        raise SandboxUnavailableError(f"sandbox could not start: {res.stderr.strip()[-400:]}")
    return res


# ── Errand sandbox chassis ───────────────────────────────────
# Everything below is about containers that run *errands* (a browser session,
# a scratch shell), not verifier checks. It is deliberately pure Python: a
# spec is built and validated without docker being installed, so the policy
# is testable and is checked before anything is started.

SANDBOX_COMPOSE_FILE = "compose.sandbox.yaml"

# ── The four networks, which are the security boundary ──
# Three internal bridges with no gateway and one bridge with a route out, and
# which container sits on which is what contains an errand:
#
#   app ──(control)──> browser ──(egress bridge)──> egress ──(outbound)──> web
#                      workspace ──(its own bridge, reaching nothing)
#
# The application drives the browser over the control bridge; the browser's
# requests reach the proxy over the egress bridge; the proxy is the only
# member of the only network with a gateway. The workspace — which is where
# untrusted errand work runs — is alone on a bridge of its own, so it can
# reach neither the browser's control endpoint nor the way out.
SANDBOX_CONTROL_NETWORK = "life_graph_sandbox_control"
SANDBOX_EGRESS_NETWORK = "life_graph_sandbox_egress"
SANDBOX_WORKSPACE_NETWORK = "life_graph_sandbox_workspace"
SANDBOX_OUTBOUND_NETWORK = "life_graph_sandbox_outbound"

# Every network an errand container may be attached to. The outbound one is
# deliberately absent: a SandboxSpec is an errand container, and no errand
# container gets a route to the internet. The proxy is not built from a spec
# (it is a compose service, checked by compose_violations below) precisely so
# that this list does not need an exception in it.
INTERNAL_SANDBOX_NETWORKS = (
    SANDBOX_CONTROL_NETWORK,
    SANDBOX_EGRESS_NETWORK,
    SANDBOX_WORKSPACE_NETWORK,
)

# The default for a bare spec. A bare spec is a workspace, and a workspace's
# bridge is the one that reaches nothing.
SANDBOX_NETWORK = SANDBOX_WORKSPACE_NETWORK

# Which networks each service of compose.sandbox.yaml may be on — exactly,
# not at least. An extra attachment is a route that was not reviewed.
EGRESS_SERVICE = "egress"
SANDBOX_SERVICE_NETWORKS: dict[str, tuple[str, ...]] = {
    "browser": (SANDBOX_CONTROL_NETWORK, SANDBOX_EGRESS_NETWORK),
    EGRESS_SERVICE: (SANDBOX_EGRESS_NETWORK, SANDBOX_OUTBOUND_NETWORK),
    "workspace": (SANDBOX_WORKSPACE_NETWORK,),
}

BROWSER_IMAGE = "life-graph-sandbox-browser:dev"
WORKSPACE_IMAGE = "life-graph-sandbox-workspace:dev"
EGRESS_IMAGE = "life-graph-sandbox-egress:dev"
BROWSER_WS_PORT = 9222
# Where the egress proxy listens (Dockerfile.egress, SANDBOX_EGRESS_PORT).
# The application points LIFE_GRAPH_BROWSER_SANDBOX_EGRESS_PROXY_URL at
# http://egress:8080, which is a name only resolvable on the egress bridge.
EGRESS_PROXY_PORT = 8080
WORKSPACE_DIR = "/work"
SANDBOX_LABEL = "life-graph.sandbox"

# Variables prefixed this way are the application's own configuration. None
# of it belongs in a sandbox, secret or not: a sandbox that knows the
# database URL is a sandbox that can be asked to reach it.
APP_ENV_PREFIX = "LIFE_GRAPH_"

# Names that are credential-shaped. Matched as substrings, case-insensitively,
# so KEY/MY_KEY/api_key_2 all land. False positives (a legitimate variable
# with "key" in the name) are the intended bias: the fix is to rename it or
# not to pass it.
_SECRET_NAME = re.compile(
    r"key|secret|token|password|passwd|credential|cookie|private|auth|session",
    re.I,
)

# Values that look like a provider key even if the variable is named
# innocently. Prefix-anchored to the issuing provider's own format.
_KEY_SHAPED = re.compile(
    r"^(sk-|sk_live_|sk_test_|xox[bpas]-|ghp_|gho_|github_pat_|hf_|AIza|AKIA|glpat-|"
    r"nvapi-|gsk_|tvly-|or-v1-|Bearer\s)",
)

# A container runtime socket under any of its usual names. Handing this in is
# equivalent to handing over root on the host.
_RUNTIME_SOCKET = re.compile(
    r"(docker|podman|containerd|crio)[^\s:]*\.sock|/run/(docker|podman)", re.I
)

# Anything a container runtime would read as a path on the host, rather than
# as the name of a managed volume.
_HOST_PATH = re.compile(r"^\s*(/|~|\.{1,2}/|\$|[A-Za-z]:[\\/]|\\\\)")

_DOCKER_NAME = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,62}$")

# network_mode values that defeat the point: the host's own stack, or the
# default bridge, which has a route off the machine.
_HOST_NETWORK_MODES = ("host", "bridge", "default")

_MEMORY_LIMIT = re.compile(r"^\d+(\.\d+)?[bkmgKMG]?$")

# security_opt values that switch a protection off rather than on.
_UNCONFINED = re.compile(r"unconfined|:unconfined|=unconfined", re.I)

# A configured value shorter than this is ignored when matching the
# environment against settings: an empty or placeholder setting would
# otherwise make every spec invalid.
_MIN_SECRET_LEN = 8


class SandboxPolicyError(ValueError):
    """A sandbox spec (or ``compose.sandbox.yaml``) breaks an isolation rule.

    Carries every violation found, not just the first: a half-fixed spec that
    passes on the second attempt is worse than a spec that reports all of it
    at once.
    """

    def __init__(self, target: str, violations: list[str]) -> None:
        self.target = target
        self.violations = list(violations)
        super().__init__(f"{target}: " + "; ".join(self.violations))


# ── Per-task runtime additions (task_runtime.py) ──
# A task runtime makes its own internal network per task (``docker network
# create --internal``: no gateway) and checks that it IS internal before
# anything joins it. The name pattern is what lets a spec name it; being
# internal is verified at runtime, not assumed from the name.
RUNTIME_NETWORK_PREFIX = "lg-rt-net-"
_RUNTIME_NETWORK = re.compile(r"^lg-rt-net-[0-9a-f]{8,32}$")
RUNTIME_LABEL = "life-graph.runtime"
_LABEL_KEY = re.compile(r"^[a-z0-9][a-z0-9._-]{0,127}$")
# Variable names a spec may pass through *by name* (``-e NAME``: the value
# comes from the docker client's own environment and never appears in the
# argv). Only the driver's own login -- the commercial-terms API key or the
# long-lived `claude setup-token` token -- and only for a driver container.
# CODEX_API_KEY: a codex api_key agent account's key (drivers/codex.py, task mode).
PASSTHROUGH_ENV_ALLOWED = frozenset(
    {"ANTHROPIC_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN", "CODEX_API_KEY"}
)
# Characters that would change what ``--mount`` means.
_BIND_UNSAFE = re.compile(r"[,=\n\r\x00\"']")


@dataclass(frozen=True)
class Bind:
    """One host directory a task runtime mounts, as a typed exception.

    ``SandboxSpec.mounts`` still refuses every host path. A bind is allowed
    only for a directory inside one of :func:`allowed_bind_roots` (the
    dispatch scratch root, where worktrees are made, and the throwaway
    credentials root) — never the live checkout, ``$HOME``, or ``/``.
    """

    source: str
    target: str
    read_only: bool = False
    # Git metadata of the workspace's linked worktree (sandbox_git): checked by
    # _git_bind_violations against the layout derived from the workspace bind
    # itself, never by the root rules below. Always read-only.
    git: bool = False
    # A codex agent account's own CODEX_HOME (drivers/codex.py, task mode):
    # checked by _account_home_violations -- a private directory exactly at
    # <driver_accounts_home_root>/<tenant>/codex/<account>, mounted read-write
    # at CODEX_HOME_TARGET only, never by the root rules below.
    account_home: bool = False


def allowed_bind_roots() -> tuple[Path, ...]:
    """Host directories a :class:`Bind` may come from (resolved)."""
    import tempfile

    return (
        (Path(tempfile.gettempdir()) / "lg-tenants").resolve(),
        driver_creds_root().resolve(),
    )


def readonly_bind_roots() -> tuple[Path, ...]:
    """Host directories a :class:`Bind` may come from ONLY when read-only.

    The verifier's cached project environments (:func:`prepare_env`): the
    driver gets its project's one, read-only, so it can run the tests it
    writes without network. Read-only matters twice over: the agent cannot
    change the environment the verifiers later trust, and it cannot reach
    any other project's (only the one directory is mounted).
    """
    return (_cache_root().resolve(),)


def _finished_env_path(resolved: Path, ro_roots: tuple[Path, ...]) -> bool:
    """*resolved* is a finished env (a direct child of a cache root), or a
    ``node_modules`` directory inside a finished ``bun-``/``node-`` env."""
    for root in ro_roots:
        if root not in resolved.parents:
            continue
        parts = resolved.relative_to(root).parts
        if any(".partial-" in p or ".gc-" in p for p in parts):
            return False
        if len(parts) == 1:
            return True
        return bool(_GC_ENV.match(parts[0])) and parts[-1] == "node_modules"
    return False


def _bind_violations(bind: Bind) -> list[str]:
    bad: list[str] = []
    src, dst = str(bind.source), str(bind.target)
    if _BIND_UNSAFE.search(src) or _BIND_UNSAFE.search(dst):
        bad.append(f"bind {src!r} -> {dst!r} holds a character that changes --mount's meaning")
        return bad
    if _RUNTIME_SOCKET.search(src) or _RUNTIME_SOCKET.search(dst):
        bad.append(f"bind {src!r} exposes a container runtime socket")
    if not dst.startswith("/") or dst == "/" or ".." in dst.split("/"):
        bad.append(f"bind target {dst!r} must be an absolute path below /")
    path = Path(src)
    if not path.is_absolute():
        bad.append(f"bind source {src!r} is not absolute")
        return bad
    if path.is_symlink():
        bad.append(f"bind source {src!r} is a symlink")
    resolved = path.resolve()
    # What is validated must be exactly what docker mounts: a source with a
    # symlinked middle component, or "..", resolves somewhere else.
    if str(resolved) != src:
        bad.append(f"bind source {src!r} is not a canonical path (resolves to {resolved})")
    if not resolved.is_dir():
        bad.append(f"bind source {src!r} is not an existing directory")

    def under(roots: tuple[Path, ...]) -> bool:
        return any(resolved != root and root in resolved.parents for root in roots)

    roots = allowed_bind_roots()
    ro_roots = readonly_bind_roots()
    if under(ro_roots):
        # Checked first, so a cache configured inside a writable root is
        # still read-only. Only one finished env: a direct child of the
        # cache root, never a half-built ".partial-" directory (nor one GC is
        # removing, ".gc-") -- or, for a Bun/Node env, one of its
        # node_modules directories (sandbox_deps.DepsMount): a descendant of
        # a finished env, reached through no symlink (the canonical-path
        # check above) and named node_modules.
        if not bind.read_only:
            bad.append(f"bind source {src!r} may only be mounted read-only")
        if not _finished_env_path(resolved, ro_roots):
            bad.append(f"bind source {src!r} is not a finished cached environment")
    elif not under(roots):
        bad.append(
            f"bind source {src!r} is outside the runtime's bind roots"
            f" ({', '.join(str(r) for r in roots + ro_roots)})"
        )
    return bad


def _account_home_violations(bind: Bind) -> list[str]:
    """An ``account_home`` bind must be one codex account's private home.

    Source: a canonical, non-symlink directory exactly three levels below
    ``driver_accounts_home_root`` (``<tenant>/codex/<account id>``), mode
    0700-or-stricter. Target: :data:`CODEX_HOME_TARGET`. Never the owner's
    ``~/.codex`` or any other directory: a path that only looks right (a
    symlink, ``..``, another driver's home) is refused here, whatever the
    driver passed.
    """
    src, dst = str(bind.source), str(bind.target)
    if _BIND_UNSAFE.search(src) or _BIND_UNSAFE.search(dst):
        return [f"account home {src!r} -> {dst!r} holds a character that changes --mount's meaning"]
    bad: list[str] = []
    if dst != CODEX_HOME_TARGET:
        bad.append(f"account home target {dst!r} is not {CODEX_HOME_TARGET}")
    if bind.git:
        bad.append("an account home is not git metadata")
    path = Path(src)
    if not path.is_absolute() or path.is_symlink():
        return [*bad, f"account home {src!r} is not an absolute, non-symlink path"]
    resolved = path.resolve()
    if str(resolved) != src:
        bad.append(f"account home {src!r} is not a canonical path (resolves to {resolved})")
    root = homes.root()
    if root not in resolved.parents:
        return [*bad, f"account home {src!r} is outside driver_accounts_home_root"]
    parts = resolved.relative_to(root).parts
    if len(parts) != 3 or parts[1] != "codex":
        bad.append(f"account home {src!r} is not <tenant>/codex/<account> under the root")
    if not resolved.is_dir():
        bad.append(f"account home {src!r} is not an existing directory")
    elif resolved.stat().st_mode & 0o077:
        bad.append(f"account home {src!r} is readable by group or others")
    return bad


def _git_bind_violations(binds: tuple[Bind, ...]) -> list[str]:
    """The ``git=True`` binds must be exactly the workspace's git metadata, read-only.

    The layout is derived again here from the workspace bind's (target
    ``/work``) own ``.git`` file (:func:`sandbox_git.worktree_layout`), never
    taken from the binds themselves. Allowed, each read-only:

    - a path of that layout (``objects``, ``refs``, ``packed-refs``, ``HEAD``,
      ``info``/``reftable`` when present, ``worktrees/<name>``), mounted at
      its own canonical host path, no symlink;
    - one synthesized config at ``<common>/config`` whose source is a regular
      file under :func:`allowed_bind_roots` and whose content passes
      :func:`sandbox_git.config_violations` (no remotes, helpers, includes).
    """
    git_binds = [b for b in binds if b.git]
    if not git_binds:
        return []
    work = [b for b in binds if not b.git and str(b.target) == WORK]
    if len(work) != 1:
        return ["git metadata binds need exactly one workspace bind at /work"]
    try:
        layout = sandbox_git.worktree_layout(Path(work[0].source))
    except sandbox_git.GitLayoutError as exc:
        return [f"git metadata binds refused: {exc}"]
    allowed = {str(p) for p in layout.paths}
    bad: list[str] = []
    configs = 0
    for bind in git_binds:
        src, dst = str(bind.source), str(bind.target)
        if _BIND_UNSAFE.search(src) or _BIND_UNSAFE.search(dst):
            bad.append(
                f"git bind {src!r} -> {dst!r} holds a character that changes --mount's meaning"
            )
            continue
        if not bind.read_only:
            bad.append(f"git bind {dst!r} must be read-only")
        path = Path(src)
        if not path.is_absolute() or path.is_symlink() or str(path.resolve()) != src:
            bad.append(f"git bind source {src!r} is not a canonical, non-symlink path")
            continue
        if dst == layout.config_target:
            configs += 1
            roots = allowed_bind_roots()
            if not path.is_file() or not any(root in path.parents for root in roots):
                bad.append(f"git config bind source {src!r} is not a staged file in the bind roots")
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as exc:
                bad.append(f"git config bind source {src!r} is unreadable: {exc}")
                continue
            bad.extend(sandbox_git.config_violations(text))
        elif dst != src or src not in allowed:
            bad.append(f"git bind {src!r} -> {dst!r} is not part of the worktree's git metadata")
    if configs != 1:
        bad.append("git metadata binds need exactly one synthesized config")
    return bad


@dataclass(frozen=True)
class SandboxSpec:
    """A container an errand may run in, plus every restriction it runs under.

    The defaults are the safe ones — a bare ``SandboxSpec(name=..., image=...)``
    already passes :func:`validate_spec`. Loosening a field is what takes a
    deliberate argument, which is the direction the asymmetry should run.

    ``mounts`` takes docker ``-v`` arguments for *named volumes only*
    (``cache:/cache:ro``); anything that reads as a host path is rejected.
    Writable space normally comes from ``tmpfs`` instead, so the sandbox
    leaves nothing behind.
    """

    name: str
    image: str
    role: str = "workspace"
    command: tuple[str, ...] = ()
    entrypoint: str | None = None
    # nobody:nogroup. Never 0; validated below.
    user: str = "65534:65534"
    network: str = SANDBOX_NETWORK
    network_mode: str | None = None
    privileged: bool = False
    read_only_root: bool = True
    cap_drop: tuple[str, ...] = ("ALL",)
    cap_add: tuple[str, ...] = ()
    security_opt: tuple[str, ...] = ("no-new-privileges:true",)
    pids_limit: int = 128
    memory: str = "512m"
    cpus: str = "0.5"
    tmpfs: tuple[str, ...] = ("/tmp:rw,nosuid,nodev,size=256m,mode=1777",)
    mounts: tuple[str, ...] = ()
    env: dict[str, str] = field(default_factory=dict)
    working_dir: str = WORKSPACE_DIR
    # Wall-clock ceiling for the docker CLI calls this spec produces.
    timeout: int = 120
    # Task-runtime only (see Bind / PASSTHROUGH_ENV_ALLOWED above). Errand
    # builders never set these, so errands keep "no host path at all".
    binds: tuple[Bind, ...] = ()
    passthrough_env: tuple[str, ...] = ()
    labels: dict[str, str] = field(default_factory=dict)


def _settings_secret_values() -> set[str]:
    """Every credential-shaped value currently configured on the app.

    Read straight off :class:`~life_graph.config.Settings` by field name
    rather than from a hand-kept list, so a provider added to ``life_graph/config/``
    tomorrow is covered without anyone remembering to update this module.
    """
    found: set[str] = set()
    for name in type(settings).model_fields:
        if not _SECRET_NAME.search(name):
            continue
        value = getattr(settings, name, None)
        if not isinstance(value, str):
            continue
        # service_api_keys is a comma-separated list; each element counts.
        for part in value.split(","):
            part = part.strip()
            if len(part) >= _MIN_SECRET_LEN:
                found.add(part)
    return found


def _env_violations(env: dict[str, str]) -> list[str]:
    bad: list[str] = []
    secrets = _settings_secret_values()
    for raw_name, raw_value in env.items():
        name = str(raw_name)
        value = "" if raw_value is None else str(raw_value)
        if not name or "=" in name or name != name.strip():
            bad.append(f"env {name!r} is not a usable variable name")
        if name.upper().startswith(APP_ENV_PREFIX):
            bad.append(f"env {name} passes app configuration into the sandbox")
        if _SECRET_NAME.search(name):
            bad.append(f"env {name} is credential-shaped")
        if _KEY_SHAPED.search(value):
            bad.append(f"env {name} holds a value shaped like a provider key")
        if value.strip() and value.strip() in secrets:
            bad.append(f"env {name} holds a configured credential from settings")
        if _RUNTIME_SOCKET.search(value):
            bad.append(f"env {name} points at a container runtime socket")
        if "\n" in value or "\x00" in value:
            bad.append(f"env {name} holds a newline or NUL")
    return bad


def spec_violations(spec: SandboxSpec) -> list[str]:
    """Every isolation rule *spec* breaks, as readable sentences. Empty = clean."""
    bad: list[str] = []

    if not _DOCKER_NAME.match(spec.name or ""):
        bad.append(f"name {spec.name!r} is not a safe container name")
    if not spec.image or spec.image.startswith("-"):
        bad.append(f"image {spec.image!r} is empty or reads as a CLI flag")
    if _RUNTIME_SOCKET.search(spec.image):
        bad.append("image name mentions a container runtime socket")

    # ── The ways out ──
    if spec.privileged:
        bad.append("privileged mode is never allowed")
    # "none" is stricter than ours (no network at all) and allowed; every
    # other network_mode borrows a stack that is not the internal bridge.
    mode = (spec.network_mode or "").strip().lower()
    if mode in _HOST_NETWORK_MODES or mode.startswith(("container:", "service:")):
        bad.append(f"network_mode {spec.network_mode!r} leaves the internal sandbox network")
    elif mode and mode != "none":
        bad.append(f"network_mode {spec.network_mode!r} is not the internal sandbox network")
    if (
        mode != "none"
        and spec.network not in INTERNAL_SANDBOX_NETWORKS
        and not _RUNTIME_NETWORK.match(spec.network or "")
    ):
        # Not a list of equally good options: each of these bridges has no
        # gateway, so joining any of them is "no route out". The outbound
        # network is not here and must never be, which is what keeps an
        # errand container from having a way out that is not the proxy.
        bad.append(
            f"network {spec.network!r} is not one of the internal sandbox networks"
            f" ({', '.join(INTERNAL_SANDBOX_NETWORKS)}), of which {SANDBOX_NETWORK}"
            " is the default"
        )

    for mount in spec.mounts:
        text = str(mount)
        if _RUNTIME_SOCKET.search(text):
            bad.append(f"mount {text!r} exposes a container runtime socket")
        elif _HOST_PATH.match(text):
            bad.append(f"mount {text!r} binds a host path into the sandbox")
        elif ":" not in text:
            bad.append(f"mount {text!r} is an anonymous volume, not a named one")

    for entry in spec.tmpfs:
        target = str(entry).split(":", 1)[0]
        if not target.startswith("/") or target == "/":
            bad.append(f"tmpfs {entry!r} must target an absolute path below /")
        if "suid" in str(entry) and "nosuid" not in str(entry):
            bad.append(f"tmpfs {entry!r} allows setuid binaries")

    # ── The restrictions that must stay on ──
    if not spec.read_only_root:
        bad.append("root filesystem must be read-only")
    if "ALL" not in {c.upper() for c in spec.cap_drop}:
        bad.append("capabilities must be dropped with cap_drop ALL")
    if spec.cap_add:
        bad.append(f"capabilities added back: {', '.join(spec.cap_add)}")
    if "no-new-privileges:true" not in {str(o).lower() for o in spec.security_opt}:
        bad.append("security_opt must include no-new-privileges:true")
    for opt in spec.security_opt:
        if _UNCONFINED.search(str(opt)):
            bad.append(f"security_opt {opt!r} switches a protection off")
    if spec.user.split(":")[0] in ("", "0", "root"):
        bad.append(f"user {spec.user!r} would run as root")

    # ── The ceilings ──
    if not isinstance(spec.pids_limit, int) or not 0 < spec.pids_limit <= 4096:
        bad.append(f"pids_limit {spec.pids_limit!r} must be between 1 and 4096")
    if not _MEMORY_LIMIT.match(str(spec.memory or "")):
        bad.append(f"memory {spec.memory!r} is not a docker memory limit")
    try:
        if not 0 < float(spec.cpus) <= 8:
            raise ValueError
    except (TypeError, ValueError):
        bad.append(f"cpus {spec.cpus!r} must be a share between 0 and 8")

    bad.extend(_env_violations(spec.env))

    # ── Task-runtime extras ──
    for bind in spec.binds:
        if bind.account_home:
            bad.extend(_account_home_violations(bind))
        elif not bind.git:
            bad.extend(_bind_violations(bind))
    if sum(1 for b in spec.binds if b.account_home) > 1:
        bad.append("more than one agent-account home is mounted")
    bad.extend(_git_bind_violations(spec.binds))
    targets = [str(b.target) for b in spec.binds]
    if len(set(targets)) != len(targets):
        bad.append("two binds share a target")
    for name in spec.passthrough_env:
        if name not in PASSTHROUGH_ENV_ALLOWED:
            bad.append(f"env {name} may not be passed through by name")
        if name in spec.env:
            bad.append(f"env {name} is both set and passed through")
    for key, value in spec.labels.items():
        if not _LABEL_KEY.match(str(key)):
            bad.append(f"label {key!r} is not a safe label key")
        if "\n" in str(value) or "\x00" in str(value) or len(str(value)) > 256:
            bad.append(f"label {key!r} has an unsafe value")
    return bad


def validate_spec(spec: SandboxSpec) -> SandboxSpec:
    """Return *spec* unchanged, or raise :class:`SandboxPolicyError`.

    Called by every builder below and again by :meth:`SandboxManager.start`,
    because a spec can be edited after it was built.
    """
    violations = spec_violations(spec)
    if violations:
        raise SandboxPolicyError(f"sandbox spec {spec.name!r}", violations)
    return spec


def browser_spec(
    name: str | None = None,
    *,
    port: int = BROWSER_WS_PORT,
    memory: str = "1g",
    cpus: str = "1.0",
    image: str = BROWSER_IMAGE,
) -> SandboxSpec:
    """A headless-Chromium sandbox, driven from outside over Playwright's
    browser-server protocol (``chromium.connect("ws://<name>:9222/")``).

    The port is only reachable on the internal network — nothing is published
    to the host, because a browser control endpoint is remote code execution
    on the browser.
    """
    return validate_spec(
        SandboxSpec(
            name=name or f"lg-sbx-browser-{uuid.uuid4().hex[:8]}",
            image=image,
            role="browser",
            # The control bridge: the application reaches the browser here and
            # nothing else on this stack is attached to it. A browser on the
            # workspace bridge would be a browser untrusted errand code could
            # drive.
            network=SANDBOX_CONTROL_NETWORK,
            user="1000:1000",  # pwuser, from the Playwright base image
            memory=memory,
            cpus=cpus,
            pids_limit=512,
            tmpfs=(
                "/tmp:rw,nosuid,nodev,size=512m,mode=1777",
                "/dev/shm:rw,nosuid,nodev,size=256m,mode=1777",
            ),
            env={
                "HOME": "/tmp",
                "PLAYWRIGHT_BROWSERS_PATH": "/ms-playwright",
                "SANDBOX_BROWSER_PORT": str(port),
                "SANDBOX_ROLE": "browser",
                "TZ": "UTC",
            },
            working_dir="/tmp",
        )
    )


def workspace_spec(
    name: str | None = None,
    *,
    command: tuple[str, ...] = ("sleep", "infinity"),
    memory: str = "512m",
    cpus: str = "0.5",
    image: str = WORKSPACE_IMAGE,
    browser: str | None = None,
) -> SandboxSpec:
    """A minimal scratch box. With *browser* (a container name), it is told
    where that browser's endpoint answers — a location, not a credential."""
    uid = 65534  # nobody; owns nothing in the image and nothing on the host
    env = {
        "HOME": "/tmp",
        "LANG": "C.UTF-8",
        "SANDBOX_ROLE": "workspace",
        "TZ": "UTC",
    }
    if browser:
        # Deliberately without the control channel's path token: the browser
        # server answers 404 on every path but its own, so what a caller that
        # opts in hands over is the address of a locked door and not a key.
        # Handing untrusted errand work the token would make the browser
        # container's isolation decoration.
        env["SANDBOX_BROWSER_WS_URL"] = f"ws://{browser}:{BROWSER_WS_PORT}/"
    return validate_spec(
        SandboxSpec(
            name=name or f"lg-sbx-workspace-{uuid.uuid4().hex[:8]}",
            image=image,
            role="workspace",
            command=command,
            user=f"{uid}:{uid}",
            memory=memory,
            cpus=cpus,
            tmpfs=(
                # A tmpfs is root-owned 0755 unless told otherwise, which
                # would leave the non-root user unable to write to its own
                # work directory.
                f"/work:rw,nosuid,nodev,noexec,size=256m,uid={uid},gid={uid},mode=0700",
                "/tmp:rw,nosuid,nodev,size=256m,mode=1777",
            ),
            env=env,
        )
    )


def docker_run_argv(spec: SandboxSpec, *, detach: bool = True) -> list[str]:
    """The ``docker run`` argv for *spec*, validated first.

    With *detach* the container outlives the call and the manager removes it;
    otherwise ``--rm`` cleans up when the command exits. Detached containers
    are not auto-removed so that a crashed errand can still be inspected.
    """
    validate_spec(spec)
    argv = [
        "docker",
        "run",
        "--name",
        spec.name,
        "--init",
        "--label",
        f"{SANDBOX_LABEL}=1",
        "--label",
        f"{SANDBOX_LABEL}.role={spec.role}",
    ]
    argv.append("--detach" if detach else "--rm")
    argv += ["--network", "none" if spec.network_mode == "none" else spec.network]
    if spec.read_only_root:
        argv.append("--read-only")
    for cap in spec.cap_drop:
        argv += ["--cap-drop", cap]
    for opt in spec.security_opt:
        argv += ["--security-opt", opt]
    argv += [
        "--pids-limit",
        str(spec.pids_limit),
        "--memory",
        spec.memory,
        # Equal to --memory: no swap, so the ceiling is a real ceiling.
        "--memory-swap",
        spec.memory,
        "--cpus",
        sandbox_budget.container_cpus(spec.cpus),
        *sandbox_budget.cpu_share_args(),
        "--user",
        spec.user,
    ]
    for entry in spec.tmpfs:
        argv += ["--tmpfs", entry]
    for mount in spec.mounts:
        argv += ["-v", mount]
    for bind in spec.binds:
        opt = f"type=bind,source={bind.source},target={bind.target}"
        argv += ["--mount", opt + (",readonly" if bind.read_only else "")]
    for key in sorted(spec.labels):
        argv += ["--label", f"{key}={spec.labels[key]}"]
    for key in sorted(spec.env):
        argv += ["-e", f"{key}={spec.env[key]}"]
    if "PYTEST_XDIST_AUTO_NUM_WORKERS" not in spec.env:
        # An agent's own `pytest -n auto` in its container: its CPUs, not the host's.
        argv += sandbox_budget.xdist_env(sandbox_budget.container_cpus(spec.cpus))
    for name in spec.passthrough_env:
        argv += ["-e", name]
    argv += ["-w", spec.working_dir]
    if spec.entrypoint:
        argv += ["--entrypoint", spec.entrypoint]
    argv.append(spec.image)
    argv += list(spec.command)
    return argv


class SandboxRunner(Protocol):
    """How :class:`SandboxManager` reaches a container runtime.

    One async call, so a test injects a plain function and the suite never
    needs docker installed.
    """

    async def __call__(self, argv: list[str], *, timeout: int) -> SandboxResult: ...


async def docker_cli_runner(argv: list[str], *, timeout: int) -> SandboxResult:
    """The default runner: shells out to the docker CLI."""
    return await _exec(argv, timeout=timeout)


class SandboxManager:
    """Start, stop and inspect errand sandboxes.

    Every container it starts is validated first, so a caller cannot reach a
    running container through an unsafe spec even by building one by hand.
    """

    def __init__(self, runner: SandboxRunner | None = None) -> None:
        self._run: SandboxRunner = runner or docker_cli_runner

    async def start(self, spec: SandboxSpec) -> str:
        """Run *spec* detached and return the container id.

        Raises:
            SandboxPolicyError: the spec breaks an isolation rule.
            SandboxUnavailableError: the runtime refused or could not start it.
        """
        argv = docker_run_argv(spec, detach=True)
        res = await self._run(argv, timeout=spec.timeout)
        if res.returncode != 0:
            raise SandboxUnavailableError(
                f"sandbox {spec.name} did not start: {res.stderr.strip()[-400:]}"
            )
        container = res.stdout.strip().splitlines()[-1] if res.stdout.strip() else spec.name
        logger.info("sandbox started role=%s name=%s id=%s", spec.role, spec.name, container[:12])
        return container

    async def stop(self, name: str, *, timeout: int = 10) -> bool:
        """Stop and remove the sandbox *name*. True if it is gone afterwards.

        Removal is forced and unconditional: a sandbox nobody is waiting on
        is a sandbox that should not still be running.
        """
        if not _DOCKER_NAME.match(name or ""):
            raise SandboxPolicyError(f"sandbox {name!r}", ["not a safe container name"])
        await self._run(["docker", "stop", "--time", str(timeout), name], timeout=timeout + 15)
        res = await self._run(["docker", "rm", "--force", "--volumes", name], timeout=30)
        gone = res.returncode == 0 or "no such container" in res.stderr.lower()
        if not gone:
            logger.warning("sandbox %s could not be removed: %s", name, res.stderr.strip()[-200:])
        return gone

    async def status(self, name: str) -> str:
        """Docker's state for *name* (``running``, ``exited``, ...), or ``absent``."""
        if not _DOCKER_NAME.match(name or ""):
            raise SandboxPolicyError(f"sandbox {name!r}", ["not a safe container name"])
        res = await self._run(
            ["docker", "inspect", "--format", "{{.State.Status}}", name], timeout=30
        )
        if res.returncode != 0:
            return "absent"
        return res.stdout.strip() or "absent"


# ── compose.sandbox.yaml, held to the same policy ────────────
# Compose keys that hand a container something this chassis refuses to hand
# it. Mapped to the sentence reported when they appear.
_FORBIDDEN_COMPOSE_KEYS = {
    "env_file": "reads an env file (the app's .env carries every provider key)",
    "ports": "publishes a port to the host",
    "devices": "maps a host device",
    "device_cgroup_rules": "widens device access",
    "cgroup_parent": "escapes its cgroup",
    "privileged": "runs privileged",
    "userns_mode": "overrides the user namespace",
    "sysctls": "sets kernel parameters",
    "cap_add": "adds capabilities back",
    "extra_hosts": "overrides name resolution",
    "secrets": "mounts a compose secret",
    "volumes_from": "inherits another container's mounts",
}
_FORBIDDEN_HOST_SHARING = {"pid": "host", "ipc": "host", "network_mode": "host", "uts": "host"}


def compose_path() -> Path:
    """Path to ``compose.sandbox.yaml`` at the repository root."""
    return Path(__file__).resolve().parents[3] / SANDBOX_COMPOSE_FILE


def _compose_env(raw: object) -> dict[str, str]:
    """Normalise compose's two environment forms into a dict."""
    if isinstance(raw, dict):
        return {str(k): "" if v is None else str(v) for k, v in raw.items()}
    env: dict[str, str] = {}
    for item in raw or []:  # type: ignore[union-attr]
        name, _, value = str(item).partition("=")
        env[name] = value
    return env


def compose_service_networks(service: dict, networks: dict | None = None) -> list[str]:
    """The real names of every network *service* is attached to.

    Compose lets a service name its networks as a list or as a mapping, and a
    network's real name comes from its own ``name:`` key when it has one. Both
    are normalised here so the topology rules compare the names docker will
    actually create.
    """
    attached = service.get("networks") or []
    keys = list(attached) if isinstance(attached, (dict, list, tuple)) else [attached]
    out: list[str] = []
    for key in keys:
        declared = (networks or {}).get(str(key), {}) or {}
        out.append(str(declared.get("name") or key))
    return out


def network_topology_violations(document: dict) -> list[str]:
    """Every way *document* lets something reach the network it should not.

    The container-chassis rules live in :func:`spec_violations`. These are the
    rules about *reachability*, which a per-container check cannot see:

    * exactly one network may have a gateway, and it must be the outbound one.
      Every other network must be ``internal: true``, which is what makes "no
      route out" a property of the bridge rather than of a flag on a process;
    * only the egress proxy may be attached to that outbound network. It is
      the component that judges destinations; anything else there would be a
      second way out, unjudged;
    * the known services are attached to exactly the networks
      :data:`SANDBOX_SERVICE_NETWORKS` says, no more. In particular the
      workspace — where untrusted errand work runs — shares no network with
      the browser, so the browser's control endpoint is not merely un-named
      to it but unroutable from it;
    * a service nobody wrote a rule for may only be on the workspace bridge,
      so adding a service to this stack cannot quietly grant it the control
      channel or a route out.
    """
    bad: list[str] = []
    services = document.get("services") or {}
    networks = document.get("networks") or {}

    external: list[str] = []
    for key, declared in networks.items():
        real = str((declared or {}).get("name") or key)
        if (declared or {}).get("internal"):
            continue
        external.append(real)
        if real != SANDBOX_OUTBOUND_NETWORK:
            bad.append(
                f"network {key} is not internal-only and is not the outbound network"
                f" {SANDBOX_OUTBOUND_NETWORK}"
            )
    if len(external) > 1:
        bad.append(f"more than one network has a route out: {', '.join(sorted(external))}")

    on_outbound: list[str] = []
    for name, service in services.items():
        attached = compose_service_networks(service or {}, networks)
        if SANDBOX_OUTBOUND_NETWORK in attached:
            on_outbound.append(name)
        expected = SANDBOX_SERVICE_NETWORKS.get(name)
        if expected is None:
            # Default-deny for a service nobody has reviewed: the bridge that
            # reaches nothing, or nothing at all.
            for net in attached:
                if net != SANDBOX_WORKSPACE_NETWORK:
                    bad.append(
                        f"{name} is attached to {net}, and a service with no reviewed"
                        f" topology may only be on {SANDBOX_WORKSPACE_NETWORK}"
                    )
            continue
        if set(attached) != set(expected):
            bad.append(
                f"{name} is attached to [{', '.join(attached) or 'nothing'}] rather than"
                f" exactly [{', '.join(expected)}]"
            )
    if sorted(on_outbound) != [EGRESS_SERVICE] and services:
        bad.append(
            f"the outbound network's members are [{', '.join(sorted(on_outbound)) or 'none'}]"
            f" rather than exactly [{EGRESS_SERVICE}]: everything that leaves this stack"
            " must go through the proxy"
        )
    return bad


def spec_from_compose(name: str, service: dict, networks: dict | None = None) -> SandboxSpec:
    """Build a :class:`SandboxSpec` out of one compose service definition.

    Only the fields the policy cares about are carried over; the point is to
    run :func:`spec_violations` against the file a human actually brings up,
    instead of trusting that it matches the Python defaults.
    """
    attached = compose_service_networks(service, networks)
    # A SandboxSpec carries one network because ``docker run`` attaches one.
    # The egress proxy is on two, one of which is the outbound bridge, so the
    # spec reports its *internal* attachment and the outbound one is judged
    # separately by :func:`compose_violations` — which is the honest split:
    # the spec policy is about the container's chassis, and who is allowed a
    # route to the internet is a property of the file's topology, checked
    # explicitly rather than by whichever network happened to be listed first.
    internal = [n for n in attached if n != SANDBOX_OUTBOUND_NETWORK]
    network = internal[0] if internal else (attached[0] if attached else "")
    return SandboxSpec(
        name=f"compose-{name}",
        image=str(service.get("image") or ""),
        role=name,
        user=str(service.get("user") or ""),
        network=network,
        network_mode=service.get("network_mode"),
        privileged=bool(service.get("privileged", False)),
        read_only_root=bool(service.get("read_only", False)),
        cap_drop=tuple(str(c) for c in service.get("cap_drop") or ()),
        cap_add=tuple(str(c) for c in service.get("cap_add") or ()),
        security_opt=tuple(str(o) for o in service.get("security_opt") or ()),
        pids_limit=int(service.get("pids_limit") or 0),
        memory=str(service.get("mem_limit") or ""),
        cpus=str(service.get("cpus") or ""),
        tmpfs=tuple(str(t) for t in service.get("tmpfs") or ()),
        mounts=tuple(str(v) for v in service.get("volumes") or ()),
        env=_compose_env(service.get("environment")),
        working_dir=str(service.get("working_dir") or WORKSPACE_DIR),
    )


def compose_violations(path: Path | None = None) -> dict[str, list[str]]:
    """Check ``compose.sandbox.yaml`` against the sandbox policy.

    Returns service name -> violations (plus the pseudo-service ``"compose"``
    for file-level problems). An empty dict means the file is clean.
    """
    import yaml

    target = path or compose_path()
    document = yaml.safe_load(target.read_text()) or {}
    services = document.get("services") or {}
    networks = document.get("networks") or {}
    found: dict[str, list[str]] = {}

    file_level: list[str] = []
    if document.get("volumes"):
        file_level.append("declares named volumes at the top level")
    if not services:
        file_level.append("declares no services")
    if not networks:
        file_level.append("declares no networks, so its services are on the default bridge")
    file_level.extend(network_topology_violations(document))
    if file_level:
        found["compose"] = file_level

    for name, service in services.items():
        service = service or {}
        bad = [
            f"{name} {reason}"
            for key, reason in _FORBIDDEN_COMPOSE_KEYS.items()
            if service.get(key)
        ]
        bad += [
            f"{name} shares the host's {key} namespace"
            for key, value in _FORBIDDEN_HOST_SHARING.items()
            if str(service.get(key) or "").lower().startswith(value)
        ]
        if not service.get("networks"):
            bad.append(f"{name} is on the default network, not a sandbox network")
        bad += spec_violations(spec_from_compose(name, service, networks))
        if bad:
            found[name] = bad
    return found

"""Docker commands for product containers.

Every product container: no capabilities beyond the one Caddy's binary asks for, no new
privileges, read-only root, a non-root user, memory, CPU and process limits, no host
mounts, and a network of its own with no way out (``--internal``, isolated gateway: not
even the host answers). Only the router shares that network.

Everything here is named ``lgp-*`` and labelled; nothing else is ever removed.
"""

from __future__ import annotations

import asyncio
import contextlib
import os
import re
import stat
from pathlib import Path
from typing import TYPE_CHECKING

from life_graph.config import settings

if TYPE_CHECKING:
    from collections.abc import Sequence

    from life_graph.models.db import ProductRelease

LABEL = "life-graph.product"
PREFIX = "lgp-"
APP_PORT = 8080
UID = "10001:10001"
HARDENING = (
    "--cap-drop", "ALL", "--cap-add", "NET_BIND_SERVICE", "--security-opt", "no-new-privileges",
    "--pids-limit", "128", "--cpus", "1", "--cpu-shares", "512", "--user", UID, "--read-only",
    "--tmpfs", "/tmp:size=64m,mode=1777", "--log-opt", "max-size=5m", "--log-opt", "max-file=2",
)  # fmt: skip


class DeployError(Exception):
    """A deploy step failed; the message is shown to the owner."""


def state_dir(*parts: str) -> Path:
    path = Path(settings.product_deploy_state_dir).expanduser().joinpath(*parts)
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    return path


def slug(name: str, project_id: object) -> str:
    """``habit-tracker-1a2b3c4d``: readable, and unique even when names collide."""
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:30] or "product"
    return f"{base}-{str(project_id)[:8]}"


def container_name(row: ProductRelease) -> str:
    return f"{PREFIX}{row.id.hex[:12]}"


def image_name(row: ProductRelease) -> str:
    return f"{PREFIX}{str(row.project_id)[:8]}:{row.id.hex[:12]}"


async def run(
    argv: Sequence[str],
    *,
    timeout: float = 60,
    env: dict[str, str] | None = None,
    stdin: Path | None = None,
    stdout: Path | None = None,
) -> tuple[int, str]:
    """``(exit code, output tail)``. *stdin*/*stdout* name files for the data copies."""
    with contextlib.ExitStack() as files:
        source = files.enter_context(stdin.open("rb")) if stdin else asyncio.subprocess.DEVNULL
        if stdout:
            fd = os.open(stdout, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            sink = files.enter_context(os.fdopen(fd, "wb"))
        else:
            sink = asyncio.subprocess.PIPE
        proc = await asyncio.create_subprocess_exec(
            *argv, stdin=source, stdout=sink, stderr=asyncio.subprocess.PIPE,
            env={**os.environ, **env} if env else None,
        )  # fmt: skip
        try:
            out, err = await asyncio.wait_for(proc.communicate(), timeout)
        except BaseException as exc:
            with contextlib.suppress(ProcessLookupError):
                proc.kill()
            await proc.wait()
            if isinstance(exc, TimeoutError):
                return 124, f"timed out after {timeout:.0f}s"
            raise
    text = ((out or b"") + (err or b"")).decode("utf-8", "replace").strip()
    return proc.returncode or 0, text


async def docker(*args: str, timeout: float = 60, **kw: object) -> str:
    """Run a docker command. Raises :class:`DeployError` when it fails."""
    code, text = await run(["docker", *args], timeout=timeout, **kw)  # type: ignore[arg-type]
    if code != 0:
        raise DeployError(f"docker {args[0]} failed: {text[-400:]}")
    return text


async def exists(kind: str, name: str) -> bool:
    return (await run(["docker", kind, "inspect", name]))[0] == 0


async def ensure_network(name: str) -> None:
    if await exists("network", name):
        return
    await docker(
        "network", "create", "--internal", "--label", f"{LABEL}=1",
        "-o", "com.docker.network.bridge.gateway_mode_ipv4=isolated", name,
    )  # fmt: skip


async def remove_network(name: str, router: str) -> None:
    _ours(name)
    await run(["docker", "network", "disconnect", "-f", name, router])
    await run(["docker", "network", "rm", name])


async def ensure_volume(name: str) -> None:
    if not await exists("volume", name):
        await docker("volume", "create", "--label", f"{LABEL}=1", name)


async def remove_volume(name: str) -> None:
    """Only ever a rehearsal or preview copy: live data volumes end in ``-data``."""
    _ours(name)
    if name.endswith("-data"):
        raise DeployError("refusing to remove a product's live data")
    await run(["docker", "volume", "rm", name])


async def remove_container(name: str) -> None:
    _ours(name)
    await run(["docker", "rm", "-f", "-v", name], timeout=90)


async def remove_image(name: str) -> None:
    _ours(name)
    await run(["docker", "image", "rm", name])


def _ours(name: str) -> None:
    if not name.startswith(PREFIX):
        raise DeployError(f"refusing to touch {name!r}: not a product's")


def read_secrets(product: str) -> dict[str, str]:
    """``KEY=value`` lines of the product's secrets file, or ``{}`` without one.

    Refused unless it is the runner user's own plain file with mode 600.
    """
    path = Path(settings.product_deploy_secrets_dir).expanduser() / f"{product}.env"
    try:
        info = path.lstat()
    except FileNotFoundError:
        return {}
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise DeployError(f"the secrets file {path.name} must be a plain file with mode 600")
    out = {}
    for line in path.read_text("utf-8").splitlines():
        key, eq, value = line.strip().partition("=")
        if eq and re.fullmatch(r"[A-Z][A-Z0-9_]*", key):
            out[key] = value.strip().strip("\"'")
    return out


def redact(text: str, secrets: dict[str, str]) -> str:
    for value in sorted(secrets.values(), key=len, reverse=True):
        if len(value) >= 4:
            text = text.replace(value, "[secret]")
    return text


def _app_args(
    kind: str, network: str, volume: str | None, secrets: dict[str, str], mode: str
) -> list[str]:
    memory = (
        settings.product_deploy_server_memory
        if kind == "server"
        else settings.product_deploy_static_memory
    )
    args = [
        *HARDENING, "--memory", memory, "--memory-swap", memory, "--network", network,
        "--label", f"{LABEL}=1", "-e", f"APP_ENV={mode}",
    ]  # fmt: skip
    if volume:
        args += ["-v", f"{volume}:/data"]
    for key in secrets:  # by name: values never reach the command line
        if key not in ("PATH", "DOCKER_HOST", "HOME"):
            args += ["-e", key]
    return args


def _secret_env(secrets: dict[str, str]) -> dict[str, str] | None:
    return {k: v for k, v in secrets.items() if k not in ("PATH", "DOCKER_HOST", "HOME")} or None


async def start_app(
    name: str,
    image: str,
    *,
    kind: str,
    network: str,
    volume: str | None = None,
    secrets: dict[str, str] | None = None,
    mode: str = "preview",
) -> None:
    await remove_container(name)
    secrets = secrets or {}
    await docker(
        "run", "-d", "--name", name, "--restart", "unless-stopped",
        *_app_args(kind, network, volume, secrets, mode), image,
        env=_secret_env(secrets), timeout=90,
    )  # fmt: skip


async def run_migration(
    name: str,
    image: str,
    command: str,
    *,
    network: str,
    volume: str,
    secrets: dict[str, str] | None = None,
    mode: str = "preview",
) -> None:
    secrets = secrets or {}
    code, text = await run(
        ["docker", "run", "--rm", "--name", name,
         *_app_args("server", network, volume, secrets, mode),
         "--entrypoint", "sh", image, "-c", command],
        env=_secret_env(secrets), timeout=600,
    )  # fmt: skip
    if code != 0:
        await remove_container(name)
        raise DeployError(f"the database migration failed: {redact(text, secrets)[-400:]}")


def _tar(volume: str, image: str, *args: str) -> list[str]:
    return [
        "docker", "run", "--rm", "-i", *HARDENING, "--memory", "256m", "--network", "none",
        "--label", f"{LABEL}=1", "-v", f"{volume}:/data", "--entrypoint", "sh", image, *args,
    ]  # fmt: skip


async def save_data(volume: str, image: str, target: Path) -> None:
    """Copy *volume* into the tar file *target* (mode 600), then read it back once."""
    code, text = await run(
        _tar(volume, image, "-c", "tar -C /data -cf - ."), stdout=target, timeout=900
    )
    if code == 0:
        code, text = await run(["tar", "-tf", str(target)], stdout=Path(os.devnull), timeout=300)
    if code != 0:
        target.unlink(missing_ok=True)
        raise DeployError(f"backing up the data failed: {text[-300:]}")


async def load_data(volume: str, image: str, source: Path) -> None:
    """Make *volume* hold exactly what *source* (a :func:`save_data` file) holds."""
    script = "find /data -mindepth 1 -delete && tar -C /data -xf -"
    code, text = await run(_tar(volume, image, "-c", script), stdin=source, timeout=900)
    if code != 0:
        raise DeployError(f"restoring the data failed: {text[-300:]}")

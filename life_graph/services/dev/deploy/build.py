"""A commit to a runnable image.

The commit is unpacked into a scratch folder, its dependencies are installed behind the
registry-only proxy and its build command runs with no network: both in the verifier
sandbox (services/dev/sandbox.py). The image is then assembled by a Dockerfile written
here that only copies files, so nothing from the repo runs during ``docker build``.
"""

from __future__ import annotations

import asyncio
import json
import shutil
import tarfile
from typing import TYPE_CHECKING, Any

from life_graph.config import settings
from life_graph.services.dev import sandbox
from life_graph.services.dev.deploy import contract as contracts
from life_graph.services.dev.deploy import host

if TYPE_CHECKING:
    from pathlib import Path

    from life_graph.models.db import ProductRelease

BUILD_TIMEOUT = 900
_STATIC_CADDY = (
    "{\n\tadmin off\n\tauto_https off\n\tpersist_config off\n}\n"
    f":{host.APP_PORT} {{\n\troot * /srv\n\tencode gzip\n"
    '\t@hashed path /assets/*\n\theader @hashed Cache-Control "max-age=31536000, immutable"\n'
    "\t@page not path /assets/*\n\theader @page Cache-Control no-cache\n"
    "\ttry_files {path} {path}/index.html /index.html\n\tfile_server\n}\n"
)


def dockerfile(c: contracts.Contract) -> str:
    if c.kind == "static":
        return (
            f"FROM {settings.product_deploy_caddy_image}\n"
            "ENV XDG_CONFIG_HOME=/tmp XDG_DATA_HOME=/tmp\n"
            "COPY --from=ours Caddyfile /etc/caddy/Caddyfile\n"
            f"COPY --chown={host.UID} {c.output}/ /srv/\n"
        )
    return (
        f"FROM {settings.product_deploy_node_image}\n"
        f"ENV NODE_ENV=production PORT={host.APP_PORT} DATA_DIR=/data HOME=/tmp\n"
        f"COPY --from=ours --chown={host.UID} data/ /data/\n"
        "WORKDIR /app\n"
        f"COPY --chown={host.UID} . /app/\n"
        f"COPY --from=deps --chown={host.UID} node_modules/ /app/node_modules/\n"
        f'CMD ["sh", "-c", {json.dumps(c.start or "")}]\n'
    )


async def unpack(repo: str, commit: str, target: Path) -> None:
    """The tree of *commit* into *target*; links that leave it are refused."""
    archive = target.parent / "src.tar"
    argv = ["git", "-C", repo, "-c", "core.fsmonitor=false", "archive", "--format=tar", commit]
    code, text = await host.run(argv, stdout=archive, timeout=120)
    if code != 0:
        raise host.DeployError(f"commit {commit[:7]} could not be read: {text[-200:]}")

    def extract() -> None:
        with tarfile.open(archive) as tar:
            tar.extractall(target, filter="data")

    try:
        await asyncio.to_thread(extract)
    except tarfile.TarError as exc:
        raise host.DeployError(f"the repo holds a file that cannot be unpacked: {exc}") from exc


async def _run_build(src: Path, env: Path, command: str, name: str) -> None:
    (src / "node_modules").mkdir(exist_ok=True)
    argv = [
        "docker", "run", "--rm", "--name", name, "--network", "none",
        *sandbox._limits(
            memory=settings.verifier_sandbox_memory, cpus=settings.verifier_sandbox_cpus
        ),
        "--read-only", "--tmpfs", "/tmp:size=512m,mode=1777", "-e", "HOME=/tmp", "-e", "CI=1",
        "-v", f"{src}:/work", "-v", f"{env / 'node_modules'}:/work/node_modules:ro",
        "-w", "/work", "--entrypoint", "sh", settings.verifier_sandbox_node_image, "-c", command,
    ]  # fmt: skip
    res = await sandbox._exec(argv, timeout=BUILD_TIMEOUT, container=name)
    if res.returncode != 0:
        raise host.DeployError(f"the build failed: {(res.stderr or res.stdout).strip()[-600:]}")


async def build(row: ProductRelease, project: dict[str, Any]) -> tuple[str, contracts.Contract]:
    """Build *row*'s commit. Returns ``(image, contract)``; raises :class:`host.DeployError`."""
    work = host.state_dir("builds") / row.id.hex
    shutil.rmtree(work, ignore_errors=True)
    src, ours = work / "src", work / "ours"
    (ours / "data").mkdir(parents=True)
    src.mkdir()
    image = host.image_name(row)
    meta = project.get("scan_metadata") or {}
    try:
        await unpack(str(project["path"]), row.commit, src)
        c = contracts.read(src)
        env = ours  # no package.json: nothing to install
        (ours / "node_modules").mkdir()
        if (src / "package.json").is_file():
            env = await sandbox.prepare_node_env(
                src, meta.get("sandbox_setup"), allow=meta.get("sandbox_setup_allow")
            )
        if c.build:
            await _run_build(src, env, c.build, f"{host.container_name(row)}-build")
        out = src / c.output
        if c.kind == "static" and not (out / "index.html").is_file():
            raise host.DeployError(f"the build made no {c.output}/index.html")
        (ours / "Caddyfile").write_text(_STATIC_CADDY, "utf-8")
        (ours / "Dockerfile").write_text(dockerfile(c), "utf-8")
        # Beside our Dockerfile, so the repo's own .dockerignore is not read.
        (ours / "Dockerfile.dockerignore").write_text(".git\nnode_modules\n.env*\n", "utf-8")
        await host.docker(
            "build", "-q", "-t", image, "--label", f"{host.LABEL}=1",
            "-f", str(ours / "Dockerfile"), "--build-context", f"ours={ours}",
            "--build-context", f"deps={env}", str(src),
            timeout=600,
        )  # fmt: skip
        return image, c
    except (sandbox.SandboxUnavailableError, contracts.ContractError) as exc:
        raise host.DeployError(str(exc)[-600:]) from exc
    finally:
        await asyncio.to_thread(shutil.rmtree, work, True)

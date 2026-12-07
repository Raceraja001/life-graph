"""The products' router: one Caddy container that owns every product port.

Ports are published on loopback only; the front door (``tailscale serve``) was pointed at
them once and never changes again. Switching a product to a new version is a config
reload, so no connection is refused. The config is a file in the state folder, rewritten
from the database, and Caddy keeps the old one when a new one does not load.

A product container shares a network with the router, so each site only answers callers
from the router's own edge network (the published port): one product cannot read another
through it. ``Content-Security-Policy`` keeps a product's page from calling anything but
itself: every service on this host shares its hostname.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from life_graph.config import settings
from life_graph.services.dev.deploy import host

NAME = "lgp-router"
EDGE = "lgp-edge"


@dataclass(frozen=True)
class Route:
    port: int
    container: str


def port_range(raw: str) -> range:
    first, last = (int(p) for p in raw.split("-"))
    return range(first, last + 1)


def live_ports() -> range:
    return port_range(settings.product_deploy_live_ports)


def preview_ports() -> range:
    return port_range(settings.product_deploy_preview_ports)


def url(port: int | None) -> str | None:
    base = settings.product_deploy_public_url.strip().rstrip("/")
    return f"{base}:{port}" if base and port else None


def caddyfile(routes: list[Route], edge_subnet: str) -> str:
    """The whole config: a site per route, and a plain 404 on every unused port."""
    by_port = {r.port: r.container for r in routes}
    out = ["{\n\tadmin localhost:2019\n\tauto_https off\n\tpersist_config off\n}\n"]
    for port in [*live_ports(), *preview_ports()]:
        name = by_port.get(port)
        out.append(f":{port} {{\n\t@outside not remote_ip {edge_subnet}\n\tabort @outside")
        if name is None:
            out.append('\trespond "Nothing is running here." 404\n}\n')
            continue
        out.append(
            f"\theader {{\n\t\tX-Product-Release {name}\n"
            "\t\t+Content-Security-Policy \"connect-src 'self'; form-action 'self'; "
            "frame-src 'self'; worker-src 'self'\"\n\t\tdefer\n\t}\n"
            f"\treverse_proxy {name}:{host.APP_PORT} {{\n"
            "\t\theader_up -Tailscale-*\n\t\theader_up X-Forwarded-Proto https\n"
            "\t\tlb_try_duration 20s\n\t}\n}\n"
        )
    return "\n".join(out)


async def ensure() -> bool:
    """The router container runs, with the configured ports. True when it was made anew."""
    if not await host.exists("network", EDGE):
        await host.docker("network", "create", "--label", f"{host.LABEL}=1", EDGE)
    ports = f"{settings.product_deploy_live_ports},{settings.product_deploy_preview_ports}"
    code, found = await host.run(
        ["docker", "container", "inspect", "-f",
         f'{{{{.State.Running}}}} {{{{index .Config.Labels "{host.LABEL}.ports"}}}}', NAME]
    )  # fmt: skip
    if code == 0 and found == f"true {ports}":
        return False
    if code == 0 and found == f"false {ports}":
        await host.docker("start", NAME)
        return False
    await host.remove_container(NAME)
    folder = host.state_dir("router")
    if not (folder / "Caddyfile").exists():
        await _write([])
    publish = [
        arg
        for p in [*live_ports(), *preview_ports()]
        for arg in ("-p", f"127.0.0.1:{p}:{p}")
    ]  # fmt: skip
    uid = f"{os.getuid()}:{os.getgid()}"  # the config folder is this user's, mode 700
    await host.docker(
        "run", "-d", "--name", NAME, "--restart", "unless-stopped", *host.HARDENING,
        "--user", uid, "--memory", "128m", "--memory-swap", "128m", "--network", EDGE,
        "--label", f"{host.LABEL}=1", "--label", f"{host.LABEL}.ports={ports}",
        "-e", "XDG_CONFIG_HOME=/tmp", "-e", "XDG_DATA_HOME=/tmp", *publish,
        "-v", f"{folder}:/etc/caddy:ro", settings.product_deploy_caddy_image,
        timeout=90,
    )  # fmt: skip
    return True


async def _write(routes: list[Route]) -> None:
    subnet = await host.docker(
        "network", "inspect", "-f", "{{range .IPAM.Config}}{{.Subnet}} {{end}}", EDGE
    )
    folder = host.state_dir("router")
    partial = folder / "Caddyfile.new"
    partial.write_text(caddyfile(routes, subnet.strip()), "utf-8")
    partial.replace(folder / "Caddyfile")


async def apply(routes: list[Route]) -> None:
    """Serve exactly *routes*. Raises :class:`host.DeployError`; Caddy then keeps the old."""
    await _write(routes)
    await host.docker("exec", NAME, "caddy", "reload", "--config", "/etc/caddy/Caddyfile")


async def join(network: str) -> None:
    code, text = await host.run(["docker", "network", "connect", network, NAME])
    if code != 0 and "already exists" not in text:
        raise host.DeployError(f"the router could not join {network}: {text[-200:]}")


async def fetch_ok(container: str, path: str) -> bool:
    """Does *container* answer *path* with a success, asked from the router?"""
    target = f"http://{container}:{host.APP_PORT}{path}"
    argv = ["docker", "exec", NAME, "wget", "-q", "-T", "5", "-O", "/dev/null", target]
    return (await host.run(argv, timeout=15))[0] == 0

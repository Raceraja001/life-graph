"""Running a version: previews, the try-out before the owner is asked, and going live.

Going live never removes what works before the new version has proved itself:

- **No database change:** the new container starts beside the old one on the same data,
  is checked, gets the traffic, is checked again through the router; only then is the old
  one removed. Any failure leaves, or puts back, the old one.
- **Database change:** first a rehearsal on a copy of the data while the old version keeps
  serving. Then the old one stops (so no write can be lost), the data is backed up, the
  migration runs and the new version is checked. Any failure restores that backup and
  starts the old version again.

``details.phase = "cutover"`` marks the second case's stopped window, so a runner that died
in it puts the old version back when it starts (:func:`recover`).
"""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

import httpx
from sqlalchemy import select

from life_graph.models.db import ProductRelease
from life_graph.services.dev.deploy import build as builder
from life_graph.services.dev.deploy import checks, flow, health, host, router
from life_graph.services.dev.deploy.contract import Contract

if TYPE_CHECKING:
    import uuid

    from sqlalchemy.ext.asyncio import async_sessionmaker

logger = logging.getLogger(__name__)

KEEP_VERSIONS = 3
KEEP_BACKUPS = 10


async def save(sf: async_sessionmaker, row: ProductRelease, **fields: Any) -> None:
    """Store *fields* on the row (``details`` merges) and on the object in hand."""
    async with sf() as session:
        stored = await session.get(ProductRelease, row.id, with_for_update=True)
        if "details" in fields:
            fields["details"] = {**stored.details, **fields["details"]}
        for key, value in fields.items():
            setattr(stored, key, value)
            setattr(row, key, value)
        await session.commit()


async def routes(sf: async_sessionmaker, **override: ProductRelease) -> list[router.Route]:
    """What the database says is being served; *override* is the row taking over its port."""
    async with sf() as session:
        found = await session.execute(
            select(ProductRelease).where(
                ProductRelease.status.in_(("live", "ready")), ProductRelease.port.is_not(None)
            )
        )
        served = {r.port: host.container_name(r) for r in found.scalars()}
    served.update({r.port: host.container_name(r) for r in override.values()})
    return [router.Route(port, name) for port, name in served.items()]


async def free_port(sf: async_sessionmaker, row: ProductRelease, ports: range) -> int | None:
    """A port no other row holds. A product keeps its production port for good."""
    async with sf() as session:
        held = (
            await session.execute(
                select(ProductRelease.port, ProductRelease.project_id).where(
                    ProductRelease.port.in_(list(ports)),
                    (ProductRelease.kind == flow.PRODUCTION)
                    | ProductRelease.status.in_(("building", "ready")),
                )
            )
        ).all()
    if row.kind == flow.PRODUCTION:
        mine = next((port for port, pid in held if pid == row.project_id), None)
        if mine:
            return mine
    return next((p for p in ports if p not in {port for port, _ in held}), None)


def live_names(project_id: uuid.UUID) -> tuple[str, str]:
    """The live network and data volume. By id, so renaming a product keeps its data."""
    base = f"{host.PREFIX}{str(project_id)[:13]}"
    return f"{base}-live", f"{base}-data"


async def _start_alone(row: ProductRelease, image: str, c: Contract) -> None:
    """Run *row* by itself on a network and an empty data volume of its own, and check it."""
    name = host.container_name(row)
    net, volume = f"{name}-net", f"{name}-tmp" if c.kind == "server" else None
    await host.ensure_network(net)
    await router.join(net)
    if volume:
        await host.remove_volume(volume)
        await host.ensure_volume(volume)
        if c.migrate:
            await host.run_migration(f"{name}-mig", image, c.migrate, network=net, volume=volume)
    await host.start_app(name, image, kind=c.kind, network=net, volume=volume)
    await checks.check(name, net, c.health)


async def stop_alone(row: ProductRelease, *, image: bool = False) -> None:
    """Remove everything :func:`_start_alone` made for *row*."""
    name = host.container_name(row)
    await host.remove_container(name)
    await host.remove_container(f"{name}-mig")
    await host.remove_volume(f"{name}-tmp")
    await host.remove_network(f"{name}-net", router.NAME)
    if image:
        await host.remove_image(host.image_name(row))


async def preview(sf: async_sessionmaker, row: ProductRelease, project: dict[str, Any]) -> None:
    """Build and serve a branch. A failed one keeps nothing running."""
    await save(sf, row, status="building")
    try:
        image, c = await builder.build(row, project)
        await _start_alone(row, image, c)
    except host.DeployError as exc:
        await stop_alone(row, image=True)
        await save(sf, row, status="failed", reason=str(exc), ended_at=datetime.now(UTC))
        return
    async with sf() as session:
        # An older preview of the same branch gives way only now that this one works.
        older = [
            r for r in await flow.rows(session, row.tenant_id, row.project_id,
                                       kind=flow.PREVIEW, statuses=("ready", "failed"))
            if r.ref == row.ref and r.id != row.id
        ]  # fmt: skip
    # It takes over the branch's address, so a link to a preview keeps working.
    port = next((r.port for r in older if r.port), None)
    port = port or await free_port(sf, row, router.preview_ports()) or await _make_room(sf)
    await save(
        sf, row, status="ready", image=image, port=port, live_at=datetime.now(UTC),
        details={"contract": c.as_dict()},
    )  # fmt: skip
    for old in older:
        await save(sf, old, status="removed", port=None, reason="Replaced by a newer commit.",
                   ended_at=datetime.now(UTC))  # fmt: skip
    await router.apply(await routes(sf))
    for old in older:
        await stop_alone(old, image=True)


async def _make_room(sf: async_sessionmaker) -> int:
    """End the oldest preview; returns its port."""
    async with sf() as session:
        oldest = (
            await session.execute(
                select(ProductRelease)
                .where(ProductRelease.kind == flow.PREVIEW, ProductRelease.status == "ready")
                .order_by(ProductRelease.live_at)
                .limit(1)
            )
        ).scalar_one()
    port = oldest.port
    await end_preview(sf, oldest, "Made room for a newer preview.")
    return port


async def end_preview(
    sf: async_sessionmaker, row: ProductRelease, why: str, *, closed: bool = False
) -> None:
    await save(sf, row, status="removed", port=None, reason=why, ended_at=datetime.now(UTC),
               details={"closed": closed})  # fmt: skip
    await router.apply(await routes(sf))
    await stop_alone(row, image=True)


async def _migrates(
    live: ProductRelease | None, row: ProductRelease, c: Contract, project: dict[str, Any]
) -> bool:
    if not c.migrate or row.details.get("rollback_of"):
        return False
    if live is None or not c.migrations:
        return True
    argv = ["git", "-C", str(project["path"]), "diff", "--quiet", live.commit, row.commit,
            "--", c.migrations, builder.contracts.FILE]  # fmt: skip
    return (await host.run(argv))[0] != 0


async def _live(sf: async_sessionmaker, row: ProductRelease) -> ProductRelease | None:
    async with sf() as session:
        found = await flow.rows(session, row.tenant_id, row.project_id, statuses=("live",))
    return found[0] if found else None


async def candidate(sf: async_sessionmaker, row: ProductRelease, project: dict[str, Any]) -> None:
    """Build a merged commit, try it out by itself, then ask the owner."""
    await save(sf, row, status="building")
    try:
        image, c = await builder.build(row, project)
        await _start_alone(row, image, c)
    except host.DeployError as exc:
        await stop_alone(row, image=True)
        await fail(sf, row, project, f"It was not offered for release: {exc}")
        return
    await stop_alone(row)
    live = await _live(sf, row)
    migrates = await _migrates(live, row, c, project)
    await save(sf, row, image=image, details={"contract": c.as_dict(), "migrates": migrates})
    async with sf() as session:
        await flow.lock(session, row.project_id)
        stored = await session.get(ProductRelease, row.id, with_for_update=True)
        waiting = await flow.rows(session, row.tenant_id, row.project_id, statuses=("pending",))
        replaced = [
            old for old in waiting
            if await flow.supersede(session, old, "A newer version is ready.")
        ]  # fmt: skip
        appr = await flow.file_approval(
            session, stored, project["name"], first=live is None, migrates=migrates
        )
        await session.commit()
    for old in replaced:
        await host.remove_image(host.image_name(old))
    if not replaced:  # already asked about this product: no second push
        await health.ask_owner(row.tenant_id, appr)


async def fail(
    sf: async_sessionmaker, row: ProductRelease, project: dict[str, Any], why: str
) -> None:
    await save(sf, row, status="failed", reason=why, ended_at=datetime.now(UTC))
    await health.announce(
        row.tenant_id, f"release-{row.id.hex[:12]}", f"{project['name']}: release failed", why
    )


async def through_router(row: ProductRelease, path: str) -> None:
    """The public path serves *row* itself, not the version before it."""
    async with httpx.AsyncClient(timeout=25) as client:
        try:
            res = await client.get(f"http://127.0.0.1:{row.port}{path}")
        except httpx.HTTPError as exc:
            raise host.DeployError(f"no answer after the switch ({type(exc).__name__})") from exc
    if not res.is_success or res.headers.get("X-Product-Release") != host.container_name(row):
        raise host.DeployError(f"wrong answer after the switch (HTTP {res.status_code})")


async def go_live(sf: async_sessionmaker, row: ProductRelease, project: dict[str, Any]) -> None:
    """Release an approved row (see the module doc). Never leaves the product worse off."""
    old = await _live(sf, row)
    await save(
        sf, row, status="deploying",
        details={"phase": "start", "old": str(old.id) if old else None},
    )  # fmt: skip
    try:
        port = await free_port(sf, row, router.live_ports())
        if port is None:
            raise host.DeployError("every production port is in use")
        await save(sf, row, port=port)
        if not row.image or not await host.exists("image", row.image):
            image, built = await builder.build(row, project)
            await save(sf, row, image=image, details={"contract": built.as_dict()})
        c = Contract(**row.details["contract"])
        migrates = await _migrates(old, row, c, project)
        await _release(sf, row, project, c, old, migrates)
    except host.DeployError as exc:
        await _back_to(sf, row, project, old, str(exc))
        return
    now = datetime.now(UTC)
    async with sf() as session:
        if old is not None:
            before = await session.get(ProductRelease, old.id, with_for_update=True)
            before.status = "rolled_back" if row.details.get("rollback_of") else "previous"
            before.ended_at = now
            await session.flush()  # one live row at a time (uq_product_releases_live)
        stored = await session.get(ProductRelease, row.id, with_for_update=True)
        stored.status, stored.live_at = "live", now
        stored.details = {**stored.details, "phase": "done", "migrated": migrates}
        await session.commit()
    if old is not None:
        await host.remove_container(host.container_name(old))
    await _tidy(sf, row, project)


async def _release(
    sf: async_sessionmaker,
    row: ProductRelease,
    project: dict[str, Any],
    c: Contract,
    old: ProductRelease | None,
    migrates: bool,
) -> None:
    slug = host.slug(project["name"], project["id"])
    net, data = live_names(row.project_id)
    name, volume = host.container_name(row), data if c.kind == "server" else None
    secrets = host.read_secrets(slug)
    await host.ensure_network(net)
    await router.join(net)
    if volume:
        await host.ensure_volume(volume)
    if migrates:
        if old is not None:
            await _rehearse(row, c, data, host.container_name(old))
        backup = host.state_dir("backups", slug) / f"{datetime.now(UTC):%Y%m%d-%H%M%S}-{name}.tar"
        # From here until the new version works, the old one is stopped.
        await save(sf, row, details={"phase": "cutover"})
        if old is not None:
            await host.docker("stop", "-t", "20", host.container_name(old), timeout=60)
        await host.save_data(data, row.image, backup)
        await save(sf, row, details={"backup": str(backup)})
        await host.run_migration(
            f"{name}-mig", row.image, c.migrate or "true", network=net, volume=data,
            secrets=secrets, mode="production",
        )  # fmt: skip
    await host.start_app(
        name, row.image, kind=c.kind, network=net, volume=volume, secrets=secrets,
        mode="production",
    )  # fmt: skip
    await checks.check(name, net, c.health, secrets)
    await router.apply(await routes(sf, new=row))
    await through_router(row, c.health)


async def _rehearse(row: ProductRelease, c: Contract, data: str, old: str) -> None:
    """The migration and the new version on a copy of the live data, without secrets."""
    name = host.container_name(row)
    net, copy = f"{name}-net", f"{name}-tmp"
    tar = host.state_dir("builds") / f"{name}.tar"
    try:
        await host.docker("pause", old)  # a moment, so the copy is of one instant
        try:
            await host.save_data(data, row.image, tar)
        finally:
            await host.docker("unpause", old)
        await host.remove_volume(copy)
        await host.ensure_volume(copy)
        await host.load_data(copy, row.image, tar)
        await host.ensure_network(net)
        await router.join(net)
        await host.run_migration(
            f"{name}-mig", row.image, c.migrate or "true", network=net, volume=copy
        )
        await host.start_app(name, row.image, kind=c.kind, network=net, volume=copy)
        await checks.check(name, net, c.health)
    except host.DeployError as exc:
        raise host.DeployError(f"the rehearsal on a copy of the data failed: {exc}") from exc
    finally:
        tar.unlink(missing_ok=True)
        await stop_alone(row)


async def _back_to(
    sf: async_sessionmaker,
    row: ProductRelease,
    project: dict[str, Any],
    old: ProductRelease | None,
    why: str,
) -> None:
    """Undo a failed release: the old version serves again, on the data it had."""
    await stop_alone(row)
    notes = [why.rstrip(".") + "."]
    backup = row.details.get("backup")
    if row.details.get("phase") == "cutover":
        try:
            if backup:
                await host.load_data(live_names(row.project_id)[1], row.image, Path(backup))
                notes.append("The data was put back as it was before the release.")
            if old is not None:
                await host.docker("start", host.container_name(old))
        except host.DeployError as exc:
            # Do not start the old version on half-restored data.
            notes.append(f"Putting the old version back failed too: {exc}. The backup is {backup}.")
            old = None
    await router.apply(await routes(sf))
    if old is not None:
        try:
            await through_router(old, (old.details.get("contract") or {}).get("health") or "/")
            notes.append(f"The version before it ({old.commit[:7]}) is still live.")
        except host.DeployError as exc:
            notes.append(f"The version before it ({old.commit[:7]}) does not answer: {exc}.")
    else:
        notes.append("Nothing is live.")
    # A first release that failed holds no port; nor does a failed later one need its own.
    await save(sf, row, details={"phase": "undone"}, port=None)
    await fail(sf, row, project, " ".join(notes))


async def recover(sf: async_sessionmaker, projects: dict[uuid.UUID, dict[str, Any]]) -> None:
    """After a restart: finish or undo what the last runner was in the middle of."""
    async with sf() as session:
        found = await session.execute(
            select(ProductRelease).where(ProductRelease.status.in_(("building", "deploying")))
        )
        stuck = list(found.scalars())
    for row in stuck:
        project = projects.get(row.project_id)
        if project is None:
            continue
        if row.status == "building":
            await stop_alone(row)
            await save(sf, row, status="queued", port=None)
        elif row.details.get("phase") == "cutover":
            await recover_one(sf, row, project, "The server restarted during the release")
        else:
            await stop_alone(row)
            await save(sf, row, status="approved")


async def reconnect(sf: async_sessionmaker) -> None:
    """Give a fresh router its networks and routes, and drop containers nothing points at.

    Only containers named after a row here are candidates: never anything else.
    """
    async with sf() as session:
        every = list((await session.execute(select(ProductRelease))).scalars())
    by_name = {host.container_name(r): r for r in every}
    for name, row in by_name.items():
        if row.status in ("live", "ready"):
            live = row.status == "live"
            await router.join(live_names(row.project_id)[0] if live else f"{name}-net")
    running = await host.docker(
        "ps", "-a", "--filter", f"label={host.LABEL}=1", "--format", "{{.Names}}"
    )
    for name in running.split():
        row = by_name.get(name)
        if row is not None and row.status not in ("live", "ready", "building", "deploying"):
            await host.remove_container(name)
    await router.apply(await routes(sf))


async def recover_one(
    sf: async_sessionmaker, row: ProductRelease, project: dict[str, Any], why: str
) -> None:
    """Undo *row*'s half-done release."""
    await _back_to(sf, row, project, await _live(sf, row), why)


async def _tidy(sf: async_sessionmaker, row: ProductRelease, project: dict[str, Any]) -> None:
    """Keep the live version, the last few before it, and the newest backups."""
    async with sf() as session:
        done = await flow.rows(session, row.tenant_id, row.project_id, kind=flow.PRODUCTION)
    ran = sorted((r for r in done if r.status == "previous" and r.live_at),
                 key=lambda r: r.live_at, reverse=True)  # fmt: skip
    keep = {r.image for r in ran[:KEEP_VERSIONS]} | {
        r.image for r in done if r.status in ("live", "pending", *flow.BUSY)
    }
    for old in done:
        if old.image and old.image not in keep:
            await host.remove_image(old.image)
            await save(sf, old, image=None)
    backups = sorted(
        host.state_dir("backups", host.slug(project["name"], project["id"])).glob("*.tar"),
        reverse=True,
    )
    for path in backups[KEEP_BACKUPS:]:
        path.unlink(missing_ok=True)

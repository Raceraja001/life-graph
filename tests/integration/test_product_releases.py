"""Release rows end to end: proposals, the owner's decision, rollback, previews.

Docker is faked here. ``LIFE_GRAPH_TEST_DOCKER_DEPLOY=1`` also runs the real thing
(:func:`test_real_release_failure_and_rollback`): a server with a database, a broken
release, a broken migration, a restore.
"""

from __future__ import annotations

import os
import subprocess
import uuid
from datetime import UTC, datetime, timedelta

import httpx
import pytest
import pytest_asyncio

from life_graph.models.db import ProductRelease, Project
from life_graph.services.approvals import ApprovalService
from life_graph.services.dev.deploy import build, checks, flow, health, host, rollout, router, watch
from life_graph.services.dev.deploy.contract import Contract
from life_graph.services.dev.review_lessons import OwnerOnlyApprovalError
from life_graph.storage.database import async_session

SERVER = Contract(kind="server", start="x", migrate="m", migrations=None)


@pytest_asyncio.fixture
async def product(tmp_path, monkeypatch):
    tenant, pid = f"rel_{uuid.uuid4().hex[:8]}", uuid.uuid4()
    meta = {"product_deploy": True, "pr_mode": "local", "base_branch": "main"}
    try:
        async with async_session() as s:
            s.add(Project(id=pid, tenant_id=tenant, name="App", path=str(tmp_path),
                          scan_metadata=meta))  # fmt: skip
            await s.commit()
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"no database: {exc}")
    said: list[str] = []

    async def announce(_tenant, _key, title, _body):
        said.append(title)

    async def ask(_tenant, appr):
        said.append(appr.title)

    monkeypatch.setattr(health, "announce", announce)
    monkeypatch.setattr(health, "ask_owner", ask)
    monkeypatch.setattr(host.settings, "product_deploy_state_dir", str(tmp_path / "state"))
    project = {"id": str(pid), "tenant_id": tenant, "name": "App", "path": str(tmp_path),
               "scan_metadata": meta}  # fmt: skip
    yield project, said
    async with async_session() as s:  # the ports are shared by every tenant
        for r in await flow.rows(s, tenant, pid):
            await s.delete(r)
        await s.commit()


@pytest.fixture
def fake(monkeypatch):
    """No docker: every step is logged; ``broken`` names the commits that fail their check."""
    log: list[str] = []
    broken: set[str] = set()
    contract = {"c": Contract()}

    def note(name, result=None):
        async def step(*args, **_kw):
            log.append(" ".join([name, *(str(a) for a in args if isinstance(a, str))]))
            return result

        return step

    for name in ("ensure_network", "ensure_volume", "remove_volume", "remove_container",
                 "remove_network", "remove_image", "start_app", "run_migration", "save_data",
                 "load_data", "docker"):  # fmt: skip
        monkeypatch.setattr(host, name, note(name, ""))
    monkeypatch.setattr(host, "exists", note("exists", True))
    for name in ("join", "apply"):
        monkeypatch.setattr(router, name, note(name))
    monkeypatch.setattr(rollout, "through_router", note("through_router"))
    commits: dict[str, str] = {}

    async def built(row, _project):
        commits[host.container_name(row)] = row.commit
        return host.image_name(row), contract["c"]

    async def checked(name, network, *_a):
        bad = commits.get(name) in broken and (
            "live" not in broken or network.endswith("-live")
        )  # fmt: skip
        if bad:
            raise host.DeployError("/ did not answer")

    monkeypatch.setattr(build, "build", built)
    monkeypatch.setattr(checks, "check", checked)
    return log, broken, contract


def branch(letter: str, ref: str = "main") -> watch.Branch:
    return watch.Branch(ref, letter * 40, f"change {letter}")


async def work(project) -> None:
    while await watch.work_one(async_session, {uuid.UUID(project["id"]): project}):
        pass


async def listed(project, **kw) -> list[ProductRelease]:
    async with async_session() as s:
        return await flow.rows(s, project["tenant_id"], uuid.UUID(project["id"]), **kw)


async def decide(project, decision="approve", who="owner"):
    (row,) = await listed(project, statuses=("pending",))
    async with async_session() as s:
        await ApprovalService(s).resolve(
            project["tenant_id"], str(row.approval_id), decision, resolved_by="t", decided_by=who
        )
        await s.commit()


async def release(project, letter: str) -> None:
    await watch.propose(async_session, project, branch(letter))
    await work(project)
    await decide(project)
    await work(project)


async def act(project, row, action, **kw):
    async with async_session() as s:
        new = await flow.act(
            s, project["tenant_id"], uuid.UUID(project["id"]), row.id, action, **kw
        )
        await s.commit()
    return new


async def statuses(project, kind="production"):
    return {r.commit[0]: r.status for r in reversed(await listed(project, kind=kind))}


async def test_only_the_owner_releases_and_a_newer_commit_replaces_the_question(product, fake):
    project, said = product
    for letter in "ab":
        await watch.propose(async_session, project, branch(letter))
        await work(project)
    await watch.propose(async_session, project, branch("b"))  # seen: not proposed again
    assert await statuses(project) == {"a": "superseded", "b": "pending"}
    assert said == ["Release App to production"]  # asked once
    for decision in ("approve", "reject"):
        with pytest.raises(OwnerOnlyApprovalError):
            await decide(project, decision, who="delegate")
    assert not [r for r in await listed(project) if r.status in ("approved", "live")]
    await decide(project)
    await work(project)
    assert (await statuses(project))["b"] == "live"


async def test_a_failed_release_keeps_the_old_one_and_says_why(product, fake):
    project, said = product
    _, broken, _ = fake
    await release(project, "a")
    broken |= {"b" * 40, "live"}
    await release(project, "b")
    assert await statuses(project) == {"a": "live", "b": "failed"}
    failed = (await listed(project, statuses=("failed",)))[0]
    assert "did not answer" in failed.reason and "aaaaaaa) is still live" in failed.reason
    assert said[-1] == "App: release failed"


async def test_a_broken_commit_is_never_offered(product, fake):
    project, _ = product
    fake[1].add("a" * 40)
    await watch.propose(async_session, project, branch("a"))
    await work(project)
    assert await statuses(project) == {"a": "failed"}


async def test_a_failed_migration_restores_the_data_before_the_old_version_starts(product, fake):
    project, _ = product
    log, broken, contract = fake
    contract["c"] = SERVER
    await release(project, "a")
    broken |= {"b" * 40, "live"}
    log.clear()
    await release(project, "b")
    old = host.container_name((await listed(project, statuses=("live",)))[0])
    steps = [s.split(" ")[0] if not s.startswith("docker") else s for s in log]
    stop = steps.index(f"docker stop -t 20 {old}")
    start = steps.index(f"docker start {old}")
    assert "save_data" in steps[stop:start] and "load_data" in steps[stop:start]
    assert steps.index("start_app", stop) > steps.index("run_migration", stop)
    assert "put back" in (await listed(project, statuses=("failed",)))[0].reason


async def test_rollback_needs_a_yes_when_the_data_changed(product, fake):
    project, _ = product
    fake[2]["c"] = SERVER
    await release(project, "a")
    await release(project, "b")
    a = next(r for r in await listed(project) if r.status == "previous")
    with pytest.raises(flow.ReleaseStateError, match="changed the database"):
        await act(project, a, "rollback")
    await act(project, a, "rollback", confirm_data=True)
    await work(project)
    live = (await listed(project, statuses=("live",)))[0]
    assert live.commit == a.commit and not live.details["migrated"]
    assert (await statuses(project))["b"] == "rolled_back"
    await watch.propose(async_session, project, branch("b"))
    assert not await listed(project, statuses=("queued",))  # what was undone stays undone


async def test_a_runner_that_died_mid_release_puts_the_old_version_back(product, fake):
    project, _ = product
    log, _, contract = fake
    contract["c"] = SERVER
    await release(project, "a")
    await watch.propose(async_session, project, branch("b"))
    await work(project)
    row = (await listed(project, statuses=("pending",)))[0]
    await rollout.save(async_session, row, status="deploying",
                       details={"phase": "cutover", "backup": "/b.tar"})  # fmt: skip
    log.clear()
    await rollout.recover(async_session, {uuid.UUID(project["id"]): project})
    assert await statuses(project) == {"a": "live", "b": "failed"}
    assert [s.split(" ")[0] for s in log if s.startswith(("load_data", "docker start"))] == [
        "load_data", "docker"]  # fmt: skip


async def test_previews_follow_their_branch(product, fake):
    project, _ = product
    now = datetime.now(UTC)

    async def sync(*branches, at=now):
        await watch.sync_previews(async_session, project, list(branches), at)
        await work(project)

    await sync(branch("a", "x"))
    port = (await listed(project, statuses=("ready",)))[0].port
    await sync(branch("b", "x"))
    (ready,) = await listed(project, statuses=("ready",))
    assert (ready.commit[0], ready.port) == ("b", port)  # the link keeps working
    fake[1].add("c" * 40)
    await sync(branch("c", "x"))
    assert await statuses(project, "preview") == {"a": "removed", "b": "ready", "c": "failed"}
    fake[1].clear()
    await sync(branch("d", "x"), at=now + timedelta(days=9))
    await sync(branch("d", "x"), at=now + timedelta(days=9))
    assert not await listed(project, statuses=("ready",))  # idle
    idle = next(r for r in await listed(project) if r.commit[0] == "d")
    await act(project, idle, "retry")
    await work(project)
    assert len(await listed(project, statuses=("ready",))) == 1
    await sync()
    assert not await listed(project, statuses=("ready", "queued", "failed"))  # closed


async def test_the_page_shows_what_runs_and_where(product, fake, monkeypatch):
    project, _ = product
    monkeypatch.setattr(host.settings, "product_deploy_public_url", "https://host.test")
    await release(project, "a")
    await release(project, "b")
    async with async_session() as s:
        data = await flow.view(s, project["tenant_id"], project)
    live, old = data["production"]
    assert data["enabled"] and (live["status"], old["status"]) == ("live", "previous")
    assert live["url"].startswith("https://host.test:") and old["url"] is None
    assert data["rollback"] == {"id": old["id"], "title": "change a", "commit": "a" * 12,
                                "data_note": None}  # fmt: skip


# ── The real thing ───────────────────────────────────────────

APP = """
const {DatabaseSync} = require('node:sqlite'); const http = require('node:http');
const db = new DatabaseSync(process.env.DATA_DIR + '/app.db');
const V = '%s';
http.createServer((q, s) => {
  if (q.url === '/add') db.exec("insert into notes(t) values ('n')");
  if (V === 'sick' && process.env.APP_ENV === 'production') { s.statusCode = 500; return s.end(); }
  const n = db.prepare('select count(*) c from notes').get().c;
  const cols = db.prepare("select count(*) c from pragma_table_info('notes')").get().c;
  s.setHeader('content-type', 'text/html'); s.end(`${V} notes=${n} cols=${cols}`);
}).listen(process.env.PORT);
"""
MIGRATE = """
const {DatabaseSync} = require('node:sqlite'); const fs = require('node:fs');
const db = new DatabaseSync(process.env.DATA_DIR + '/app.db');
db.exec('create table if not exists done(f text)');
for (const f of fs.readdirSync('migrations').sort())
  if (!db.prepare('select 1 from done where f=?').get(f)) {
    db.exec(fs.readFileSync('migrations/' + f, 'utf8'));
    db.prepare('insert into done values (?)').run(f);
  }
"""


@pytest.mark.skipif(not os.getenv("LIFE_GRAPH_TEST_DOCKER_DEPLOY"), reason="needs docker")
async def test_real_release_failure_and_rollback(product, monkeypatch, tmp_path):
    project, _ = product
    for target, name, value in (
        (host, "PREFIX", "lgp-test-"), (host, "LABEL", "life-graph.product-test"),
        (router, "NAME", "lgp-test-router"), (router, "EDGE", "lgp-test-edge"),
        (host.settings, "product_deploy_live_ports", "6463-6464"),
        (host.settings, "product_deploy_preview_ports", "6465-6466"),
        (host.settings, "product_deploy_health_timeout", 12),
    ):  # fmt: skip
        monkeypatch.setattr(target, name, value)
    repo = tmp_path / "repo"
    (repo / "migrations").mkdir(parents=True)
    project["path"] = str(repo)

    def git(*args):
        return subprocess.run(
            ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args],
            check=True, capture_output=True, text=True,
        ).stdout.strip()  # fmt: skip

    git("init", "-q", "-b", "main")
    (repo / "deploy.json").write_text(
        '{"kind":"server","build":null,"start":"node app.js","migrate":"node migrate.js",'
        '"migrations":"migrations"}'
    )
    (repo / "migrate.js").write_text(MIGRATE)

    async def ship(version, migration=None, letter=None):
        (repo / "app.js").write_text(APP % version)
        if migration:
            (repo / "migrations" / f"{letter}.sql").write_text(migration)
        git("add", "-A")
        git("commit", "-qm", version)
        await watch.propose(async_session, project, await watch._base(project, False))
        await work(project)
        if not await listed(project, statuses=("pending",)):
            return (await listed(project))[0]
        await decide(project)
        await work(project)
        return (await listed(project))[0]

    async def get(path="/"):
        async with httpx.AsyncClient(timeout=30) as c:
            return (await c.get(f"http://127.0.0.1:6463{path}")).text

    net, data = rollout.live_names(uuid.UUID(project["id"]))
    try:
        await router.ensure()
        one = await ship("v1", "create table notes(t text);", "1")
        assert one.status == "live", one.reason
        assert await get("/add") == "v1 notes=1 cols=1"

        # Works by itself, fails in production: traffic never leaves v1.
        sick = await ship("sick")
        assert sick.status == "failed" and await get() == "v1 notes=1 cols=1", sick.reason

        # The same with a migration that ran on the live data: the backup goes back.
        sick = await ship("sick", "alter table notes add column extra text;", "2")
        assert "put back" in sick.reason, sick.reason
        assert await get() == "v1 notes=1 cols=1"

        two = await ship("v2")
        assert two.status == "live", two.reason
        assert await get("/add") == "v2 notes=2 cols=2"
        await act(project, one, "rollback", confirm_data=True)
        await work(project)
        assert await get() == "v1 notes=2 cols=2"  # old code, nothing lost

        # A product container reaches neither the host, the internet nor its neighbours.
        name = host.container_name((await listed(project, statuses=("live",)))[0])
        probe = (
            "const n=require('net');const t=process.argv.slice(1).map(a=>new Promise(r=>{"
            "const[h,p]=a.split(':');const s=n.connect({host:h,port:+p,timeout:3000});"
            "s.on('connect',()=>r(a));s.on('error',()=>r(''));s.on('timeout',()=>r(''))}));"
            "Promise.all(t).then(r=>{console.log('open:'+r.join(''));process.exit()})"
        )
        gateways = subprocess.run(
            ["ip", "-4", "-o", "addr", "show"], capture_output=True, text=True, check=True
        ).stdout.split()
        hosts = [w.split("/")[0] for w in gateways if w.count(".") == 3 and "/" in w]
        targets = [f"{h}:{p}" for h in hosts if not h.startswith("127.") for p in (55432, 22)]
        out = await host.docker("exec", name, "node", "-e", probe, "1.1.1.1:443", *targets)
        assert out == "open:"
    finally:
        for row in await listed(project):
            await rollout.stop_alone(row, image=True)
        await host.remove_container(router.NAME)
        for n in (net, router.EDGE):
            await host.run(["docker", "network", "rm", n])
        await host.run(["docker", "volume", "rm", data])


async def test_previews_only_never_proposes_a_release(product, fake, monkeypatch):
    project, _ = product
    project["scan_metadata"] = {**project["scan_metadata"], "product_deploy": "previews"}

    async def base(*_a):
        return branch("a")

    async def branches(*_a):
        return [branch("b", "feat/x")]

    monkeypatch.setattr(watch, "_base", base)
    monkeypatch.setattr(watch, "_branches", branches)
    await watch.scan(async_session, {uuid.UUID(project["id"]): project})
    await work(project)
    assert await listed(project, kind=flow.PRODUCTION) == []
    assert await statuses(project, kind=flow.PREVIEW) == {"a": "ready", "b": "ready"}

"""The 3D world's tools: data generator, Ask server and event relay (scripts/world_*.py).

These guard the promises the world makes to the owner: tours only follow real links, a question can never
read outside life_graph/, and the relay never forwards event content.
"""

from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import re
import shutil
import socket
import sqlite3
import struct
import subprocess
import threading
import time
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def world_data(tmp_path_factory):
    gen = _load("gen_world_data")
    gen.OUT = tmp_path_factory.mktemp("world") / "data.js"
    assert gen.main() == 0
    text = gen.OUT.read_text()
    return json.loads(text[text.index("{") : text.rindex("}") + 1])


def test_every_tour_step_exists_and_hops_are_real(world_data):
    tours = world_data["tours"]
    assert {t["id"] for t in tours} >= {"store", "recall", "night", "agent", "approve"}
    for t in tours:
        assert len(t["steps"]) >= 3, t["id"]
        for st in t["steps"]:
            assert 0 <= st["b"] < len(world_data["buildings"])
            # a hop is an import, an HTTP call, a name in a list, or the start; never an invented link
            assert st["link"] in {"start", "import", "http", "named"}, (t["id"], st)


def test_links_point_at_real_buildings(world_data):
    n = len(world_data["buildings"])
    for b in world_data["buildings"]:
        for _, bid in b["calls"] + b["calledby"]:
            assert 0 <= bid < n
    assert all(a["b"] < n for a in world_data["agents"])


def test_ids_equal_indices(world_data):
    assert [b["id"] for b in world_data["buildings"]] == list(range(len(world_data["buildings"])))


def test_ask_context_for_selected_house_and_global_question(world_data):
    ws = _load("world_server")
    b = next(x for x in world_data["buildings"] if x["mod"] == "life_graph.core.memory_manager")
    ctx, used = ws.build_context("what does it do?", b["id"], world_data)
    assert used == [b] and "memory_manager" in ctx
    ctx, used = ws.build_context(
        "where are contradictions between memories detected?", None, world_data
    )
    assert any("contradiction" in x["mod"] for x in used)


def test_excerpt_never_reads_outside_life_graph(world_data):
    ws = _load("world_server")
    evil = dict(world_data["buildings"][0], path="scripts/world_server.py")
    assert ws.excerpt(evil, 5) == ""
    evil["path"] = "life_graph/../scripts/world_server.py"
    assert ws.excerpt(evil, 5) == ""
    evil["path"] = "../../etc/passwd"
    assert ws.excerpt(evil, 5) == ""


def _fake_life_graph(port: int, event: dict, ready: threading.Event) -> None:
    srv = socket.socket()
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", port))
    srv.listen(1)
    ready.set()
    c, _ = srv.accept()
    req = b""
    while b"\r\n\r\n" not in req:
        req += c.recv(1)
    key = [
        ln.split(b": ", 1)[1]
        for ln in req.split(b"\r\n")
        if ln.lower().startswith(b"sec-websocket-key")
    ][0].decode()
    acc = base64.b64encode(
        hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()
    ).decode()
    c.sendall(
        f"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: {acc}\r\n\r\n".encode()
    )
    pl = json.dumps(event).encode()
    c.sendall(bytes([0x81, 126]) + struct.pack(">H", len(pl)) + pl)  # 2-byte length path
    time.sleep(1.5)
    c.close()
    srv.close()


def test_relay_forwards_only_type_time_and_source():
    relay = _load("world_relay")
    port = 18991
    event = {
        "type": "driver:approval:filed",
        "timestamp": "2026-12-22T10:00:00+00:00",
        "source": "dispatch_approvals",
        "payload": {"text": "SECRET-MEMORY-TEXT", "pad": "x" * 300},
    }
    ready = threading.Event()
    threading.Thread(target=_fake_life_graph, args=(port, event, ready), daemon=True).start()
    assert ready.wait(3)
    client = relay.Client()
    with relay.clients_lock:
        relay.clients.add(client)
    threading.Thread(
        target=relay.ws_loop, args=("127.0.0.1", port, "/ws?tenant_id=t", "k"), daemon=True
    ).start()
    line = client.q.get(timeout=5).decode()
    with relay.clients_lock:
        relay.clients.discard(client)
    assert "SECRET" not in line and "payload" not in line
    got = json.loads(line.removeprefix("data: ").strip())
    assert got == {
        "type": "driver:approval:filed",
        "ts": "2026-12-22T10:00:00+00:00",
        "src": "dispatch_approvals",
    }


_QUIZ_CHECK = r"""
import { makeQuestion, mask } from '%(quiz)s';
import fs from 'node:fs';
const t = fs.readFileSync(process.argv[2], 'utf8'); const W = JSON.parse(t.slice(t.indexOf('{'), t.lastIndexOf('}') + 1));
let seed = 12345; const rnd = () => ((seed = (seed * 1664525 + 1013904223) %% 4294967296) / 4294967296);
const notes = { [W.buildings.find((b) => !b.folded && b.loc > 100).mod]: 'This is where memories get their importance score' };
const kinds = {}; let bad = [];
for (let i = 0; i < 400; i++) {
  const q = makeQuestion(W, { notes, stats: {}, rnd }); if (!q) { bad.push('null question'); continue; }
  kinds[q.kind] = (kinds[q.kind] || 0) + 1;
  if (!(q.answer >= 0 && q.answer < q.options.length)) bad.push(q.kind + ': bad answer index');
  if (new Set(q.options).size !== q.options.length) bad.push(q.kind + ': duplicate options');
  if (q.options.length !== 4) bad.push(q.kind + ': not 4 options');
  const right = q.options[q.answer]; const name = right.split('/').pop().toLowerCase();
  // the prompt must not contain the answer's own name (stems of 5+ letters) unless the question is about another file
  if (q.kind === 'what' || q.kind === 'tour') {
    for (const w of name.split(/[_\W]+/).filter((x) => x.length >= 5)) if (q.prompt.toLowerCase().includes(w)) bad.push(q.kind + ': prompt leaks "' + w + '": ' + q.prompt.slice(0, 80));
  }
}
console.log(JSON.stringify({ kinds, bad: bad.slice(0, 5), nbad: bad.length }));
"""


def test_quiz_questions_are_well_formed_and_never_leak_the_answer(world_data, tmp_path):
    import shutil
    import subprocess

    if shutil.which("node") is None:
        pytest.skip("node not installed")
    quiz = Path(__file__).resolve().parents[2] / "docs" / "world" / "v1" / "quiz.js"
    data = tmp_path / "data.js"
    data.write_text("window.WORLD = " + json.dumps(world_data) + ";")
    script = tmp_path / "check.mjs"
    script.write_text(_QUIZ_CHECK % {"quiz": quiz.as_posix()})
    out = subprocess.run(
        ["node", str(script), str(data)], capture_output=True, text=True, timeout=60, check=True
    ).stdout
    res = json.loads(out)
    assert res["nbad"] == 0, res["bad"]
    assert {"what", "where", "who", "note"} <= set(res["kinds"]), res["kinds"]


def test_world_v2_is_offline_and_every_import_exists():
    """The walkable world must load nothing from the internet and no missing file."""
    import re

    v2 = Path(__file__).resolve().parents[2] / "docs" / "world" / "v2"
    files = [*v2.rglob("*.js"), v2 / "index.html"]
    assert len(files) > 6
    for f in files:
        text = f.read_text(encoding="utf-8")
        for spec in re.findall(r"""(?:from|import)\s*\(?['"](\.{1,2}/[^'"]+)['"]""", text):
            assert (f.parent / spec).resolve().is_file(), f"{f.name} imports missing {spec}"
        if "vendor" not in f.parts:
            assert not re.search(
                r"""(?:src|href)=["']https?:|(?:from|import)\s*\(?['"]https?:""", text
            ), f.name


def _names(n: int, start: int = 0) -> list[str]:
    return [f"m{i}" for i in range(start, start + n)]


def test_a_house_keeps_its_plot_when_files_grow_come_and_go():
    gen = _load("gen_world_data")
    plots: dict = {}
    gen.settle(plots, "d", _names(10), "2026-01-01")
    before, size = dict(plots["d"]["slots"]), (plots["d"]["cols"], plots["d"]["rows"])

    # sizes changed (other order), one file gone, one added
    keep, rest = gen.settle(plots, "d", ["new1", *reversed(_names(9))], "2026-01-02")
    after = plots["d"]["slots"]
    assert rest == [] and len(keep) == 10
    assert {m: after[m] for m in _names(9)} == {m: before[m] for m in _names(9)}
    assert len(set(after.values())) == len(after)
    assert (plots["d"]["cols"], plots["d"]["rows"]) == size

    # the missing file is back the next night, on its old plot
    gen.settle(plots, "d", ["new1", *_names(10)], "2026-01-03")
    assert plots["d"]["slots"]["m9"] == before["m9"] and plots["d"]["gone"] == {}
    # gone for good: the plot is given up only after the keep time
    gen.settle(plots, "d", ["new1", *_names(9)], "2026-01-04")
    gen.settle(plots, "d", ["new1", *_names(9)], "2026-01-20")
    assert plots["d"]["slots"]["m9"] == before["m9"]
    gen.settle(plots, "d", ["new1", *_names(9)], "2026-03-01")
    assert "m9" not in plots["d"]["slots"]


def test_a_full_district_never_grows_moves_or_shares_a_plot():
    gen = _load("gen_world_data")
    plots: dict = {}
    keep, rest = gen.settle(plots, "d", _names(80))
    assert len(keep) == gen.MAX_BUILDINGS and len(rest) == 16
    before = dict(plots["d"]["slots"])
    # a small file from the barn becomes the largest of all: it does not evict a house
    keep2, _ = gen.settle(plots, "d", ["m79", *_names(79)])
    assert set(keep2) == set(keep)
    assert plots["d"]["slots"] == before
    # a small district that outgrows its room: the ground stays the same, the rest go to the barn
    small: dict = {}
    gen.settle(small, "s", _names(4))
    first, size = dict(small["s"]["slots"]), small["s"]["cols"] * small["s"]["rows"]
    keep, rest = gen.settle(small, "s", _names(30))
    slots = small["s"]["slots"]
    assert {m: slots[m] for m in first} == first
    assert sorted(keep + rest) == sorted(_names(30)) and rest
    assert "s.*" in slots and len(set(slots.values())) == len(slots) == len(keep) + 1
    assert small["s"]["cols"] * small["s"]["rows"] == size > max(slots.values())


def test_every_house_has_its_own_plot_and_the_seed_is_respected(world_data):
    gen = _load("gen_world_data")
    seed = json.loads(gen.PLOTS_SEED.read_text())
    seen = set()
    for b in world_data["buildings"]:
        cols, rows, _ = world_data["plots"][b["d"]]
        assert (b["d"], b["slot"]) not in seen
        assert b["slot"] < cols * rows
        seen.add((b["d"], b["slot"]))
        want = seed.get(b["d"], {}).get("slots", {}).get(b["mod"])
        assert want is None or want == b["slot"], b["mod"]


@pytest.mark.skipif(not shutil.which("node"), reason="needs node to run the page's own layout code")
def test_new_folders_never_move_the_town(world_data, tmp_path):
    src = (SCRIPTS.parent / "docs/world/v2/town.js").read_text()
    code = re.sub(r"^import .*$", "", src[: src.index("// ---------- textures")], flags=re.M)
    (tmp_path / "t.mjs").write_text(
        code
        + """
import fs from 'node:fs';
const W = JSON.parse(fs.readFileSync(process.argv[2])), at = (w) => planTown(w).plots, out = [at(W)];
const add = (id, cols, rows, n) => { W.plots[id] = [cols, rows, n]; out.push(at(W)); };
add('zebra', 3, 2, 1); add('alpha', 14, 5, 2); add('mid', 14, 5, 3); add('beta', 4, 2, 4);
console.log(JSON.stringify(out));
"""
    )
    (tmp_path / "w.json").write_text(json.dumps(world_data))
    run = subprocess.run(
        ["node", tmp_path / "t.mjs", tmp_path / "w.json"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert run.returncode == 0, run.stderr
    steps = json.loads(run.stdout)
    for old, new in zip(steps, steps[1:], strict=False):
        assert len(new) == len(old) + 1
        assert {d: new[d] for d in old} == old
    flat = list(steps[-1].values())
    for i, a in enumerate(flat):
        for b in flat[i + 1 :]:
            apart_x = a["x0"] + a["w"] <= b["x0"] or b["x0"] + b["w"] <= a["x0"]
            assert apart_x or a["z0"] + a["d"] <= b["z0"] or b["z0"] + b["d"] <= a["z0"]


def test_history_reports_what_was_heard_and_when_nobody_listened(tmp_path):
    relay = _load("world_relay")
    h = relay.History(tmp_path / "h.db")
    assert h.since(0, now=5.0)["recording_since"] is None  # the page must not say "no failures"
    t = 1_800_000_000.0
    h.alive(t, new=True)
    h.add("worker:job:completed", "worker.a", False, t + 10)
    h.add("worker:job:failed", "worker.b", True, t + 20)
    h.add("worker:job:failed", "worker.b", True, t + 30)
    h.alive(t + 40)
    h.alive(t + 45, new=True)  # a short break, but events in it are lost all the same
    h.alive(t + 60)
    h.alive(t + 1000)  # silent for 940 s

    got = relay.History(tmp_path / "h.db").since(t + 5, now=t + 1010)  # survives a restart
    assert got["recording_since"] == t * 1000
    assert got["gaps"] == [
        [(t + 40) * 1000, (t + 45) * 1000, "feed"],
        [(t + 60) * 1000, (t + 1000) * 1000, "feed"],
    ]
    assert [(g["src"], g["n"], g["bad"]) for g in got["groups"]] == [
        ("worker.b", 2, True),
        ("worker.a", 1, False),
    ]
    assert h.since(t + 25, now=t + 1010)["groups"][0]["n"] == 1
    # still down now: the open gap counts too
    assert h.since(t, now=t + 5000)["gaps"][-1] == [(t + 1000) * 1000, (t + 5000) * 1000, "feed"]


def test_a_silent_worker_is_a_gap_although_the_connection_is_fine(tmp_path):
    relay = _load("world_relay")
    h = relay.History(tmp_path / "h.db")
    t = 1_800_000_000.0
    h.alive(t, new=True)
    h.add("worker:job:completed", "worker.a", False, t + 10)
    for s in range(30, 2010, 30):
        h.alive(t + s)
        if s < 600:
            assert h.since(t, now=t + s)["gaps"] == []
    assert h.since(t, now=t + 2000)["gaps"] == [[(t + 10) * 1000, (t + 2000) * 1000, "worker"]]
    h.add("worker:job:completed", "worker.a", False, t + 2005)
    assert h.since(t, now=t + 2006)["gaps"] == [[(t + 10) * 1000, (t + 2005) * 1000, "worker"]]


def test_history_forgets_after_its_keep_time(tmp_path):
    relay = _load("world_relay")
    h = relay.History(tmp_path / "h.db")
    h.alive(1000.0)
    h.add("x", "y", False, 1000.0)
    h.pruned = 0.0
    h.alive(1000.0 + relay.KEEP_DAYS * 86400 + 10)
    assert h.db.execute("SELECT COUNT(*) FROM ev").fetchone() == (0,)


def test_a_broken_history_file_is_set_aside_not_deleted(tmp_path):
    relay = _load("world_relay")
    (tmp_path / "h.db").write_bytes(b"this is not a database" * 100)
    r = relay.Recorder(tmp_path / "h.db")
    r.event("driver:result", "dispatcher", True)
    assert r.since(0)["groups"][0]["n"] == 1
    [old] = tmp_path.glob("h.db.corrupt-*")
    assert old.read_bytes().startswith(b"this is not a database")


def test_a_locked_or_missing_history_never_blocks_the_feed_and_never_looks_complete(tmp_path):
    relay = _load("world_relay")
    r = relay.Recorder(tmp_path / "h.db")
    assert r.since(0)["groups"] == []
    lock = sqlite3.connect(tmp_path / "h.db", isolation_level=None)
    lock.execute("BEGIN IMMEDIATE")
    t = time.time()
    r.event("driver:result", "dispatcher", True)
    assert time.time() - t < 0.2
    assert r.since(0) is None  # not "no failures"
    lock.execute("ROLLBACK")
    for _ in range(3):
        got = r.since(0)
        if got:
            break
    assert got["groups"][0]["bad"] is True  # written once the lock was gone
    assert relay.Recorder(tmp_path / "nowhere" / "h.db").since(0) is None


def test_a_failed_run_is_marked_and_no_content_reaches_the_disk(tmp_path):
    relay = _load("world_relay")
    relay.recorder = relay.Recorder(tmp_path / "h.db")
    event = {
        "type": "driver:result",
        "timestamp": "2026-12-23T01:00:00+00:00",
        "source": "dispatcher",
        "payload": {"success": False, "landed_branch": "SECRET-BRANCH", "pad": "x" * 300},
    }
    ready = threading.Event()
    threading.Thread(target=_fake_life_graph, args=(18992, event, ready), daemon=True).start()
    assert ready.wait(3)
    client = relay.Client()
    with relay.clients_lock:
        relay.clients.add(client)
    threading.Thread(
        target=relay.ws_loop, args=("127.0.0.1", 18992, "/ws?tenant_id=t", "k"), daemon=True
    ).start()
    got = json.loads(client.q.get(timeout=5).decode().removeprefix("data: ").strip())
    assert got["bad"] is True and set(got) == {"type", "ts", "src", "bad"}
    time.sleep(0.1)  # the feed goes first, the record follows
    [group] = relay.recorder.since(0)["groups"]
    assert (group["type"], group["bad"]) == ("driver:result", True)
    for f in tmp_path.iterdir():
        assert b"SECRET" not in f.read_bytes()

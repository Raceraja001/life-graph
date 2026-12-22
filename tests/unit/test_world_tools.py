"""The 3D world's tools: data generator, Ask server and event relay (scripts/world_*.py).

These guard the promises the world makes to the owner: tours only follow real links, a question can never
read outside life_graph/, and the relay never forwards event content.
"""

from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import socket
import struct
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

#!/usr/bin/env python3
"""Relay life-graph's real event stream to the 3D world, stripped of all content.

Connects to life-graph's /ws (read side) with a dedicated key read from a root-only file, and re-serves
each event as Server-Sent Events at http://<host>:<port>/events carrying ONLY {type, ts, src}.
The payload (memory text, names, ...) is dropped here and never reaches the browser.

    python3 -I scripts/world_relay.py --host 100.104.207.76 --port 8498 \
        --key-file ~/.config/life-graph-world/relay.key --origin http://100.104.207.76:8497
"""

from __future__ import annotations

import argparse
import base64
import contextlib
import hashlib
import json
import os
import queue
import random
import socket
import struct
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
MAX_CLIENTS = 20
MAX_TYPES = 200


class Client:
    def __init__(self) -> None:
        self.q: queue.Queue = queue.Queue(maxsize=200)
        self.dead = False


clients: set[Client] = set()
clients_lock = threading.Lock()
counts_lock = threading.Lock()
state = {"connected": False, "since": 0.0, "last_error": "", "counts": {}}


def broadcast(ev: dict) -> None:
    line = f"data: {json.dumps(ev, separators=(',', ':'))}\n\n".encode()
    with clients_lock:
        for c in list(clients):
            try:
                c.q.put_nowait(line)
            except queue.Full:
                c.dead = True  # slow client: its handler sees the flag and closes, so the browser reconnects
                clients.discard(c)


class IdleError(Exception):
    """No frame started within the read timeout (a clean place to send a ping)."""


class Reader:
    def __init__(self, sock: socket.socket) -> None:
        self.s, self.buf = sock, b""

    def read(self, n: int, boundary: bool = False) -> bytes:
        deadline = time.time() + 60
        while len(self.buf) < n:
            try:
                chunk = self.s.recv(65536)
            except TimeoutError:
                if boundary and not self.buf:
                    raise IdleError from None
                if time.time() > deadline:
                    raise ConnectionError("stalled mid-frame") from None
                continue
            if not chunk:
                raise ConnectionError("closed")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out


def _send_frame(s: socket.socket, opcode: int, payload: bytes) -> None:
    mask = os.urandom(4)
    n = len(payload)
    head = bytes([0x80 | opcode]) + (
        bytes([0x80 | n]) if n < 126 else bytes([0x80 | 126]) + struct.pack(">H", n)
    )
    s.sendall(head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))


def ws_loop(host: str, port: int, path: str, key: str) -> None:
    backoff = 2
    while True:
        s = None
        try:
            s = socket.create_connection((host, port), timeout=10)
            k = base64.b64encode(os.urandom(16)).decode()
            req = (
                f"GET {path} HTTP/1.1\r\nHost: {host}:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                f"Sec-WebSocket-Key: {k}\r\nSec-WebSocket-Version: 13\r\nX-API-Key: {key}\r\n\r\n"
            )
            s.sendall(req.encode())
            head = b""
            while b"\r\n\r\n" not in head:
                head += s.recv(1)
                if not head or len(head) > 8192:
                    raise ConnectionError("bad handshake")
            lines = head.decode(errors="replace").split("\r\n")
            hdr = {
                x.split(":", 1)[0].strip().lower(): x.split(":", 1)[1].strip()
                for x in lines[1:]
                if ":" in x
            }
            want = base64.b64encode(hashlib.sha1((k + GUID).encode()).digest()).decode()
            if (
                " 101 " not in lines[0]
                or hdr.get("sec-websocket-accept") != want
                or hdr.get("upgrade", "").lower() != "websocket"
                or "upgrade" not in hdr.get("connection", "").lower()
            ):
                raise ConnectionError(f"handshake refused: {lines[0][:40]}")
            state.update(connected=True, since=time.time(), last_error="")
            backoff = 2
            s.settimeout(25)
            rd, frag, last_rx = Reader(s), b"", time.time()
            while True:
                try:
                    b0, b1 = rd.read(2, boundary=True)
                except IdleError:
                    if (
                        time.time() - last_rx > 80
                    ):  # our pings get a pong; silence this long = half-open socket
                        raise ConnectionError("no traffic, reconnecting") from None
                    _send_frame(s, 1, b"ping")  # life-graph answers "pong"
                    continue
                last_rx = time.time()
                op, n = b0 & 0x0F, b1 & 0x7F
                if n == 126:
                    n = struct.unpack(">H", rd.read(2))[0]
                elif n == 127:
                    n = struct.unpack(">Q", rd.read(8))[0]
                if n > 1_000_000:
                    raise ConnectionError("frame too large")
                data = rd.read(n)
                if op == 8:
                    raise ConnectionError("server closed")
                if op == 9:
                    _send_frame(s, 10, data)
                    continue
                if op in (1, 0):
                    frag += data
                    if len(frag) > 1_000_000:
                        raise ConnectionError("message too large")
                    if not (b0 & 0x80):
                        continue
                    msg, frag = frag, b""
                    try:
                        ev = json.loads(msg)
                    except ValueError:
                        continue
                    t = ev.get("type") if isinstance(ev, dict) else None
                    if not isinstance(t, str) or t == "pong":
                        continue
                    t = t[:60]
                    with counts_lock:
                        if t in state["counts"] or len(state["counts"]) < MAX_TYPES:
                            state["counts"][t] = state["counts"].get(t, 0) + 1
                    # CONTENT STRIPPED HERE: only type, time and the emitting component's name.
                    broadcast(
                        {
                            "type": t,
                            "ts": str(ev.get("timestamp", ""))[:32],
                            "src": str(ev.get("source", ""))[:40],
                        }
                    )
        except Exception as e:  # noqa: BLE001
            state.update(connected=False, last_error=type(e).__name__ + ": " + str(e)[:60])
        finally:
            if s is not None:
                with contextlib.suppress(OSError):
                    s.close()
        time.sleep(backoff + random.random())
        backoff = min(backoff * 2, 60)


def make_handler(origin: str, host_header: str):
    class H(BaseHTTPRequestHandler):
        timeout = 10  # request line/headers must arrive promptly

        def log_message(self, *a):
            pass

        def _cors(self):
            self.send_header("Access-Control-Allow-Origin", origin)

        def _refuse(self, code: int) -> None:
            self.send_response(code)
            self.send_header("Content-Length", "0")
            self.end_headers()

        def do_GET(self):  # noqa: N802
            # DNS-rebinding guard: only our own host name, and only the one page origin
            if self.headers.get("Host", "") != host_header:
                return self._refuse(421)
            og = self.headers.get("Origin")
            if og is not None and og != origin:
                return self._refuse(403)
            if self.path == "/status":
                with counts_lock:
                    counts = dict(state["counts"])
                raw = json.dumps(
                    {
                        "connected": state["connected"],
                        "since": state["since"],
                        "last_error": state["last_error"],
                        "counts": counts,
                    }
                ).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self._cors()
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return
            if self.path != "/events":
                return self._refuse(404)
            c = Client()
            with clients_lock:
                if len(clients) >= MAX_CLIENTS:
                    full = True
                else:
                    full = False
                    clients.add(c)
            if full:
                return self._refuse(503)
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self._cors()
            self.end_headers()
            self.connection.settimeout(30)  # a stalled peer can no longer block a writer forever
            try:
                self.wfile.write(b": connected\n\n")
                self.wfile.flush()
                while not c.dead:
                    try:
                        self.wfile.write(c.q.get(timeout=15))
                    except queue.Empty:
                        self.wfile.write(b": keepalive\n\n")
                    self.wfile.flush()
            except OSError:
                pass
            finally:
                with clients_lock:
                    clients.discard(c)

    return H


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8498)
    ap.add_argument("--key-file", required=True)
    ap.add_argument(
        "--origin", required=True, help="the one page origin allowed to read the stream"
    )
    ap.add_argument("--ws-host", default="127.0.0.1")
    ap.add_argument("--ws-port", type=int, default=8080)
    ap.add_argument("--tenant", default="raja")
    ap.add_argument(
        "--allow-remote-ws",
        action="store_true",
        help="allow a non-loopback life-graph host (the key would travel in clear text)",
    )
    a = ap.parse_args()
    if a.host in ("0.0.0.0", "::"):
        raise SystemExit("refusing to bind all interfaces")
    if a.ws_host not in ("127.0.0.1", "localhost", "::1") and not a.allow_remote_ws:
        raise SystemExit("refusing to send the key to a non-loopback host")
    kf = Path(a.key_file).expanduser()
    if kf.stat().st_mode & 0o077:
        raise SystemExit("key file must be private (chmod 600)")
    key = kf.read_text().strip()
    threading.Thread(
        target=ws_loop, args=(a.ws_host, a.ws_port, f"/ws?tenant_id={a.tenant}", key), daemon=True
    ).start()
    srv = ThreadingHTTPServer((a.host, a.port), make_handler(a.origin, f"{a.host}:{a.port}"))
    print(
        f"relay on http://{a.host}:{a.port}/events -> life-graph ws {a.ws_host}:{a.ws_port} (content stripped)",
        flush=True,
    )
    srv.serve_forever()


if __name__ == "__main__":
    main()

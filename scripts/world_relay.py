#!/usr/bin/env python3
"""Relay life-graph's real event stream to the 3D world, stripped of all content.

Connects to life-graph's /ws (read side) with a dedicated key read from a root-only file, and re-serves
each event as Server-Sent Events at http://<host>:<port>/events carrying ONLY {type, ts, src}, plus
"bad": true when a run reported success=false. The payload (memory text, names, ...) is dropped here.

With --history FILE the same few fields are kept for 14 days, so /history?since=<ms> can say what happened
while nobody was looking, and also when the relay itself was not listening.

/jobs lists recent coding jobs and what waits for the owner; /jobs/<id> gives one job's steps. They are
read from life-graph's API and cut down here to a job's number, title, project, times, and results from a
fixed list of words (:func:`job_steps`). Instructions, output, errors, notes and code never leave.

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
import re
import socket
import sqlite3
import struct
import threading
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
MAX_CLIENTS = 20
MAX_TYPES = 200
KEEP_DAYS = 14
# the same rule as the page: a human "rejected" or a dissent is a normal outcome, not an error
BAD = re.compile(r"(fail|timeout|error)")
SILENT_SECONDS = 60  # we ping every 25 s, so a longer silence means we are not connected
# the worker reports its every-minute jobs about every 4 minutes (life_graph/workers/live_events.py)
WORKER_SILENT_SECONDS = 660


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


class History:
    """Type, source and time of past events. No payload is ever given to it.

    Times when nothing could be heard are kept too ("gap"): the page must not say "no failures" about a
    time nobody was listening. ``who`` is "feed" (no connection to life-graph) or "worker" (connected, but
    the worker, which reports every few minutes, was silent: it or Redis was down).
    """

    def __init__(self, path: Path) -> None:
        self.lock = threading.Lock()
        self.db = sqlite3.connect(path, check_same_thread=False, timeout=1)
        self.db.executescript(
            "PRAGMA journal_mode=WAL;"
            "CREATE TABLE IF NOT EXISTS ev(at REAL, type TEXT, src TEXT, bad INTEGER);"
            "CREATE INDEX IF NOT EXISTS ev_at ON ev(at);"
            "CREATE TABLE IF NOT EXISTS gap(a REAL, b REAL, who TEXT);"
            "CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v REAL);"
        )
        self.pruned = 0.0

    def _get(self, k: str) -> float | None:
        row = self.db.execute("SELECT v FROM meta WHERE k=?", (k,)).fetchone()
        return row[0] if row else None

    def _set(self, k: str, v: float) -> None:
        self.db.execute("INSERT OR REPLACE INTO meta VALUES(?, ?)", (k, v))

    def ready(self) -> None:
        """Nothing to write; queued first, so that the file is opened at once."""

    def alive(self, now: float, new: bool = False) -> None:
        """The connection to life-graph works; *new* when it was just made, so a gap has ended."""
        with self.lock, self.db:
            last = self._get("alive")
            if last is None:
                self._set("start", now)
            elif new or now - last > SILENT_SECONDS:
                self.db.execute("INSERT INTO gap VALUES(?, ?, 'feed')", (last, now))
                self._set("feed_back", now)
            self._set("alive", now)
            if now - self.pruned > 3600:
                self.pruned, old = now, now - KEEP_DAYS * 86400
                self.db.execute("DELETE FROM ev WHERE at < ?", (old,))
                self.db.execute("DELETE FROM gap WHERE b < ?", (old,))

    def _worker_silence(self, now: float) -> tuple[float, float] | None:
        """How long the worker has been silent while we were connected, when that is too long."""
        last = self._get("worker") or self._get("start")
        if last is None:
            return None
        since = max(last, self._get("feed_back") or 0)
        return (since, now) if now - since > WORKER_SILENT_SECONDS else None

    def add(self, type_: str, src: str, bad: bool, now: float) -> None:
        with self.lock, self.db:
            self.db.execute("INSERT INTO ev VALUES(?, ?, ?, ?)", (now, type_, src, int(bad)))
            if type_.startswith("worker:"):
                if quiet := self._worker_silence(now):
                    self.db.execute("INSERT INTO gap VALUES(?, ?, 'worker')", quiet)
                self._set("worker", now)

    def since(self, a: float, now: float | None = None) -> dict:
        """What was heard after *a*, grouped; times in milliseconds for the page."""
        now = time.time() if now is None else now
        a = max(a, now - KEEP_DAYS * 86400)
        with self.lock:
            rows = self.db.execute(
                "SELECT type, src, bad, COUNT(*), MIN(at), MAX(at) FROM ev WHERE at > ? "
                "GROUP BY type, src, bad ORDER BY bad DESC, MAX(at) DESC LIMIT 300",
                (a,),
            ).fetchall()
            gaps = self.db.execute(
                "SELECT a, b, who FROM gap WHERE b > ? ORDER BY a", (a,)
            ).fetchall()
            start, last = self._get("start"), self._get("alive")
            if last is not None and now - last > SILENT_SECONDS:
                gaps.append((last, now, "feed"))  # still not listening
            elif quiet := self._worker_silence(now):
                gaps.append((*quiet, "worker"))

        def ms(t: float) -> int:
            return int(t * 1000)

        return {
            "from": ms(a),
            "now": ms(now),
            "recording_since": ms(start) if start is not None else None,
            "gaps": [[ms(max(x, a)), ms(y), w] for x, y, w in gaps],
            "groups": [
                {"type": t, "src": s, "bad": bool(b), "n": n, "first": ms(f), "last": ms(z)}
                for t, s, b, n, f, z in rows
            ],
        }


class Recorder:
    """Writes the history on its own thread, so a slow, locked or broken file never touches the live feed.

    What cannot be written yet waits in memory with its own time; until it is written, :meth:`since`
    refuses to answer rather than leave something out.
    """

    def __init__(self, path: Path) -> None:
        self.path, self.history = path, None
        self.q: queue.Queue = queue.Queue(maxsize=20_000)
        self.lost = False  # the queue overflowed: the record has a hole we cannot describe
        self.last_alive = 0.0
        self._put("ready")
        threading.Thread(target=self._run, daemon=True).start()

    def _open(self) -> History:
        try:
            return History(self.path)
        except sqlite3.OperationalError:
            raise  # locked, or the folder is missing: try again later
        except sqlite3.DatabaseError:  # not a database any more: set it aside and start a new one
            for end in ("-wal", "-shm", ""):
                old = self.path.with_name(self.path.name + end)
                if old.exists():
                    old.rename(old.with_name(f"{self.path.name}.corrupt-{int(time.time())}{end}"))
            return History(self.path)

    def _run(self) -> None:
        while True:
            name, args = self.q.get()
            while True:
                try:
                    if self.history is None:
                        self.history = self._open()
                    getattr(self.history, name)(*args)
                    break
                except sqlite3.OperationalError:
                    time.sleep(1)
                except (sqlite3.Error, OSError):  # broken while open: reopen, which sets it aside
                    self.history = None
                    time.sleep(1)
            self.q.task_done()

    def _put(self, name: str, *args) -> None:
        try:
            self.q.put_nowait((name, args))
        except queue.Full:
            self.lost = True

    def event(self, type_: str, src: str, bad: bool) -> None:
        self._put("add", type_, src, bad, time.time())

    def heard(self, new: bool = False) -> None:
        now = time.time()
        if new or now - self.last_alive >= 5:
            self.last_alive = now
            self._put("alive", now, new)

    def since(self, a: float) -> dict | None:
        """The answer, or None when it would be incomplete."""
        until = time.time() + 2
        while self.q.unfinished_tasks and time.time() < until:
            time.sleep(0.02)
        if self.q.unfinished_tasks or self.lost or self.history is None:
            return None
        return self.history.since(a)


recorder: Recorder | None = None

# ---------- one coding job, as steps ----------
TITLE_CHARS = 90
TASKS = "/api/v1/kernel/drivers/tasks"
ENDED = {
    "merged": "merged",
    "no_changes": "report",
    "completed": "report",
    "failed": "failed",
    "timeout": "failed",
    "cancelled": "cancelled",
    "dismissed": "closed",
    "pr_rejected": "closed",
    "closed": "closed",
    "parked": "parked",
}
CLASH = re.compile(r"clash|newer code|feedback round")
CHECK_NAME = re.compile(r"[a-z][a-z0-9_]{0,39}")


def _seconds(iso: str | None) -> float:
    try:
        return datetime.fromisoformat(str(iso)).timestamp()
    except ValueError:
        return 0.0


def _title(text: object) -> str:
    line = " ".join(str(text or "").split("\n")[0].split())
    return line if len(line) <= TITLE_CHARS else line[: TITLE_CHARS - 1].rsplit(" ", 1)[0] + "…"


def _check(steps: list[dict], at: str) -> dict:
    """The inspection under way, or a new one."""
    if not steps or steps[-1]["k"] != "check":
        steps.append({"k": "check", "at": at, "passed": 0, "total": 0, "failed": []})
    return steps[-1]


def _run_steps(events: list[dict]) -> list[dict]:
    steps: list[dict] = []
    driver = ""
    for e in events:
        kind, text, at = e.get("kind"), str(e.get("content") or ""), str(e.get("at") or "")
        last = steps[-1]["k"] if steps else ""
        if kind == "status" and text == "running":
            steps.append({"k": "start", "at": at})
        elif kind == "driver":
            driver = text.removeprefix("driver ").strip()[:30]
            for s in steps[-1:]:
                s["driver"] = driver
        elif (kind == "stage" and text == "budget_checked") or kind in (
            "agent_start",
            "escalation",
        ):
            if last != "make":
                steps.append({"k": "make", "at": at, "driver": driver})
        elif kind == "stage" and text in ("driver_executed", "worktree_verified"):
            if last == "make":
                steps[-1]["done"] = at
        elif kind == "stage" and text == "files_checked":
            if last == "make":
                _check(steps, at)
        elif kind == "verify":
            name, _, verdict = text.partition(": ")
            c = _check(steps, at)
            c["at"] = at
            c["total"] += 1
            if verdict.startswith("passed"):
                c["passed"] += 1
            elif CHECK_NAME.fullmatch(name):
                c["failed"].append(name)
        elif kind == "pr_watch" and last != "clash" and CLASH.search(text):
            steps.append({"k": "clash", "at": at})
    return steps


def _answer_steps(approvals: list[dict], filed: dict[str, str]) -> list[dict]:
    """Questions about the job. *filed*: when each one still open was asked, by id."""
    steps = []
    for a in approvals:
        status, by = a.get("status"), str(a.get("resolved_by") or "")
        what = str(a.get("kind") or "")[:30]
        if status == "pending":
            steps.append({"k": "wait", "at": filed.get(str(a.get("id")), ""), "what": what})
        elif by.startswith("system:"):
            continue  # replaced by a newer question, nobody answered it
        else:
            steps.append(
                {
                    "k": "answer",
                    "at": str(a.get("resolved_at") or ""),
                    "what": what,
                    "yes": status == "approved",
                    "by": "rule" if by.startswith("auto") else "you",
                }
            )
    return steps


def job_steps(task: dict, events: list[dict], filed: dict[str, str] | None = None) -> dict:
    """One coding job for the page: codes, times and counts. No text of the job but its title."""
    steps = _run_steps(events) + _answer_steps(task.get("approvals") or [], filed or {})
    latest = max((s["at"] for s in steps if s["at"]), key=_seconds, default="")
    for s in steps:
        s["at"] = s["at"] or latest
    steps.sort(key=lambda s: _seconds(s["at"]))
    out = job_line(task)
    if out["state"] not in (
        "running",
        "queued",
    ):  # a job that changes no files has nothing to inspect
        steps = [s for s in steps if s["k"] != "check" or s["total"]]
    if out["state"] in ENDED.values():
        ends = [s.get("done") or s["at"] for s in steps] + [str(task.get("completed_at") or "")]
        steps.append({"k": "end", "at": max(ends, key=_seconds), "how": out["state"]})
    return {**out, "steps": steps}


def job_line(task: dict) -> dict:
    """One line of the list: number, title, project, and how it stands."""
    stage, status = str(task.get("stage") or ""), str(task.get("status") or "")
    if status in ("running", "queued", "pending"):
        state = "running" if status == "running" else "queued"
    elif any(a.get("status") == "pending" for a in task.get("approvals") or []):
        state = "waiting"
    else:
        # "completed" only says the run is over; its change may still be waiting to be merged
        still_open = stage in ("needs_review", "awaiting_pr")
        state = "open" if still_open else ENDED.get(stage) or ENDED.get(status) or "open"
    return {
        "id": str(task.get("id") or ""),
        "title": _title(task.get("title")),
        "project": str(task.get("project_name") or "")[:40],
        "at": str(task.get("started_at") or task.get("created_at") or ""),
        "state": state,
    }


class Jobs:
    """Reads jobs from life-graph's API, each answer kept a few seconds so that many pages cost one read."""

    def __init__(self, base: str, key: str, tenant: str, keep: float = 3.0) -> None:
        self.base, self.keep = base, keep
        self.headers = {"X-API-Key": key, "X-Tenant-ID": tenant}
        self.lock = threading.Lock()
        self.cache: dict[str, tuple[float, dict]] = {}

    def _get(self, path: str):
        req = urllib.request.Request(self.base + path, headers=self.headers)
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.load(r)["data"]

    def _pending(self) -> list[dict]:
        return self._get("/api/v1/approvals?status=pending&limit=100")

    def _list(self) -> dict:
        tasks = self._get(f"{TASKS}?limit=40")
        names = {str(t.get("id")): _title(t.get("title")) for t in tasks}
        waiting = []
        for a in self._pending():
            job = str((a.get("payload") or {}).get("task_id") or "")
            item = {"kind": str(a.get("kind") or "")[:30], "at": str(a.get("created_at") or "")}
            if job in names:
                item.update(job=job, title=names[job])
            waiting.append(item)
        return {
            "now": int(time.time() * 1000),
            "jobs": [job_line(t) for t in tasks],
            "waiting": waiting,
        }

    def _one(self, job: str) -> dict:
        task = self._get(f"{TASKS}/{job}")
        events, after = [], 0
        for _ in range(12):  # a job keeps at most 5,000 events
            page = self._get(f"{TASKS}/{job}/events?limit=500&after={after}")
            events += page["events"]
            if len(page["events"]) < 500:
                break
            after = page["next_after"]
        asked = any(a.get("status") == "pending" for a in task.get("approvals") or [])
        filed = {str(a["id"]): str(a["created_at"]) for a in self._pending()} if asked else {}
        return job_steps(task, events, filed)

    def read(self, job: str | None = None) -> dict:
        with self.lock:  # one read at a time: a page that asks often cannot pile work on life-graph
            at, got = self.cache.get(job or "", (0.0, {}))
            if time.monotonic() - at > self.keep or not got:
                got = self._one(job) if job else self._list()
                if len(self.cache) > 60:
                    self.cache.clear()
                self.cache[job or ""] = (time.monotonic(), got)
            return got


jobs: Jobs | None = None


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
            if recorder:
                recorder.heard(new=True)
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
                if recorder:
                    recorder.heard()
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
                    # CONTENT STRIPPED HERE: only type, time, the emitting component's name, and whether
                    # a finished run said it did not succeed (its event type alone does not tell).
                    src = str(ev.get("source", ""))[:40]
                    payload = ev.get("payload")
                    failed = isinstance(payload, dict) and payload.get("success") is False
                    out = {"type": t, "ts": str(ev.get("timestamp", ""))[:32], "src": src}
                    if failed:
                        out["bad"] = True
                    broadcast(out)
                    if recorder:
                        recorder.event(t, src, failed or bool(BAD.search(t)))
        except Exception as e:  # noqa: BLE001
            state.update(connected=False, last_error=type(e).__name__ + ": " + str(e)[:60])
        finally:
            if s is not None:
                with contextlib.suppress(OSError):
                    s.close()
        time.sleep(backoff + random.random())
        backoff = min(backoff * 2, 60)


def make_handler(origin: str, *hosts: str):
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

        def _json(self, obj: dict) -> None:
            raw = json.dumps(obj).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self._cors()
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _jobs(self, job: str) -> None:
            if jobs is None:
                return self._refuse(404)
            try:
                wanted = str(uuid.UUID(job)) if job else None
            except ValueError:
                return self._refuse(400)
            try:
                got = jobs.read(wanted)
            except urllib.error.HTTPError as e:
                return self._refuse(404 if e.code == 404 else 502)
            except (OSError, ValueError, KeyError, TypeError):
                return self._refuse(502)
            return self._json(got)

        def do_GET(self):  # noqa: N802
            # DNS-rebinding guard: only our own host names, and only the one page origin
            if self.headers.get("Host", "") not in hosts:
                return self._refuse(421)
            og = self.headers.get("Origin")
            if og is not None and og != origin:
                return self._refuse(403)
            if self.path == "/status":
                with counts_lock:
                    counts = dict(state["counts"])
                return self._json(
                    {
                        "connected": state["connected"],
                        "since": state["since"],
                        "last_error": state["last_error"],
                        "counts": counts,
                    }
                )
            url = urlsplit(self.path)
            if url.path == "/history":
                if recorder is None:
                    return self._refuse(404)
                try:
                    since = int(parse_qs(url.query)["since"][0][:16]) / 1000
                except (KeyError, ValueError):
                    return self._refuse(400)
                try:
                    got = recorder.since(since)
                except sqlite3.Error:
                    got = None
                return self._refuse(503) if got is None else self._json(got)
            if url.path == "/jobs" or url.path.startswith("/jobs/"):
                return self._jobs(url.path[len("/jobs/") :])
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
    ap.add_argument(
        "--also-host",
        action="append",
        default=[],
        help="another Host to answer to, e.g. the HTTPS name that serves this at /feed",
    )
    ap.add_argument("--history", help="keep type, source and time of events in this file")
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
    if a.history:
        global recorder
        recorder = Recorder(Path(a.history).expanduser())
    global jobs
    jobs = Jobs(f"http://{a.ws_host}:{a.ws_port}", key, a.tenant)
    threading.Thread(
        target=ws_loop, args=(a.ws_host, a.ws_port, f"/ws?tenant_id={a.tenant}", key), daemon=True
    ).start()
    srv = ThreadingHTTPServer(
        (a.host, a.port), make_handler(a.origin, f"{a.host}:{a.port}", *a.also_host)
    )
    print(
        f"relay on http://{a.host}:{a.port}/events -> life-graph ws {a.ws_host}:{a.ws_port} (content stripped)",
        flush=True,
    )
    srv.serve_forever()


if __name__ == "__main__":
    main()

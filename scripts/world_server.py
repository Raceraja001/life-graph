#!/usr/bin/env python3
"""Serve the Life Graph world and answer questions about the code with the local qwen4 model.

Read-only and local: serves docs/world/v1/, and POST /ask builds a context from the generated
world data plus an excerpt of the real file, then asks qwen4 on loopback (no key, no internet).

    python3 scripts/world_server.py --host 100.104.207.76 --port 8497
"""

from __future__ import annotations

import argparse
import json
import re
import threading
import time
import urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "docs" / "world" / "v1"
DATA = WEB / "data.js"
LLM_URL = "http://127.0.0.1:11435/v1/chat/completions"
MODEL = "qwen4"
STOP = set(
    [
        "the",
        "a",
        "an",
        "is",
        "are",
        "was",
        "of",
        "to",
        "in",
        "on",
        "and",
        "or",
        "for",
        "what",
        "does",
        "do",
        "how",
        "who",
        "why",
        "which",
        "with",
        "this",
        "that",
        "it",
        "its",
        "from",
        "by",
        "be",
        "as",
        "at",
        "when",
        "where",
        "can",
        "i",
        "me",
        "my",
    ]
)
_reload = threading.Lock()
_lock = threading.Lock()  # one question at a time: the GPU is shared
_cache: dict = {"mtime": 0, "w": None}

SYSTEM = (
    "You explain a Python codebase (life-graph) to its owner, who reads code but does not write it. "
    "Answer ONLY from the facts given. If the facts do not say, write 'Not in the facts I have' and say "
    "which file or function to read next. Plain words, at most 8 short sentences. Name the files you rely on. "
    "Give only the final answer."
)


def world() -> dict:
    m = DATA.stat().st_mtime
    if _cache["mtime"] != m:
        t = DATA.read_text()
        with _reload:
            _cache["w"] = json.loads(t[t.index("{") : t.rindex("}") + 1])
            _cache["mtime"] = m
    return _cache["w"]


def excerpt(b: dict, n: int) -> str:
    rel = b["path"]
    p = (ROOT / rel).resolve()
    # allowlist: only files under life_graph/ that the world data itself lists
    if not p.is_relative_to(ROOT / "life_graph") or not p.is_file() or p.suffix != ".py":
        return ""
    return "\n".join(p.read_text(errors="replace").splitlines()[:n])


def facts(b: dict, w: dict, code_lines: int, with_neighbours: bool) -> str:
    def names(items: list) -> str:
        return ", ".join(x[0] for x in items[:20]) or "none"

    out = [
        f"FILE: {b['path']} ({b['loc']} lines, folder '{b['d']}')",
        f"PURPOSE (docstring): {b['doc'] or 'none'}",
        f"API ROUTES: {', '.join(b['routes'][:8]) or 'none'}",
        f"FUNCTIONS/CLASSES: {', '.join(d[0] for d in b['defs']) or 'none'}",
        f"DB TABLES defined here: {', '.join(b['own_tables']) or 'none'}; via imported models: {', '.join(b['tables']) or 'none'}",
        f"USES (imports): {names(b['calls'])}",
        f"USED BY: {names(b['calledby'])}",
    ]
    if b.get("folded"):
        out.append("FILES GROUPED IN THIS BLOCK: " + ", ".join(b["folded"][:60]))
    if with_neighbours:
        for tag, lst in (("USED BY", b["calledby"]), ("USES", b["calls"])):
            for _, nb in lst[:6]:
                o = w["buildings"][nb]
                out.append(f"  [{tag}] {o['path']}: {o['doc'] or 'no docstring'}")
    if code_lines:
        ex = excerpt(b, code_lines)
        if ex:
            out.append(f"FIRST {code_lines} LINES OF THE FILE:\n{ex}")
    return "\n".join(out)


def _stem(t: str) -> str:
    for suf in ("ations", "ation", "ings", "ing", "ies", "es", "ed", "s"):
        if t.endswith(suf) and len(t) - len(suf) >= 4:
            return t[: -len(suf)]
    return t


FILLER = STOP | set(
    [
        "file",
        "files",
        "where",
        "which",
        "what",
        "does",
        "used",
        "find",
        "found",
        "takes",
        "take",
        "system",
        "new",
        "job",
        "runs",
        "run",
        "use",
        "make",
        "makes",
    ]
)
NOISY = re.compile(r"benchmark|eval|fixture|mock")


def retrieve(q: str, w: dict, k: int = 7) -> list[dict]:
    """Stemmed keyword ranking: file name 4, docstring 2, function names 1.5, grouped file names 0.5.

    Measured on 12 find-the-file questions: 8/12 with the right file in the top 5, against 5/12 for plain
    substring matching. An embedding hybrid (bge-m3) also scored 8/12, so it was not adopted.
    """
    toks = [
        _stem(t) for t in re.findall(r"[a-z_0-9]+", q.lower()) if len(t) > 2 and t not in FILLER
    ]
    scored = []
    for b in w["buildings"]:
        name = b["mod"].lower().replace("life_graph.", "").replace("_", " ").replace(".", " ")
        doc = (b["doc"] or "").lower()
        defs = " ".join(d[0].lower().replace("_", " ") for d in b["defs"])
        fold = " ".join(b.get("folded", [])).lower()
        s = sum(
            4 * (t in name) + 2 * (t in doc) + 1.5 * (t in defs) + 0.5 * (t in fold) for t in toks
        )
        if s and NOISY.search(b["mod"]):
            s *= 0.5  # a benchmark about X is rarely the answer to "where is X done"
        if s:
            scored.append((s, b["loc"], b))
    scored.sort(key=lambda x: (-x[0], -x[1]))
    return [b for _, _, b in scored[:k]]


def build_context(q: str, bid: int | None, w: dict) -> tuple[str, list[dict]]:
    if bid is not None and 0 <= bid < len(w["buildings"]):
        b = w["buildings"][bid]
        return facts(b, w, 90, True), [b]
    hits = retrieve(q, w)
    parts = [
        "OVERVIEW: districts (folder: lines): "
        + ", ".join(f"{d['id']}: {d['loc']}" for d in w["districts"])
    ]
    for i, b in enumerate(hits):
        parts.append(f"--- candidate {i + 1} ---\n" + facts(b, w, 50 if i == 0 else 0, i == 0))
    if not hits:
        parts.append("(no file matched the question words)")
    return "\n\n".join(parts), hits


def ask_llm(question: str, context: str) -> str:
    body = {
        "model": MODEL,
        "stream": False,
        "temperature": 0.1,
        "max_tokens": 700,
        "chat_template_kwargs": {"enable_thinking": False},
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"FACTS:\n{context}\n\nQUESTION: {question}"},
        ],
    }
    req = urllib.request.Request(
        LLM_URL, json.dumps(body).encode(), {"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=90) as r:  # noqa: S310 - loopback only
        text = (json.load(r)["choices"][0]["message"].get("content") or "").strip()
    return re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()


class Handler(SimpleHTTPRequestHandler):
    timeout = 10  # per-connection socket timeout: no slow-client thread pile-up

    def log_message(self, fmt, *a):  # status + timing only; never the question text
        if self.path == "/ask":
            print(f"ask {self.log_date_time_string()} {a[1] if len(a) > 1 else ''}", flush=True)

    def _json(self, code: int, obj: dict) -> None:
        raw = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):  # noqa: N802
        if self.path != "/ask":
            return self._json(404, {"error": "not found"})
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if n <= 0 or n > 4000:
                return self._json(400, {"error": "question too long or empty"})
            req = json.loads(self.rfile.read(n))
            if not isinstance(req, dict) or not isinstance(req.get("question"), str):
                return self._json(400, {"error": "bad request"})
            q = req["question"].strip()[:800]
            raw_bid = req.get("bid")
            bid = raw_bid if (type(raw_bid) is int) else None  # bool is not a house id
            if not q:
                return self._json(400, {"error": "empty question"})
        except (ValueError, TypeError, OSError):
            return self._json(400, {"error": "bad request"})
        try:
            w = world()
            ctx, used = build_context(q, bid, w)
        except Exception:  # noqa: BLE001 - e.g. data.js being regenerated right now
            return self._json(500, {"error": "world data not ready, try again"})
        if not _lock.acquire(timeout=60):
            return self._json(503, {"error": "busy, try again"})
        try:
            t = time.time()
            ans = ask_llm(q, ctx)
            ms = int((time.time() - t) * 1000)
        except Exception as e:  # noqa: BLE001
            return self._json(502, {"error": f"local model not reachable ({type(e).__name__})"})
        finally:
            _lock.release()
        refs = [[b["name"], b["id"]] for b in used]
        for b in used[:1]:  # neighbours used as context are also valid sources
            if bid is not None:
                refs += [[x[0], x[1]] for x in (b["calledby"][:6] + b["calls"][:6])]
        self._json(200, {"answer": ans, "model": MODEL, "ms": ms, "sources": refs[:12]})


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8497)
    a = ap.parse_args()
    if a.host in ("0.0.0.0", "::"):
        raise SystemExit("refusing to bind all interfaces; use loopback or the tailnet IP")
    srv = ThreadingHTTPServer((a.host, a.port), partial(Handler, directory=str(WEB.parent)))
    print(f"world on http://{a.host}:{a.port}/v1/index.html  (model {MODEL} @ loopback)")
    srv.serve_forever()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Serve the Life Graph world and answer questions about the code with the local qwen4 model.

Read-only and local: serves docs/world/v1/, and POST /ask builds a context from the generated
world data plus an excerpt of the real file, then asks qwen4 on loopback (no key, no internet).

    python3 scripts/world_server.py --host 100.104.207.76 --port 8497
"""

from __future__ import annotations

import argparse
import json
import os
import re
import threading
import time
import urllib.parse
import urllib.request
import uuid
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "docs" / "world" / "v1"
DATA = WEB / "data.js"
LLM_URL = "http://127.0.0.1:11435/v1/chat/completions"
MODEL = "qwen4"
SPEACHES_URL = os.environ.get("LIFE_GRAPH_STT_BASE_URL", "http://127.0.0.1:8010").rstrip("/")
STT_MODEL = os.environ.get("LIFE_GRAPH_STT_MODEL", "deepdml/faster-whisper-large-v3-turbo-ct2")
TTS_MODEL = os.environ.get("LIFE_GRAPH_TTS_MODEL", "speaches-ai/Kokoro-82M-v1.0-ONNX")
TTS_VOICE = os.environ.get("LIFE_GRAPH_TTS_VOICE", "af_heart")
MAX_AUDIO_BYTES = 8 * 1024 * 1024
MAX_TTS_RESPONSE_BYTES = 10 * 1024 * 1024
ALLOWED_AUDIO_CT = (
    "audio/webm",
    "audio/ogg",
    "audio/wav",
    "audio/x-wav",
    "audio/mpeg",
    "audio/mp4",
)
_voice_lock = threading.Lock()
_tts_lock = threading.Lock()
TTS_TIMEOUT = 120  # Kokoro's first reply after speaches starts takes about a minute
WARM_EVERY = 600  # when warm it costs ~0.1 s, so a restarted speaches is soon noticed
_warmed_at = float("-inf")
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


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url, code, "redirects disabled", headers, fp)


_LOCAL_OPENER = urllib.request.build_opener(_NoRedirect)


def _is_loopback_url(url: str) -> bool:
    p = urllib.parse.urlparse(url)
    return (
        p.scheme == "http"
        and p.hostname in ("127.0.0.1", "localhost", "::1")
        and p.username is None
        and p.password is None
    )


def speaches_healthy() -> bool:
    if not _is_loopback_url(SPEACHES_URL):
        return False
    try:
        with _LOCAL_OPENER.open(f"{SPEACHES_URL}/health", timeout=0.8) as r:  # noqa: S310
            return r.status == 200
    except Exception:  # noqa: BLE001
        return False


def clean_for_speech(text: str) -> str:
    t = re.sub(r"`([^`]+)`", r"\1", text)
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", t)
    t = re.sub(r"[#*_~]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()[:2000]


def warm_tts() -> None:
    """Load Kokoro before anyone waits for it. Does nothing if it spoke recently or is busy."""
    global _warmed_at
    if time.monotonic() - _warmed_at < WARM_EVERY or not _tts_lock.acquire(blocking=False):
        return
    try:
        synthesize_speech("Ready.")
        _warmed_at = time.monotonic()
    except Exception:  # noqa: BLE001 - a real request will report the problem
        pass
    finally:
        _tts_lock.release()


def _audio_ext(content_type: str) -> str:
    if "ogg" in content_type:
        return "ogg"
    if "wav" in content_type:
        return "wav"
    if "mpeg" in content_type:
        return "mp3"
    if "mp4" in content_type:
        return "m4a"
    return "webm"


def _build_transcribe_multipart(audio_bytes: bytes, content_type: str, boundary: str) -> bytes:
    ext = _audio_ext(content_type)
    return (
        (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="file"; filename="clip.{ext}"\r\n'
            f"Content-Type: {content_type}\r\n\r\n"
        ).encode()
        + audio_bytes
        + (
            f"\r\n--{boundary}\r\n"
            f'Content-Disposition: form-data; name="model"\r\n\r\n'
            f"{STT_MODEL}\r\n"
            f"--{boundary}--\r\n"
        ).encode()
    )


def transcribe_audio(audio_bytes: bytes, content_type: str) -> str:
    if not _is_loopback_url(SPEACHES_URL):
        raise RuntimeError("speaches URL must be loopback")
    boundary = f"----lgworld{uuid.uuid4().hex}"
    body = _build_transcribe_multipart(audio_bytes, content_type, boundary)
    req = urllib.request.Request(
        f"{SPEACHES_URL}/v1/audio/transcriptions",
        body,
        {"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with _LOCAL_OPENER.open(req, timeout=60) as r:  # noqa: S310 - loopback only
        return (json.load(r).get("text") or "").strip()


def synthesize_speech(text: str) -> bytes:
    if not _is_loopback_url(SPEACHES_URL):
        raise RuntimeError("speaches URL must be loopback")
    payload = json.dumps(
        {
            "model": TTS_MODEL,
            "voice": TTS_VOICE,
            "input": clean_for_speech(text),
            "response_format": "mp3",
        }
    ).encode()
    req = urllib.request.Request(
        f"{SPEACHES_URL}/v1/audio/speech",
        payload,
        {"Content-Type": "application/json"},
    )
    with _LOCAL_OPENER.open(req, timeout=TTS_TIMEOUT) as r:  # noqa: S310 - loopback only
        data = r.read(MAX_TTS_RESPONSE_BYTES + 1)
        if len(data) > MAX_TTS_RESPONSE_BYTES:
            raise RuntimeError("TTS response exceeded size limit")
        return data


class Handler(SimpleHTTPRequestHandler):
    timeout = 10  # per-connection socket timeout: no slow-client thread pile-up

    def log_message(self, fmt, *a):  # status + timing only; never the question or transcript text
        if self.path in ("/ask", "/voice/transcribe", "/voice/speak"):
            print(
                f"{self.path.lstrip('/')} {self.log_date_time_string()} {a[1] if len(a) > 1 else ''}",
                flush=True,
            )

    def _json(self, code: int, obj: dict) -> None:
        raw = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):  # noqa: N802
        if self.path == "/voice/status":
            ok = speaches_healthy()
            if ok:
                threading.Thread(target=warm_tts, daemon=True).start()
            return self._json(
                200,
                {
                    "speaches": ok,
                    "stt": ok,
                    "tts": ok,
                    "stt_model": STT_MODEL,
                    "tts_model": TTS_MODEL,
                    "tts_voice": TTS_VOICE,
                },
            )
        return super().do_GET()

    def _handle_transcribe(self) -> None:
        try:
            n = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return self._json(400, {"error": "bad content length"})
        if n <= 0 or n > MAX_AUDIO_BYTES:
            return self._json(400, {"error": "audio empty or exceeds 8 MB limit"})
        raw_ct = (self.headers.get("Content-Type") or "audio/webm").split(";")[0].strip().lower()
        if raw_ct not in ALLOWED_AUDIO_CT:
            return self._json(415, {"error": f"unsupported audio type ({raw_ct[:64]})"})
        try:
            audio = self.rfile.read(n)
        except OSError:
            return self._json(400, {"error": "failed to read audio body"})
        if len(audio) != n:
            return self._json(400, {"error": "truncated audio upload"})
        if not _voice_lock.acquire(timeout=30):
            return self._json(503, {"error": "busy, try again"})
        try:
            t = time.time()
            text = transcribe_audio(audio, raw_ct)
            ms = int((time.time() - t) * 1000)
        except Exception as e:  # noqa: BLE001
            return self._json(
                502, {"error": f"local speech server not reachable ({type(e).__name__})"}
            )
        finally:
            _voice_lock.release()
        self._json(200, {"text": text, "engine": "speaches", "ms": ms})

    def _handle_speak(self) -> None:
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if n <= 0 or n > 16000:  # 2000 characters, whatever the script
                return self._json(400, {"error": "text empty or too long"})
            req = json.loads(self.rfile.read(n))
            if not isinstance(req, dict) or not isinstance(req.get("text"), str):
                return self._json(400, {"error": "bad request"})
            text = clean_for_speech(req["text"])
            if not text:
                return self._json(400, {"error": "empty text"})
        except (ValueError, TypeError, OSError):
            return self._json(400, {"error": "bad request"})
        if not _tts_lock.acquire(timeout=TTS_TIMEOUT):
            return self._json(503, {"error": "busy, try again"})
        try:
            audio = synthesize_speech(text)
        except Exception as e:  # noqa: BLE001
            return self._json(
                502, {"error": f"local speech server not reachable ({type(e).__name__})"}
            )
        finally:
            _tts_lock.release()
        try:
            self.send_response(200)
            self.send_header("Content-Type", "audio/mpeg")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Length", str(len(audio)))
            self.end_headers()
            self.wfile.write(audio)
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass

    def do_POST(self):  # noqa: N802
        if self.path == "/voice/transcribe":
            return self._handle_transcribe()
        if self.path == "/voice/speak":
            return self._handle_speak()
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

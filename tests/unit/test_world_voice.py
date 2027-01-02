"""Contract tests for World v2 voice endpoints in scripts/world_server.py."""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import threading
import urllib.error
import urllib.request
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"


def _load_world_server():
    spec = importlib.util.spec_from_file_location(
        "world_server_voice_test", SCRIPTS / "world_server.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture()
def server_url():
    mod = _load_world_server()
    srv = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(mod.Handler, directory=str(ROOT / "docs" / "world"))
    )
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        yield f"http://127.0.0.1:{port}", mod
    finally:
        srv.shutdown()
        srv.server_close()


def test_clean_for_speech_strips_markdown():
    mod = _load_world_server()
    out = mod.clean_for_speech("**Hello** from `approvals.py` ### test")
    assert out == "Hello from approvals.py test"


@pytest.mark.parametrize(
    "url,expected",
    [
        ("http://127.0.0.1:8010", True),
        ("http://localhost:8010", True),
        ("http://[::1]:8010", True),
        ("http://example.com:8010", False),
        ("http://127.0.0.1:8010@evil.com", False),
        ("http://localhost:8010@evil.com", False),
        ("http://127.0.0.1.evil.com:8010", False),
        ("https://127.0.0.1:8010", False),
        ("file:///etc/passwd", False),
    ],
)
def test_loopback_guard_blocks_ssrf(url, expected):
    mod = _load_world_server()
    assert mod._is_loopback_url(url) is expected
    if not expected:
        with mock.patch.object(mod, "SPEACHES_URL", url):
            assert mod.speaches_healthy() is False
            with pytest.raises(RuntimeError, match="loopback"):
                mod.transcribe_audio(b"1234", "audio/webm")
            with pytest.raises(RuntimeError, match="loopback"):
                mod.synthesize_speech("hello")


def test_multipart_builder_extension_mapping():
    mod = _load_world_server()
    for ct, ext in [
        ("audio/webm", "webm"),
        ("audio/ogg", "ogg"),
        ("audio/wav", "wav"),
        ("audio/mpeg", "mp3"),
        ("audio/mp4", "m4a"),
    ]:
        body = mod._build_transcribe_multipart(b"DATA", ct, "B123")
        assert f'filename="clip.{ext}"'.encode() in body
        assert b"DATA" in body
        assert mod.STT_MODEL.encode() in body


def test_voice_status_endpoint_healthy_and_unhealthy(server_url):
    base, mod = server_url
    for healthy in (False, True):
        with (
            mock.patch.object(mod, "speaches_healthy", return_value=healthy),
            mock.patch.object(mod, "warm_tts"),
            urllib.request.urlopen(f"{base}/voice/status", timeout=5) as r,
        ):
            assert r.status == 200
            data = json.load(r)
            assert data["speaches"] is healthy
            assert data["stt"] is healthy
            assert data["tts"] is healthy


def test_voice_transcribe_validation_and_success(server_url, capsys):
    base, mod = server_url
    # Rejects unsupported content type
    req_bad = urllib.request.Request(
        f"{base}/voice/transcribe",
        data=b"hello",
        headers={"Content-Type": "text/plain"},
        method="POST",
    )
    with pytest.raises(urllib.error.HTTPError) as exc_info:
        urllib.request.urlopen(req_bad, timeout=5)
    assert exc_info.value.code == 415

    # Rejects empty body
    req_empty = urllib.request.Request(
        f"{base}/voice/transcribe",
        data=b"",
        headers={"Content-Type": "audio/webm"},
        method="POST",
    )
    with pytest.raises(urllib.error.HTTPError) as exc_info:
        urllib.request.urlopen(req_empty, timeout=5)
    assert exc_info.value.code == 400

    # Accepts parameterized Content-Type and never logs transcript text
    secret_phrase = "SUPER_SECRET_TRANSCRIPT_PHRASE_991"
    with mock.patch.object(mod, "transcribe_audio", return_value=secret_phrase):
        req_ok = urllib.request.Request(
            f"{base}/voice/transcribe",
            data=b"RIFFfakewebmdata",
            headers={"Content-Type": "audio/webm;codecs=opus"},
            method="POST",
        )
        with urllib.request.urlopen(req_ok, timeout=5) as r:
            assert r.status == 200
            data = json.load(r)
            assert data["text"] == secret_phrase
            assert data["engine"] == "speaches"
    captured = capsys.readouterr()
    assert secret_phrase not in captured.out
    assert secret_phrase not in captured.err

    # Returns 502 when speaches unreachable
    with mock.patch.object(mod, "transcribe_audio", side_effect=OSError("connection refused")):
        req_err = urllib.request.Request(
            f"{base}/voice/transcribe",
            data=b"RIFFfakewebmdata",
            headers={"Content-Type": "audio/webm"},
            method="POST",
        )
        with pytest.raises(urllib.error.HTTPError) as exc_info:
            urllib.request.urlopen(req_err, timeout=5)
        assert exc_info.value.code == 502


def test_voice_speak_validation_headers_and_privacy(server_url, capsys):
    base, mod = server_url
    # Rejects empty text, malformed JSON, non-string text
    for body in (
        json.dumps({"text": "   "}).encode(),
        b"{not json",
        json.dumps({"text": 123}).encode(),
    ):
        req = urllib.request.Request(
            f"{base}/voice/speak",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with pytest.raises(urllib.error.HTTPError) as exc_info:
            urllib.request.urlopen(req, timeout=5)
        assert exc_info.value.code == 400

    # Mocked Kokoro TTS returns audio/mpeg with Cache-Control: no-store and never logs spoken text
    secret_spoken = "PRIVATE_OWNER_SPOKEN_ANSWER_774"
    with mock.patch.object(mod, "synthesize_speech", return_value=b"ID3fakemp3bytes"):
        req_ok = urllib.request.Request(
            f"{base}/voice/speak",
            data=json.dumps({"text": secret_spoken}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req_ok, timeout=5) as r:
            assert r.status == 200
            assert r.headers.get("Content-Type") == "audio/mpeg"
            assert r.headers.get("Cache-Control") == "no-store"
            assert r.headers.get("X-Content-Type-Options") == "nosniff"
            assert r.read() == b"ID3fakemp3bytes"
    captured = capsys.readouterr()
    assert secret_spoken not in captured.out
    assert secret_spoken not in captured.err

    # Returns 502 when speaches unreachable
    with mock.patch.object(mod, "synthesize_speech", side_effect=OSError("down")):
        req_err = urllib.request.Request(
            f"{base}/voice/speak",
            data=json.dumps({"text": "hello"}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with pytest.raises(urllib.error.HTTPError) as exc_info:
            urllib.request.urlopen(req_err, timeout=5)
        assert exc_info.value.code == 502


def test_v2_voice_assets_and_js_syntax():
    v2 = ROOT / "docs" / "world" / "v2"
    voice_js = v2 / "voice.js"
    assert voice_js.is_file()
    html = (v2 / "index.html").read_text(encoding="utf-8")
    assert 'id="askm"' in html
    assert 'id="askv"' in html
    assert 'id="vstat"' in html
    main_js = (v2 / "main.js").read_text(encoding="utf-8")
    assert "voice.js" in main_js
    assert "initVoice" in main_js
    if shutil.which("node"):
        proc = subprocess.run(
            ["node", "--check", str(voice_js)], capture_output=True, text=True, check=False
        )
        assert proc.returncode == 0, proc.stderr


def test_speak_accepts_a_full_length_tamil_answer(server_url):
    base, mod = server_url
    with mock.patch.object(mod, "synthesize_speech", return_value=b"ID3") as synth:
        req = urllib.request.Request(
            f"{base}/voice/speak",
            data=json.dumps({"text": "அ" * 2000}, ensure_ascii=False).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as r:
            assert r.status == 200
    assert len(synth.call_args.args[0]) == 2000


def test_voice_never_uses_cloud_speech():
    """CHARTER invariant 7: voice audio and answers stay on the machine."""
    js = (ROOT / "docs" / "world" / "v2" / "voice.js").read_text(encoding="utf-8")
    assert "window.SpeechRecognition" not in js
    assert "webkitSpeechRecognition" not in js
    assert "localService" in js


def test_voice_tour_passes_the_tour_id():
    """startTour looks a tour up by id; an index silently does nothing."""
    main_js = (ROOT / "docs" / "world" / "v2" / "main.js").read_text(encoding="utf-8")
    assert "startTour: (id) => startTour(id)" in main_js


@pytest.mark.skipif(not shutil.which("node"), reason="needs node")
def test_voice_commands_parse():
    cases = {
        "Walk mode.": {"type": "mode", "mode": "walk"},
        "start tour store": {"type": "tour", "id": "store"},
        "Go to approvals": {"type": "find", "query": "approvals"},
        "stop": {"type": "stop_speak"},
        "show how recall works": None,
        "what does the kernel do?": None,
        "": None,
    }
    url = (ROOT / "docs" / "world" / "v2" / "voice.js").as_uri()
    script = (
        f"import {{ parseVoiceCommand as p }} from {json.dumps(url)};"
        f"console.log(JSON.stringify({json.dumps(list(cases))}.map(p)));"
    )
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", script], capture_output=True, text=True, check=False
    )
    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout) == list(cases.values())


def test_warm_up_runs_once_and_retries_after_a_failure():
    mod = _load_world_server()
    with mock.patch.object(mod, "synthesize_speech", side_effect=OSError("down")) as synth:
        mod.warm_tts()
        mod.warm_tts()
        assert synth.call_count == 2  # a failure is not remembered as warm
    with mock.patch.object(mod, "synthesize_speech", return_value=b"ID3") as synth:
        mod.warm_tts()
        mod.warm_tts()
        assert synth.call_count == 1
    assert not mod._tts_lock.locked()


def test_relay_answers_only_to_its_own_host_names():
    spec = importlib.util.spec_from_file_location("world_relay_hosts", SCRIPTS / "world_relay.py")
    relay = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(relay)
    handler = relay.make_handler("http://page", "relay:8498", "world.example:8496")
    srv = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    def status(**headers):
        url = f"http://127.0.0.1:{srv.server_address[1]}/status"
        try:
            with urllib.request.urlopen(
                urllib.request.Request(url, headers=headers), timeout=5
            ) as r:
                return r.status
        except urllib.error.HTTPError as e:
            return e.code

    try:
        assert status(Host="relay:8498") == 200
        assert status(Host="world.example:8496") == 200
        assert status(Host="evil.example") == 421
        assert status(Host="world.example:8496", Origin="http://evil.example") == 403
    finally:
        srv.shutdown()
        srv.server_close()

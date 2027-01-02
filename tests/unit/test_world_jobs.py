"""The world relay's /jobs: one coding job as steps, with nothing of its content but the title."""

from __future__ import annotations

import importlib.util
import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ORIGIN = "http://world.test"
JOB = "c0ac4aee-bbb5-49d3-a61f-bb6997b086b8"
SECRET = "SECRET-TEXT"


@pytest.fixture
def relay():
    path = Path(__file__).resolve().parents[2] / "scripts" / "world_relay.py"
    spec = importlib.util.spec_from_file_location("world_relay_jobs", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _events(*pairs: tuple[str, str]) -> list[dict]:
    return [
        {
            "seq": n,
            "kind": kind,
            "content": content,
            "data": {"note": SECRET},
            "at": f"2026-12-29T10:00:{n:02d}+00:00",
        }
        for n, (kind, content) in enumerate(pairs, 1)
    ]


def _task(**over) -> dict:
    return {
        "id": JOB,
        "title": "Add a page",
        "project_name": "sdlc-check",
        "status": "completed",
        "stage": "needs_review",
        "started_at": "2026-12-29T10:00:00+00:00",
        "instructions": SECRET,
        "error": SECRET,
        "approvals": [],
        **over,
    }


RUN = (
    ("status", "running"),
    ("stage", "prepared"),
    ("driver", "driver claude_code"),
    ("stage", "budget_checked"),
    ("agent_start", f"agent started {SECRET}"),
    ("tool_call", SECRET),
    ("text", SECRET),
    ("stage", "driver_executed"),
    ("stage", "worktree_verified"),
    ("stage", "files_checked"),
)
FAILED = (("verify", "tests_pass: failed " + SECRET), ("verify", "lint_clean_diff: passed"))
PASSED = (("verify", "tests_pass: passed"), ("verify", "lint_clean_diff: passed"))
AGAIN = (
    ("escalation", SECRET),
    ("stage", "driver_executed"),
    ("stage", "files_checked"),
)


def _kinds(got: dict) -> list[str]:
    return [s["k"] for s in got["steps"]]


def test_a_failed_inspection_goes_back_and_then_passes(relay):
    got = relay.job_steps(_task(stage="merged"), _events(*RUN, *FAILED, *AGAIN, *PASSED))
    assert _kinds(got) == ["start", "make", "check", "make", "check", "end"]
    first, second = (s for s in got["steps"] if s["k"] == "check")
    assert (first["passed"], first["total"], first["failed"]) == (1, 2, ["tests_pass"])
    assert (second["passed"], second["total"], second["failed"]) == (2, 2, [])
    assert got["steps"][1]["driver"] == "claude_code"
    assert got["steps"][-1]["how"] == "merged"
    assert SECRET not in json.dumps(got)


def test_an_open_question_waits_and_an_answer_says_who_gave_it(relay):
    asked = {"id": "a1", "kind": "driver_pr", "status": "pending", "title": SECRET}
    got = relay.job_steps(
        _task(approvals=[asked]), _events(*RUN, *PASSED), {"a1": "2026-12-29T10:05:00+00:00"}
    )
    assert got["state"] == "waiting"
    assert got["steps"][-1] == {
        "k": "wait",
        "at": "2026-12-29T10:05:00+00:00",
        "what": "driver_pr",
    }

    def answered(by: str, status: str = "approved") -> list[dict]:
        a = {**asked, "status": status, "resolved_by": by, "resolved_at": "2026-12-29T10:06:00"}
        steps = relay.job_steps(_task(approvals=[a]), _events(*RUN, *PASSED))["steps"]
        return [s for s in steps if s["k"] == "answer"]

    assert [(s["by"], s["yes"]) for s in answered("auto: trusted driver")] == [("rule", True)]
    assert [(s["by"], s["yes"]) for s in answered("owner", "rejected")] == [("you", False)]
    assert answered("system: continued") == []  # replaced by a newer question


def test_repeated_clash_notices_are_one_clash(relay):
    watch = (
        ("pr_watch", "the change clashes with newer code"),
        ("pr_watch", "clash: trying again"),
    )
    got = relay.job_steps(_task(stage="awaiting_pr"), _events(*RUN, *PASSED, *watch))
    assert _kinds(got) == ["start", "make", "check", "clash"]
    assert got["state"] == "open"


@pytest.mark.parametrize(
    ("stage", "how"), [("no_changes", "report"), ("parked", "parked"), ("pr_rejected", "closed")]
)
def test_a_job_without_changes_shows_no_inspection_and_ends_last(relay, stage, how):
    task = _task(stage=stage, completed_at="2026-12-29T10:00:02+00:00")
    got = relay.job_steps(task, _events(*RUN))
    assert _kinds(got) == ["start", "make", "end"]
    assert got["steps"][-1]["how"] == how
    assert got["steps"][-1]["at"] >= got["steps"][1]["done"]


def test_a_running_job_shows_the_inspection_under_way_and_no_end(relay):
    got = relay.job_steps(_task(status="running", stage=None), _events(*RUN))
    assert got["state"] == "running"
    assert _kinds(got) == ["start", "make", "check"]
    assert got["steps"][-1]["total"] == 0


def test_a_long_title_is_cut_and_only_its_first_line_is_used(relay):
    line = relay.job_line(_task(title="word " * 60 + "\n" + SECRET))
    assert len(line["title"]) <= relay.TITLE_CHARS
    assert SECRET not in line["title"]


class _Api(BaseHTTPRequestHandler):
    """Just enough of life-graph's API."""

    down = False
    asked: list[tuple[str, str | None]] = []

    def log_message(self, *a):  # quiet
        pass

    def do_GET(self):  # noqa: N802
        self.asked.append((self.path, self.headers.get("X-Tenant-ID")))
        task = _task(approvals=[{"id": "a1", "kind": "driver_pr", "status": "pending"}])
        ask = {"id": "a1", "kind": "driver_pr", "created_at": "2026-12-29T10:05:00+00:00"}
        other = {"id": "a2", "kind": "tool", "title": SECRET, "created_at": "2026-12-29T09:00:00"}
        tasks = "/api/v1/kernel/drivers/tasks"
        data = None
        if self.path.startswith("/api/v1/approvals"):
            data = [{**ask, "payload": {"task_id": JOB, "diff": SECRET}}, other]
        elif self.path.startswith(f"{tasks}?"):
            data = [task]
        elif self.path == f"{tasks}/{JOB}":
            data = task
        elif self.path.startswith(f"{tasks}/{JOB}/events"):
            data = {"events": _events(*RUN, *PASSED), "next_after": 99}
        code = 500 if self.down else 200 if data is not None else 404
        body = json.dumps({"data": data}).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


@pytest.fixture
def served(relay):
    _Api.down, _Api.asked = False, []
    api = ThreadingHTTPServer(("127.0.0.1", 0), _Api)
    front = ThreadingHTTPServer(("127.0.0.1", 0), BaseHTTPRequestHandler)
    host = f"127.0.0.1:{front.server_port}"
    front.RequestHandlerClass = relay.make_handler(ORIGIN, host)
    for s in (api, front):
        threading.Thread(target=s.serve_forever, daemon=True).start()
    relay.jobs = relay.Jobs(f"http://127.0.0.1:{api.server_port}", "k", "raja")

    def get(path: str, **headers) -> tuple[int, str]:
        req = urllib.request.Request(f"http://{host}{path}", headers={"Origin": ORIGIN, **headers})
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                return r.status, r.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()

    yield get
    for s in (api, front):
        s.shutdown()
        s.server_close()


def test_the_list_names_jobs_and_keeps_other_questions_nameless(served):
    code, body = served("/jobs")
    assert code == 200 and SECRET not in body
    got = json.loads(body)
    assert [(j["id"], j["title"], j["state"]) for j in got["jobs"]] == [
        (JOB, "Add a page", "waiting")
    ]
    assert got["waiting"] == [
        {
            "kind": "driver_pr",
            "at": "2026-12-29T10:05:00+00:00",
            "job": JOB,
            "title": "Add a page",
        },
        {"kind": "tool", "at": "2026-12-29T09:00:00"},
    ]
    before = len(_Api.asked)
    assert served("/jobs") == (code, body)
    assert len(_Api.asked) == before  # asked again at once: answered without a new read
    assert {tenant for _, tenant in _Api.asked} == {"raja"}


def test_one_job_is_told_in_steps_without_its_content(served):
    code, body = served(f"/jobs/{JOB}")
    assert code == 200 and SECRET not in body
    assert _kinds(json.loads(body)) == ["start", "make", "check", "wait"]


def test_bad_unknown_and_unreachable_are_told_apart(served):
    assert served("/jobs/../approvals")[0] == 400
    assert served("/jobs/00000000-0000-0000-0000-000000000000")[0] == 404
    _Api.down = True
    assert served("/jobs")[0] == 502


def test_only_our_own_page_may_ask(served):
    assert served("/jobs", Origin="http://elsewhere.test")[0] == 403
    assert served("/jobs", Host="elsewhere.test")[0] == 421
    assert _Api.asked == []

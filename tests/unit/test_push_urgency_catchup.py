"""Web Push urgency, TTL and catch-up (services/notifications/push_policy.py, webpush.py)."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import pytest
from fastapi import HTTPException

from life_graph.api import push as push_api
from life_graph.models.db import PushLogEntry, PushSubscription
from life_graph.services.notifications import approval_push
from life_graph.services.notifications.push_policy import policy
from life_graph.services.notifications.webpush import PushService


def test_policy_by_kind():
    assert (policy("approval").urgency, policy("approval").ttl_seconds) == ("high", 4 * 3600)
    assert (policy("report").urgency, policy("report").ttl_seconds) == ("normal", 24 * 3600)
    assert policy("info").urgency == "low"
    assert policy("whatever") == policy("info")
    assert policy(None) == policy("info")


class _Result:
    def __init__(self, value):
        self._v = value

    def scalar_one_or_none(self):
        if isinstance(self._v, list):
            return self._v[0] if self._v else None
        return self._v

    def scalars(self):
        return self

    def all(self):
        return self._v


class _Session:
    """Answers execute() calls from a script, in order."""

    def __init__(self, script):
        self.script = script

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False

    async def execute(self, _stmt):
        return _Result(self.script.pop(0) if self.script else [])

    async def commit(self):
        pass


def _sub():
    return PushSubscription(
        tenant_id="t1", endpoint="https://push.example/dev", p256dh="p", auth="secret-auth"
    )


async def test_send_to_tenant_sets_urgency_ttl_and_seq(monkeypatch):
    svc = PushService(lambda: _Session([[_sub()]]))

    async def record(*a, **k):
        return 42

    monkeypatch.setattr(svc, "record", record)
    with (
        patch("life_graph.services.notifications.webpush.settings") as s,
        patch("life_graph.services.notifications.webpush.webpush") as wp,
    ):
        s.vapid_private_key, s.vapid_subject = "k", "mailto:x@example.com"
        sent = await svc.send_to_tenant("t1", "Morning report", "3 things", "/", kind="report")
    assert sent == 1
    kwargs = wp.call_args.kwargs
    assert kwargs["ttl"] == 24 * 3600 and kwargs["headers"] == {"Urgency": "normal"}
    payload = json.loads(wp.call_args.args[1])
    assert payload["seq"] == 42 and payload["kind"] == "report"


async def test_default_kind_is_low_urgency(monkeypatch):
    svc = PushService(lambda: _Session([[_sub()]]))

    async def record(*a, **k):
        return None  # the log is best-effort: the push still goes out, without seq

    monkeypatch.setattr(svc, "record", record)
    with (
        patch("life_graph.services.notifications.webpush.settings") as s,
        patch("life_graph.services.notifications.webpush.webpush") as wp,
    ):
        s.vapid_private_key, s.vapid_subject = "k", "mailto:x@example.com"
        await svc.send_to_tenant("t1", "Notice", "body")
    assert wp.call_args.kwargs["headers"] == {"Urgency": "low"}
    assert "seq" not in json.loads(wp.call_args.args[1])


async def test_missed_needs_the_subscriptions_secret():
    svc = PushService(lambda: _Session([[_sub()]]))
    assert await svc.missed("t1", "https://push.example/dev", "wrong-auth", 0) is None
    svc = PushService(lambda: _Session([[]]))
    assert await svc.missed("t1", "https://push.example/other", "secret-auth", 0) is None


async def test_missed_returns_items_oldest_first():
    now = datetime.now(UTC)
    rows = [
        PushLogEntry(
            id=n,
            tenant_id="t1",
            kind="report",
            urgency="normal",
            title=f"T{n}",
            body="b",
            url="/",
            created_at=now - timedelta(minutes=10 - n),
            expires_at=now + timedelta(hours=1),
        )
        for n in (7, 6)  # the query returns newest first
    ]
    svc = PushService(lambda: _Session([[_sub()], [7], rows]))
    out = await svc.missed("t1", "https://push.example/dev", "secret-auth", 5)
    assert out["latest"] == 7
    assert [i["seq"] for i in out["items"]] == [6, 7]
    assert set(out["items"][0]) == {"seq", "kind", "title", "body", "url", "at"}


async def test_a_new_device_gets_only_the_cursor():
    svc = PushService(lambda: _Session([[_sub()], [12]]))
    out = await svc.missed("t1", "https://push.example/dev", "secret-auth", None)
    assert out == {"latest": 12, "items": []}


async def test_route_404_for_unknown_subscription(monkeypatch):
    class Svc:
        async def missed(self, *a):
            return None

    monkeypatch.setattr(push_api, "_service", lambda: Svc())
    body = push_api.MissedBody(endpoint="https://push.example/x", auth="12345678", since=3)
    with pytest.raises(HTTPException) as exc:
        await push_api.push_missed(body, tenant_id="t1")
    assert exc.value.status_code == 404


def test_approval_payload_carries_seq():
    payload = approval_push.build_payload(
        title="Approve?",
        body="b",
        approval_id="a1",
        task_id=None,
        diff_hash="h",
        tokens={"approve": "x", "reject": "y"},
        seq=9,
    )
    assert payload["seq"] == 9 and payload["kind"] == "approval"

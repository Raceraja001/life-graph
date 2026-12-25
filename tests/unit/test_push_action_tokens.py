"""One-tap Approve / Reject on approval pushes (race-app feature scan 2026-11-30, item 2).

Tokens are bound (tenant, approval, task, decision hash, decision), short-lived,
single-use and stored only as a hash; a tap on a changed diff is refused; Reject
never rejects from the lock screen; Approve decides as the owner.
"""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

from life_graph.services.notifications import action_tokens, approval_push, push_actions
from life_graph.services.notifications import decision_hash as dh
from life_graph.services.notifications.action_tokens import StaleDiffError, TokenRefusedError

NOW = datetime(2026, 11, 30, 2, 0, tzinfo=UTC)
TTL = timedelta(minutes=240)
APPROVAL = uuid.uuid4()
TASK = str(uuid.uuid4())
HASH = "a" * 64


class _Result:
    def __init__(self, value):
        self._value = value

    def scalar_one_or_none(self):
        return self._value


class FakeSession:
    """Just enough of AsyncSession: tokens by hash, approvals by id."""

    def __init__(self, db):
        self.db = db
        self.commits = 0
        self.rollbacks = 0

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    def add(self, row):
        if isinstance(row, action_tokens.PushActionToken):
            self.db["tokens"][row.token_hash] = row

    async def execute(self, stmt):
        # Only claim() selects: the token by its hash, then the device it was sent to.
        wanted = stmt.whereclause.right.value
        if stmt.whereclause.left.table.name == "push_subscriptions":
            return _Result(wanted if wanted in self.db.get("devices", ()) else None)
        return _Result(self.db["tokens"].get(wanted))

    async def get(self, _model, pk, **_kw):
        return self.db["approvals"].get(pk)

    async def commit(self):
        self.commits += 1

    async def rollback(self):
        self.rollbacks += 1


@pytest.fixture
def db():
    appr = SimpleNamespace(
        id=APPROVAL,
        tenant_id="t1",
        kind="driver_pr",
        title="Open PR: fix x",
        detail="d",
        status="pending",
        payload={"task_id": TASK},
    )
    return {"tokens": {}, "approvals": {APPROVAL: appr}}


def _factory(db):
    sessions: list[FakeSession] = []

    def make():
        s = FakeSession(db)
        sessions.append(s)
        return s

    make.sessions = sessions  # type: ignore[attr-defined]
    return make


def _mint(db, decision="approve", *, now=NOW, ttl=TTL, diff=HASH, task=TASK, device=None):
    s = FakeSession(db)
    return action_tokens.mint(
        s,
        tenant_id="t1",
        approval_id=APPROVAL,
        task_id=task,
        diff_hash=diff,
        decision=decision,
        now=now,
        ttl=ttl,
        subscription_id=device,
    )


# ── mint / check / claim ─────────────────────────────────────


def test_mint_stores_only_the_hash(db):
    raw = _mint(db)
    (row,) = db["tokens"].values()
    assert row.token_hash == action_tokens.hash_token(raw)
    assert raw not in {str(v) for v in vars(row).values()}
    assert (row.approval_id, row.task_id, row.diff_hash, row.decision) == (
        APPROVAL,
        TASK,
        HASH,
        "approve",
    )
    assert row.expires_at == NOW + TTL


def test_mint_refuses_an_unknown_decision(db):
    with pytest.raises(ValueError):
        _mint(db, decision="allow_session")


@pytest.mark.asyncio
async def test_claim_is_single_use(db):
    raw = _mint(db)
    s = FakeSession(db)
    row = await action_tokens.claim(s, raw, tenant_id="t1", action="approve", now=NOW)
    assert row.used_at == NOW
    with pytest.raises(TokenRefusedError) as exc:
        await action_tokens.claim(s, raw, tenant_id="t1", action="approve", now=NOW)
    assert exc.value.reason == "used"


@pytest.mark.asyncio
async def test_claim_is_refused_once_the_device_is_removed(db):
    device = uuid.uuid4()
    db["devices"] = {device}
    kept = _mint(db, device=device)
    later = _mint(db, device=device)
    s = FakeSession(db)
    row = await action_tokens.claim(s, kept, tenant_id="t1", action="approve", now=NOW)
    assert row.used_at == NOW
    db["devices"].clear()
    with pytest.raises(TokenRefusedError) as exc:
        await action_tokens.claim(s, later, tenant_id="t1", action="approve", now=NOW)
    assert exc.value.reason == "device_removed"
    assert db["tokens"][action_tokens.hash_token(later)].used_at is None


@pytest.mark.asyncio
async def test_claim_refuses_after_expiry(db):
    raw = _mint(db)
    with pytest.raises(TokenRefusedError) as exc:
        await action_tokens.claim(
            FakeSession(db), raw, tenant_id="t1", action="approve", now=NOW + TTL
        )
    assert exc.value.reason == "expired"


@pytest.mark.asyncio
async def test_claim_is_bound_to_its_decision(db):
    raw = _mint(db, decision="reject")
    with pytest.raises(TokenRefusedError) as exc:
        await action_tokens.claim(FakeSession(db), raw, tenant_id="t1", action="approve", now=NOW)
    assert exc.value.reason == "wrong_action"
    assert next(iter(db["tokens"].values())).used_at is None


@pytest.mark.asyncio
async def test_claim_is_bound_to_its_tenant(db):
    raw = _mint(db)
    with pytest.raises(TokenRefusedError) as exc:
        await action_tokens.claim(FakeSession(db), raw, tenant_id="t2", action="approve", now=NOW)
    assert exc.value.reason == "invalid"


@pytest.mark.asyncio
@pytest.mark.parametrize("raw", ["", "x" * 500, "not-a-token"])
async def test_claim_refuses_unknown_or_malformed_tokens(db, raw):
    with pytest.raises(TokenRefusedError) as exc:
        await action_tokens.claim(FakeSession(db), raw, tenant_id="t1", action="approve", now=NOW)
    assert exc.value.reason == "invalid"


def test_binding_checks_approval_task_and_hash(db):
    _mint(db)
    row = next(iter(db["tokens"].values()))
    appr = db["approvals"][APPROVAL]
    action_tokens.check_binding(row, appr, HASH)  # all match: no error
    with pytest.raises(StaleDiffError):
        action_tokens.check_binding(row, appr, "b" * 64)
    other_task = SimpleNamespace(**{**vars(appr), "payload": {"task_id": str(uuid.uuid4())}})
    with pytest.raises(TokenRefusedError):
        action_tokens.check_binding(row, other_task, HASH)
    other = SimpleNamespace(**{**vars(appr), "id": uuid.uuid4()})
    with pytest.raises(TokenRefusedError):
        action_tokens.check_binding(row, other, HASH)


# ── decision hash ────────────────────────────────────────────


@pytest.mark.asyncio
async def test_decision_hash_follows_the_diff(monkeypatch):
    diffs = {"v": "diff --git a/x b/x\n+one\n"}

    async def fake_diff(_repo, _base, _head):
        return diffs["v"]

    monkeypatch.setattr(dh, "landed_diff", fake_diff)
    appr = SimpleNamespace(
        kind="driver_pr",
        title="t",
        detail="d",
        payload={"repo_path": "/r", "base_commit": "a" * 40, "head_commit": "b" * 40},
    )
    first = await dh.decision_hash(appr)
    assert first == dh.diff_hash(diffs["v"])
    diffs["v"] += "+two\n"
    assert await dh.decision_hash(appr) != first


@pytest.mark.asyncio
async def test_decision_hash_fails_closed_when_git_cannot_read(monkeypatch):
    async def no_diff(*_a):
        return ""

    monkeypatch.setattr(dh, "landed_diff", no_diff)
    payload = {"repo_path": "/r", "base_commit": "a" * 40, "head_commit": "b" * 40}
    appr = SimpleNamespace(kind="driver_pr", title="t", detail="d", payload=payload)
    assert await dh.decision_hash(appr) == dh.content_hash("driver_pr", "t", "d", payload)


def test_content_hash_ignores_bookkeeping_but_not_content():
    base = dh.content_hash("k", "t", "d", {"cmd": "ls"})
    assert base == dh.content_hash("k", "t", "d", {"cmd": "ls", "execution": {"state": "x"}})
    assert base == dh.content_hash("k", "t", "d", {"cmd": "ls", "reject_requested": {}})
    assert base != dh.content_hash("k", "t", "d", {"cmd": "rm -rf"})


# ── the push payload ─────────────────────────────────────────


class _FakePush:
    def __init__(self):
        self.payloads: list[dict] = []
        self.kwargs: dict = {}

    async def send_each(self, tenant_id, payload_for, **kwargs):
        self.kwargs = kwargs
        for sub in (SimpleNamespace(id=uuid.uuid4()), SimpleNamespace(id=uuid.uuid4())):
            self.payloads.append(json.loads(await payload_for(sub)))
        return len(self.payloads)


@pytest.mark.asyncio
async def test_approval_push_payload_shape(db, monkeypatch):
    async def fixed_hash(_appr):
        return HASH

    monkeypatch.setattr(approval_push, "decision_hash", fixed_hash)
    push = _FakePush()
    sent = await approval_push.push_approval(
        push, _factory(db), "t1", str(APPROVAL), "Open PR: fix x", "body " * 100, now=NOW
    )
    assert sent == 2
    first, second = push.payloads
    assert set(first) == {
        "title",
        "body",
        "url",
        "kind",
        "approvalId",
        "taskId",
        "diffHash",
        "actions",
        "actionTokens",
    }
    assert first["kind"] == "approval"
    assert (first["approvalId"], first["taskId"], first["diffHash"]) == (str(APPROVAL), TASK, HASH)
    assert [a["action"] for a in first["actions"]] == ["approve", "reject"]
    assert len(first["body"]) <= 200
    # One token per button per device, all different, only hashes stored.
    tokens = [*first["actionTokens"].values(), *second["actionTokens"].values()]
    assert len(set(tokens)) == 4
    stored = {r.token_hash: r for r in db["tokens"].values()}
    assert set(stored) == {action_tokens.hash_token(t) for t in tokens}
    assert stored[action_tokens.hash_token(first["actionTokens"]["approve"])].decision == "approve"
    assert push.kwargs == {"ttl": int(TTL.total_seconds()), "urgency": "high"}


@pytest.mark.asyncio
async def test_no_buttons_for_a_resolved_approval(db):
    db["approvals"][APPROVAL].status = "approved"
    assert (
        await approval_push.push_approval(_FakePush(), _factory(db), "t1", str(APPROVAL), "t", "b")
        is None
    )


# ── redeeming a tap ──────────────────────────────────────────


@pytest.fixture
def resolve_calls(monkeypatch):
    calls: list[dict] = []

    class FakeService:
        def __init__(self, session):
            self.session = session

        async def resolve(self, tenant_id, approval_id, decision, **kw):
            calls.append({"tenant_id": tenant_id, "id": approval_id, "decision": decision, **kw})
            return {"id": approval_id, "kind": "driver_pr", "status": "approved", "title": "T"}

    async def emit(*_a, **_k):
        return None

    monkeypatch.setattr(push_actions, "ApprovalService", FakeService)
    monkeypatch.setattr(push_actions.event_bus, "emit", emit)
    return calls


def _hash_is(monkeypatch, value):
    async def current(_appr):
        return value

    monkeypatch.setattr(push_actions, "decision_hash", current)


@pytest.mark.asyncio
async def test_approve_tap_decides_as_owner_bound_to_the_hash(db, monkeypatch, resolve_calls):
    _hash_is(monkeypatch, HASH)
    raw = _mint(db)
    out = await push_actions.perform(_factory(db), "t1", raw, "approve", now=NOW)
    assert out["ok"] and out["decision"] == "approved"
    (call,) = resolve_calls
    assert call["decision"] == "approve"
    assert call["decided_by"] == "owner"
    assert call["expected_hash"] == HASH
    assert call["resolved_by"].startswith("push")
    # Spent: a second tap is refused.
    with pytest.raises(TokenRefusedError):
        await push_actions.perform(_factory(db), "t1", raw, "approve", now=NOW)
    assert len(resolve_calls) == 1


@pytest.mark.asyncio
async def test_stale_diff_tap_is_refused_and_spent(db, monkeypatch, resolve_calls):
    _hash_is(monkeypatch, "c" * 64)  # the diff changed after the push was sent
    raw = _mint(db)
    with pytest.raises(StaleDiffError):
        await push_actions.perform(_factory(db), "t1", raw, "approve", now=NOW)
    assert resolve_calls == []
    assert next(iter(db["tokens"].values())).used_at == NOW


@pytest.mark.asyncio
async def test_expired_tap_is_refused(db, monkeypatch, resolve_calls):
    _hash_is(monkeypatch, HASH)
    raw = _mint(db)
    with pytest.raises(TokenRefusedError) as exc:
        await push_actions.perform(
            _factory(db), "t1", raw, "approve", now=NOW + TTL + timedelta(seconds=1)
        )
    assert exc.value.reason == "expired"
    assert resolve_calls == []


@pytest.mark.asyncio
async def test_tap_on_a_resolved_approval_is_refused(db, monkeypatch, resolve_calls):
    _hash_is(monkeypatch, HASH)
    db["approvals"][APPROVAL].status = "rejected"
    with pytest.raises(push_actions.AlreadyResolvedError):
        await push_actions.perform(_factory(db), "t1", _mint(db), "approve", now=NOW)
    assert resolve_calls == []


@pytest.mark.asyncio
async def test_reject_tap_asks_for_a_reason_and_rejects_nothing(db, monkeypatch, resolve_calls):
    _hash_is(monkeypatch, HASH)
    out = await push_actions.perform(_factory(db), "t1", _mint(db, "reject"), "reject", now=NOW)
    assert out["decision"] == "reason_needed"
    assert out["question_id"] == f"approval:{APPROVAL}"
    appr = db["approvals"][APPROVAL]
    assert appr.status == "pending"
    assert appr.payload["reject_requested"]["decided_by"] == "owner"
    assert appr.payload["reject_requested"]["decision_hash"] == HASH
    assert resolve_calls == []


@pytest.mark.asyncio
async def test_route_never_echoes_the_token(db, monkeypatch, resolve_calls):
    from fastapi import HTTPException

    from life_graph.api import push as api

    _hash_is(monkeypatch, "c" * 64)
    raw = _mint(db, now=datetime.now(UTC))
    monkeypatch.setattr(api, "async_session", _factory(db))
    with pytest.raises(HTTPException) as exc:
        await api.push_action(api.ActionBody(token=raw, action="approve"), tenant_id="t1")
    assert exc.value.status_code == 409
    assert exc.value.detail.startswith("stale_diff:")
    assert raw not in exc.value.detail
    with pytest.raises(HTTPException) as again:
        await api.push_action(api.ActionBody(token=raw, action="approve"), tenant_id="t1")
    assert again.value.status_code == 401
    assert again.value.detail == "token_refused: used"


@pytest.mark.asyncio
async def test_approve_with_a_stale_expected_hash_is_409(monkeypatch):
    """The phone diff bar and answer cards send ``expected_hash``; a mismatch is refused."""
    from fastapi import HTTPException

    from life_graph.api import approvals as api
    from life_graph.services.approvals import ApprovalStaleError

    seen = {}

    async def stale(self, *_a, **kw):
        seen.update(kw)
        raise ApprovalStaleError("x")

    monkeypatch.setattr(api.ApprovalService, "resolve", stale)
    session = FakeSession({"tokens": {}, "approvals": {}})
    with pytest.raises(HTTPException) as exc:
        await api._resolve("a1", "approve", api.ResolveBody(expected_hash=HASH), "t1", session)
    assert exc.value.status_code == 409
    assert exc.value.detail.startswith("stale_diff:")
    assert seen["expected_hash"] == HASH
    assert session.rollbacks == 1


@pytest.mark.asyncio
async def test_filed_event_with_an_approval_id_gets_buttons(monkeypatch):
    from life_graph.core.events import Event, EventType
    from life_graph.services.notifications.approval import ApprovalNotificationHandler

    pushed = []

    async def fake_push_approval(push, sf, tenant_id, approval_id, title, body, **_k):
        pushed.append((tenant_id, approval_id, title))
        return 1

    class _Push:
        async def send_each(self, *a, **k):
            raise AssertionError("not reached: push_approval is faked")

        async def send_to_tenant(self, *a, **k):
            raise AssertionError("plain notice must not be sent")

    class _Channel:
        async def send(self, **_k):
            return None

    monkeypatch.setattr(
        "life_graph.services.notifications.approval.push_approval", fake_push_approval
    )
    handler = ApprovalNotificationHandler(session_factory=object, push=_Push(), channel=_Channel())
    payload = {"tenant_id": "t1", "approval_id": str(APPROVAL), "title": "Open PR", "detail": "d"}
    await handler._on_approval_filed(
        Event(type=EventType.APPROVAL_FILED, payload=payload, source="test")
    )
    assert pushed == [("t1", str(APPROVAL), "Open PR")]

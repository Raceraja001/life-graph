"""Owner-granted approval delegation (services/approval_delegation.py).

A rule lets one named non-owner key approve a ``driver_objection`` when the
server-checked conditions hold. Everything else stays as it was: no rule, no
delegated approval; review-lesson tasks, local-merge projects and
``approvals_require_owner`` stay with the owner.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from life_graph.api import approvals as api
from life_graph.services import approval_delegation as ad
from life_graph.services import approvals as svc_mod
from life_graph.services.dev import objection_override as oo
from life_graph.services.dev import review_lessons as rl

KEY = "service-key:abcd1234"
OTHER = "service-key:99999999"
PROJECT = str(uuid.uuid4())
TASK = str(uuid.uuid4())


def _objection(**payload):
    return SimpleNamespace(
        id=uuid.uuid4(), tenant_id="t", kind=oo.KIND, status="pending", source_ref=TASK,
        title="Reviewer objected", resolution_note=None, resolved_by=None, resolved_at=None,
        payload={"task_id": TASK, "verdict": "needs_person", "project_id": PROJECT, **payload},
    )  # fmt: skip


def _rule(delegate=KEY, **conditions):
    now = datetime.now(UTC)
    return SimpleNamespace(
        id=uuid.uuid4(), tenant_id="t", kind=oo.KIND, delegate=delegate, name="claude",
        created_by="owner", created_at=now, expires_at=now + timedelta(days=30),
        revoked_at=None, revoked_by=None,
        conditions={
            "paths": list(ad.TEST_PATHS), "max_changed_lines": 200,
            "verdicts": ["needs_person"], "project_ids": [], "own_requests": False,
            **conditions,
        },
    )  # fmt: skip


def _facts(**over):
    return {
        "task_id": TASK, "project_id": PROJECT, "verdict": "needs_person", "pr_mode": "github",
        "has_diff": True, "truncated": False, "files": ["tests/unit/test_x.py"],
        "changed_lines": 40, "diff_hash": "h", **over,
    }  # fmt: skip


# ── Paths and sizes ──────────────────────────────────────────


@pytest.mark.parametrize(
    ("path", "ok"),
    [
        ("tests/unit/test_drivers_endpoints.py", True),
        ("test_top.py", True),
        ("life_graph/tests/helpers.py", True),
        ("web/src/a.test.ts", True),
        ("life_graph/drivers/endpoints.py", False),
        ("life_graph/test_utils/evil.py", False),
        ("tests/../life_graph/x.py", False),
        (".github/workflows/ci.yml", False),
        ("", False),
    ],
)
def test_test_paths(path, ok):
    assert ad.path_allowed(path, ad.TEST_PATHS) is ok


def test_changed_lines_ignores_file_headers():
    diff = "diff --git a/x b/x\n--- a/x\n+++ b/x\n@@ -1,2 +1,2 @@\n-old\n+new\n+more\n ctx\n"
    assert ad.changed_lines(diff) == 3


# ── What the owner may write ─────────────────────────────────


def test_a_rule_defaults_to_test_files_needs_person_and_30_days():
    rule = ad.RuleIn(delegate=KEY)
    assert rule.kind == oo.KIND and rule.paths == list(ad.TEST_PATHS)
    assert rule.verdicts == ["needs_person"] and rule.expires_in_days == 30
    assert rule.own_requests is False


@pytest.mark.parametrize(
    "bad",
    [
        {"delegate": "owner"},
        {"delegate": "phone:abc"},
        {"delegate": KEY, "kind": "driver_merge"},
        {"delegate": KEY, "paths": ["**"]},
        {"delegate": KEY, "paths": ["../**"]},
        {"delegate": KEY, "paths": []},
        {"delegate": KEY, "expires_in_days": 91},
        {"delegate": KEY, "max_changed_lines": 501},
        {"delegate": KEY, "verdicts": ["approved"]},
    ],
)
def test_a_rule_must_be_scoped_and_name_a_service_key(bad):
    with pytest.raises(ValidationError):
        ad.RuleIn(**bad)


async def test_objection_facts_are_read_from_the_kept_diff_and_project(monkeypatch):
    diff = (
        "diff --git a/tests/unit/test_x.py b/tests/unit/test_x.py\n--- a/tests/unit/test_x.py\n"
        "+++ b/tests/unit/test_x.py\n@@ -1 +1,2 @@\n-a\n+b\n+c\n"
    )

    async def kept(_s, tenant, task_id, *, max_chars):
        assert (tenant, task_id) == ("t", TASK)
        return {"diff": diff, "truncated": False, "diff_hash": "dh"}

    async def mode(_s, project_id, _t):
        return "github" if project_id == PROJECT else "local"

    monkeypatch.setattr(oo.kept_diff, "kept", kept)
    monkeypatch.setattr(oo, "pr_mode", mode)
    facts = await svc_mod.ApprovalService(None).delegation_facts("t", _objection())
    assert facts == _facts(changed_lines=3, diff_hash="dh")
    with pytest.raises(ValueError, match="not delegable"):
        await svc_mod.ApprovalService(None).delegation_facts(
            "t", SimpleNamespace(kind="driver_merge")
        )


def test_only_objections_are_delegable():
    assert frozenset({oo.KIND}) == ad.DELEGABLE_KINDS
    assert not ad.DELEGABLE_KINDS & svc_mod.OWNER_ONLY_KINDS


# ── Matching a rule against an objection ─────────────────────


def test_a_test_only_small_change_is_covered():
    assert ad._misses(_rule(), _facts(), own=False) == []  # noqa: SLF001


@pytest.mark.parametrize(
    ("facts", "own", "expect"),
    [
        ({"files": ["tests/a.py", "life_graph/x.py"]}, False, "outside the rule's paths"),
        ({"changed_lines": 201}, False, "201 lines"),
        ({"pr_mode": "local"}, False, "merges locally"),
        ({"truncated": True}, False, "missing or was cut"),
        ({"has_diff": False, "files": []}, False, "missing or was cut"),
        ({"verdict": "objected"}, False, "verdict objected"),
        ({"project_id": ""}, False, "names no project"),
        ({}, True, "asked for this work itself"),
    ],
)
def test_each_condition_is_checked(facts, own, expect):
    misses = ad._misses(_rule(), _facts(**facts), own=own)  # noqa: SLF001
    assert any(expect in m for m in misses), misses


def test_project_list_and_own_requests_when_the_rule_says_so():
    rule = _rule(project_ids=[str(uuid.uuid4())], own_requests=True)
    assert ad._misses(rule, _facts(), own=True) == ["the project is not in the rule"]  # noqa: SLF001
    rule = _rule(project_ids=[PROJECT], own_requests=True)
    assert ad._misses(rule, _facts(), own=True) == []  # noqa: SLF001


class _GetSession:
    def __init__(self, appr):
        self.appr = appr

    async def get(self, _model, _pk):
        return self.appr


@pytest.fixture
def matching(monkeypatch):
    state = {"rules": [_rule()], "facts": _facts()}

    async def active(_s, _t, _now, *, kind=None):
        return [r for r in state["rules"] if kind is None or r.kind == kind]

    monkeypatch.setattr(ad, "_active", active)
    return state


async def _grant_for(state, appr, caller, requested_by):
    async def facts(_appr):
        return state["facts"]

    return await ad.grant_for(
        _GetSession(appr), "t", str(appr.id), caller, requested_by, facts_for=facts
    )


async def test_grant_for_the_named_key(matching):
    appr = _objection()
    match = await _grant_for(matching, appr, KEY, OTHER)
    assert match.grant is not None and match.grant.approval_id == str(appr.id)
    assert match.grant.rule_id == str(matching["rules"][0].id)
    assert match.grant.facts["files"] == ["tests/unit/test_x.py"]


@pytest.mark.parametrize("caller", [OTHER, "owner", "phone:dev1"])
async def test_no_rule_for_this_caller_is_silent(matching, caller):
    appr = _objection()
    match = await _grant_for(matching, appr, caller, None)
    assert match.grant is None and match.reasons == []


async def test_other_kinds_and_decided_items_get_nothing(matching):
    for appr in (_objection(), _objection()):
        appr.kind = "driver_merge"
        assert (await _grant_for(matching, appr, KEY, None)).grant is None
    appr = _objection()
    appr.status = "approved"
    assert (await _grant_for(matching, appr, KEY, None)).grant is None
    appr = _objection()
    appr.tenant_id = "other"
    assert (await _grant_for(matching, appr, KEY, None)).grant is None


async def test_a_failing_condition_says_why(matching):
    matching["facts"] = _facts(files=["life_graph/drivers/endpoints.py"])
    appr = _objection()
    match = await _grant_for(matching, appr, KEY, None)
    assert match.grant is None
    assert "life_graph/drivers/endpoints.py" in match.refusal()
    assert match.refusal().startswith(ad.NO_RULE)


async def test_own_request_needs_the_flag(matching):
    appr = _objection()
    assert (await _grant_for(matching, appr, KEY, KEY)).grant is None
    matching["rules"] = [_rule(own_requests=True)]
    assert (await _grant_for(matching, appr, KEY, KEY)).grant is not None


def test_serialize_marks_revoked_and_expired_rules_inactive():
    rule = _rule()
    assert ad.serialize(rule)["active"] is True
    rule.revoked_at = datetime.now(UTC)
    assert ad.serialize(rule)["active"] is False
    rule = _rule()
    rule.expires_at = datetime.now(UTC) - timedelta(seconds=1)
    assert ad.serialize(rule)["active"] is False


# ── The service honours a grant, only for its own approval ───


def _grant(appr, **over):
    return ad.Grant(
        rule_id=str(uuid.uuid4()), name="claude", delegate=KEY, kind=appr.kind,
        approval_id=str(appr.id), granted_by="owner", facts={"files": ["tests/a.py"]},
        **over,
    )  # fmt: skip


def _service(monkeypatch, appr):
    service = svc_mod.ApprovalService(_GetSession(appr))

    async def no_claim(_appr):
        return None

    async def not_lessons(*_a):
        return False

    monkeypatch.setattr(service, "_claim", no_claim)
    monkeypatch.setattr(svc_mod, "_check_execution", lambda *a: None)
    monkeypatch.setattr(rl, "owner_only_task", not_lessons)
    return service


async def test_a_granted_delegate_overrules_and_it_is_recorded(monkeypatch):
    appr = _objection()
    service = _service(monkeypatch, appr)
    seen = {}

    async def claimed(tenant_id, a, note, resolved_by):
        seen["note"], seen["by"] = note, resolved_by
        return {"id": str(a.id)}

    monkeypatch.setattr(service, "_resolve_claimed", claimed)
    grant = _grant(appr)
    await service.resolve(
        "t", str(appr.id), "approve", note="tests only", resolved_by=KEY,
        decided_by="delegate", delegation=grant,
    )  # fmt: skip
    assert appr.payload["decided_by"] == "delegate"
    assert appr.payload["delegation"]["rule_id"] == grant.rule_id
    assert seen["by"] == KEY and seen["note"].startswith("tests only\nDecided by claude")
    assert grant.rule_id[:8] in seen["note"]


async def test_a_grant_for_another_approval_does_not_count(monkeypatch):
    appr = _objection()
    service = _service(monkeypatch, appr)
    stray = _grant(_objection())
    with pytest.raises(rl.OwnerOnlyApprovalError):
        await service.resolve(
            "t", str(appr.id), "approve", resolved_by=KEY, decided_by="delegate",
            delegation=stray,
        )  # fmt: skip
    assert "delegation" not in appr.payload


async def test_a_review_lesson_task_stays_owner_only_even_with_a_grant(monkeypatch):
    appr = _objection()
    service = _service(monkeypatch, appr)

    async def lessons(*_a):
        return True

    monkeypatch.setattr(rl, "owner_only_task", lessons)
    with pytest.raises(rl.OwnerOnlyApprovalError):
        await service.resolve(
            "t", str(appr.id), "approve", resolved_by=KEY, decided_by="delegate",
            delegation=_grant(appr),
        )  # fmt: skip


async def test_a_delegated_landing_never_merges_locally(monkeypatch):
    appr = _objection(delegation={"name": "claude", "rule_id": "r"})
    appr.payload["decided_by"] = "delegate"
    service = svc_mod.ApprovalService(_GetSession(appr))
    called = []

    async def local(*_a):
        return True

    async def landing(*_a, **_k):
        called.append(True)

    monkeypatch.setattr(service, "_is_local", local)
    monkeypatch.setattr(oo, "prepare_landing", landing)
    with pytest.raises(svc_mod.ApprovalActionError, match="local-merge"):
        await service._apply("t", appr, True, KEY)  # noqa: SLF001
    assert called == []


# ── The API: who gets a grant, and the owner-only rule routes ─


async def test_the_owner_needs_no_delegation(monkeypatch):
    calls = []

    async def grant_for(*a, **k):
        calls.append(a)
        return ad.Match()

    monkeypatch.setattr(ad, "grant_for", grant_for)
    monkeypatch.setattr(api, "ingress_for", lambda _r: SimpleNamespace(is_owner=True))
    assert await api._delegation(None, None, "t", "a", None) is None  # noqa: SLF001
    assert calls == []


async def test_rules_are_checked_with_owner_required_on(monkeypatch):
    calls = []

    async def grant_for(*a, **k):
        calls.append(a)
        return ad.Match()

    monkeypatch.setattr(ad, "grant_for", grant_for)
    monkeypatch.setattr(api, "ingress_for", lambda _r: SimpleNamespace(is_owner=False))
    monkeypatch.setattr(api, "resolver", lambda _r: KEY)
    monkeypatch.setattr(api.settings, "approvals_require_owner", True)
    assert await api._delegation(None, None, "t", "a", None) is None  # noqa: SLF001
    assert len(calls) == 1


async def test_a_rule_whose_conditions_fail_answers_403(monkeypatch):
    async def grant_for(*_a, **_k):
        return ad.Match(reasons=["changes 900 lines (rule allows 200)"])

    monkeypatch.setattr(ad, "grant_for", grant_for)
    monkeypatch.setattr(api, "ingress_for", lambda _r: SimpleNamespace(is_owner=False))
    monkeypatch.setattr(api, "resolver", lambda _r: KEY)
    monkeypatch.setattr(api.settings, "approvals_require_owner", False)
    with pytest.raises(HTTPException) as exc:
        await api._delegation(None, None, "t", "a", None)  # noqa: SLF001
    assert exc.value.status_code == 403 and "900 lines" in exc.value.detail


async def test_decide_skips_the_self_approval_check_only_with_a_grant(monkeypatch):
    appr = _objection()
    seen = {}

    async def requested(*_a):
        return KEY

    async def resolve(*a, **k):
        seen["delegation"] = k.get("delegation")
        return {}

    def refuse(_r, requested_by):
        raise HTTPException(status_code=403, detail="self")

    monkeypatch.setattr(api, "require_owner", lambda _r: None)
    monkeypatch.setattr(api, "_requested_by", requested)
    monkeypatch.setattr(api, "refuse_self_approval", refuse)
    monkeypatch.setattr(api, "decided_by", lambda _r, _c=None: "delegate")
    monkeypatch.setattr(api, "resolver", lambda _r: KEY)
    monkeypatch.setattr(api, "_resolve", resolve)

    async def none(*_a):
        return None

    monkeypatch.setattr(api, "_delegation", none)
    with pytest.raises(HTTPException, match="self"):
        await api._decide(str(appr.id), "approve", None, None, "t", None)  # noqa: SLF001

    grant = _grant(appr)

    async def granted(*_a):
        return grant

    monkeypatch.setattr(api, "_delegation", granted)
    await api._decide(str(appr.id), "approve", None, None, "t", None)  # noqa: SLF001
    assert seen["delegation"] is grant


async def test_creating_and_revoking_rules_is_owner_only(monkeypatch):
    def not_owner(_r, what):
        raise HTTPException(status_code=403, detail=f"{what} needs the owner")

    async def boom(*_a, **_k):
        raise AssertionError("must not be reached")

    monkeypatch.setattr(api, "owner_only", not_owner)
    monkeypatch.setattr(ad, "create_rule", boom)
    monkeypatch.setattr(ad, "revoke_rule", boom)
    with pytest.raises(HTTPException) as exc:
        await api.create_delegation(ad.RuleIn(delegate=KEY), None, "t", None)
    assert exc.value.status_code == 403 and "Delegating approvals" in exc.value.detail
    with pytest.raises(HTTPException):
        await api.revoke_delegation("r", None, "t", None)


def _decide_env(monkeypatch, grant):
    """_decide with the setting on: the real require_owner, a fake delegation."""
    seen = {}

    async def requested(*_a):
        return None

    async def resolve(*a, **k):
        seen["delegation"] = k.get("delegation")
        return {}

    async def delegation(*_a):
        return grant

    monkeypatch.setattr(api.settings, "approvals_require_owner", True)
    monkeypatch.setattr(
        "life_graph.api.approval_identity.ingress_for",
        lambda _r: SimpleNamespace(is_owner=False),
    )
    monkeypatch.setattr(api, "_requested_by", requested)
    monkeypatch.setattr(api, "_delegation", delegation)
    monkeypatch.setattr(api, "decided_by", lambda _r, _c=None: "delegate")
    monkeypatch.setattr(api, "resolver", lambda _r: KEY)
    monkeypatch.setattr(api, "_resolve", resolve)
    return seen


async def test_with_owner_required_a_covered_approve_goes_through(monkeypatch):
    appr = _objection()
    grant = _grant(appr)
    seen = _decide_env(monkeypatch, grant)
    await api._decide(str(appr.id), "approve", None, None, "t", None)  # noqa: SLF001
    assert seen["delegation"] is grant


@pytest.mark.parametrize("decision", ["approve", "reject"])
async def test_with_owner_required_everything_else_still_needs_the_owner(monkeypatch, decision):
    from life_graph.api.approval_identity import OWNER_REQUIRED

    appr = _objection()
    seen = _decide_env(monkeypatch, None)
    with pytest.raises(HTTPException) as exc:
        await api._decide(str(appr.id), decision, None, None, "t", None)  # noqa: SLF001
    assert exc.value.status_code == 403 and exc.value.detail == OWNER_REQUIRED
    assert seen == {}

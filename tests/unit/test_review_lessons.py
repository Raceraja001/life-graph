"""Review lessons into AGENTS.md (services/dev/review_lessons.py).

Repeated review objections or owner rejections on one project become one draft
task; only the owner may approve it, and a delegate's approval is refused.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest

from life_graph.services.dev import review_lessons as rl

NOW = datetime(2026, 12, 1, 5, 10, tzinfo=UTC)
PROJECT = "11111111-1111-1111-1111-111111111111"


def sig(task: str, text: str, source: str = "review") -> rl.Signal:
    return rl.Signal(task, source, text, rl.significant_words(text))


def test_significant_words_drop_ids_numbers_and_stop_words():
    words = rl.significant_words(
        "Missing tenant_id filter in query at /srv/app/x.py:42 for task 3f2a9c1e-0000-0000-0000-000000000000"
    )
    assert {"missing", "tenant_id", "filter", "query"} <= words
    assert not any(w.isdigit() or "3f2a" in w for w in words)
    assert "task" not in words


def test_repeats_need_three_different_tasks():
    signals = [
        sig("t1", "The query is missing a tenant_id filter"),
        sig("t2", "Missing tenant_id filter on the select query"),
        sig("t2", "query lacks tenant_id filter again"),
        sig("t4", "Docstring missing on the public function"),
    ]
    assert rl.repeating(rl.group(signals)) == []
    signals.append(sig("t3", "tenant_id filter missing from this query", source="owner"))
    [pattern] = rl.repeating(rl.group(signals))
    assert pattern.tasks == {"t1", "t2", "t3"}
    assert "tenant_id" in pattern.topic and "filter" in pattern.topic


def test_signature_is_stable_across_wording_order():
    a = rl.group([sig("t1", "missing tenant_id filter query"), sig("t2", "query filter tenant_id")])
    b = rl.group([sig("t9", "query filter tenant_id"), sig("t8", "missing tenant_id filter query")])
    assert a[0].signature == b[0].signature


def test_knowledge_file_prefers_agents_md(tmp_path):
    assert rl.knowledge_file(str(tmp_path)) == "AGENTS.md"
    (tmp_path / "CLAUDE.md").write_text("rules")
    assert rl.knowledge_file(str(tmp_path)) == "CLAUDE.md"
    (tmp_path / "AGENTS.md").write_text("rules")
    assert rl.knowledge_file(str(tmp_path)) == "AGENTS.md"


def test_instruction_quotes_evidence_and_limits_the_change():
    [p] = rl.group(
        [
            sig("aaaaaaaa-1", "missing tenant_id filter query"),
            sig("bbbbbbbb-2", "query filter tenant_id", "owner"),
        ]
    )
    text = rl.instruction(p, "AGENTS.md")
    assert "Change only AGENTS.md" in text and "## Review lessons" in text
    assert "(owner rejected, task bbbbbbbb)" in text
    assert "(reviewer objected, task aaaaaaaa)" in text


def test_review_texts_only_objections():
    reviews = [
        {"reviewer": "panel", "verdict": "approved", "reason": "fine"},
        {
            "reviewer": "panel",
            "verdict": "objected",
            "concern": "no tenant filter",
            "members": [
                {"veto": True, "reason": "query unscoped"},
                {"veto": False, "reason": "ok"},
            ],
        },
    ]
    assert rl._review_texts(reviews) == ["no tenant filter", "query unscoped"]
    assert rl._review_texts(None) == []


async def test_sweep_drafts_one_task_per_project_and_never_twice(monkeypatch):
    signals = [
        sig("t1", "The query is missing a tenant_id filter"),
        sig("t2", "Missing tenant_id filter on the select query"),
        sig("t3", "tenant_id filter missing from this query", "owner"),
        sig("t4", "docstring public function missing here"),
        sig("t5", "public function docstring missing"),
        sig("t6", "missing docstring public function"),
    ]
    drafted_signatures: set[str] = set()

    async def collect(session, tenant_id, since):
        return {PROJECT: list(signals)}

    async def drafted(session, tenant_id, signature, since):
        return signature in drafted_signatures

    class _S:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

    created: list[dict] = []

    async def create_task(sf, tenant_id, **kw):
        created.append(kw)
        drafted_signatures.add(kw["properties"]["review_lessons"]["signature"])
        return {"id": str(uuid.uuid4())}

    async def projects(tenant_id, project_id):
        return {"id": project_id, "path": "/nonexistent", "is_active": True}

    monkeypatch.setattr(rl, "collect_signals", collect)
    monkeypatch.setattr(rl, "_drafted", drafted)
    out = await rl.sweep(lambda: _S(), "t", now=NOW, create_task=create_task, projects=projects)
    assert len(out) == 1 and len(created) == 1
    kw = created[0]
    assert kw["properties"]["origin"] == rl.ORIGIN
    assert kw["start"] is False and kw["persona_name"] == rl.DEFAULT_PERSONA
    # The next sweep drafts the other pattern, never the first one again.
    out2 = await rl.sweep(lambda: _S(), "t", now=NOW, create_task=create_task, projects=projects)
    assert len(out2) == 1 and out2[0]["topic"] != out[0]["topic"]
    assert (
        await rl.sweep(lambda: _S(), "t", now=NOW, create_task=create_task, projects=projects) == []
    )


class _Result:
    def __init__(self, v):
        self.v = v

    def scalar_one_or_none(self):
        return self.v


class _Session:
    def __init__(self, props):
        self.props = props

    async def execute(self, _stmt):
        return _Result(self.props)


async def test_owner_only_task_reads_the_tasks_origin():
    appr = SimpleNamespace(payload={"task_id": str(uuid.uuid4())})
    assert await rl.owner_only_task(_Session({"origin": rl.ORIGIN}), "t", appr)
    assert not await rl.owner_only_task(_Session({"origin": "schedule"}), "t", appr)
    assert not await rl.owner_only_task(_Session(None), "t", appr)
    assert not await rl.owner_only_task(_Session({}), "t", SimpleNamespace(payload={}))


async def test_approval_service_refuses_a_delegate(monkeypatch):
    from life_graph.services import approvals as svc_mod

    appr = SimpleNamespace(
        id=uuid.uuid4(),
        tenant_id="t",
        status="pending",
        kind="driver_pr",
        payload={"task_id": str(uuid.uuid4())},
    )

    class Sess:
        async def get(self, _model, _pk):
            return appr

    service = svc_mod.ApprovalService(Sess())

    async def no_claim(_appr):
        return None

    async def owner_only(session, tenant_id, approval):
        return True

    monkeypatch.setattr(service, "_claim", no_claim)
    monkeypatch.setattr(svc_mod, "_check_execution", lambda *a: None)
    monkeypatch.setattr(rl, "owner_only_task", owner_only)
    with pytest.raises(rl.OwnerOnlyApprovalError):
        await service.resolve("t", str(appr.id), "approve", decided_by="delegate")
    assert appr.status == "pending" and "decided_by" not in appr.payload

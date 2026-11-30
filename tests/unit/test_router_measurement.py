"""Router v2, measurement only (race-app docs/research/2026-11-29-router-v2/04-decision.md).

Item 1: why a run did not climb (drivers/climb_audit.py). Item 4: honest
statistics -- n, Wilson intervals, "too few", the stratum-weighted keep rate
(services/dev/routing_stats.py, keep_sample.py). Item 5: the ``reverted``
flag (outcome_log.mark_reverted). Item 6's numbers (routing_stats.measures).
Pure functions and fakes only.
"""

from __future__ import annotations

import random
from contextlib import asynccontextmanager
from types import SimpleNamespace

import pytest

from life_graph.drivers import climb_audit as ca
from life_graph.models.dev_outcomes import DevOutcomeLog
from life_graph.services.dev import keep_sample, outcome_log
from life_graph.services.dev import routing_stats as rs
from tests.unit.fakes import FakeResult, FakeSession

# ── Item 1: failure class, would-climb, blocked-by, pin override ──


def _explain(**kw):
    base = {
        "outcome": "needs_human",
        "error": None,
        "failed_gates": [],
        "inconclusive": False,
        "review_verdict": "skipped",
        "escalations": [],
        "pinned": False,
        "pin_allows_escalation": True,
        "ladder_enabled": True,
        "final_index": 0,
        "ladder_size": 3,
    }
    return ca.explain(**{**base, **kw})


@pytest.mark.parametrize(
    ("kw", "cls"),
    [
        ({"failed_gates": ["tests_pass"]}, "capability"),
        ({"failed_gates": ["names_resolve", "no_secrets_in_diff"]}, "policy"),
        ({"failed_gates": ["diff_within_scope"]}, "policy"),
        ({"failed_gates": ["worktree_intact"]}, "policy"),
        ({"outcome": "budget_denied"}, "infra"),
        ({"outcome": "parked"}, "infra"),
        ({"outcome": "error", "error": "boom"}, "infra"),
        ({"inconclusive": True}, "infra"),
        ({"review_verdict": "objected"}, "policy"),
        ({"outcome": "failed", "error": "Timed out after 600s"}, "infra"),
        ({"outcome": "failed", "error": "sandbox unavailable: podman"}, "infra"),
        ({"outcome": "failed", "error": "model never edited a file"}, "capability"),
        ({"outcome": "failed", "error": "Stuck in a loop (same edit 3x)"}, "capability"),
        ({"outcome": "no_changes"}, None),
    ],
)
def test_failure_class(kw, cls):
    assert _explain(**kw)["failure_class"] == cls


def test_landed_rows_get_no_climb_record():
    assert _explain(outcome="landed") is None and _explain(outcome="succeeded") is None


def test_a_capability_failure_on_a_low_rung_would_climb_and_says_what_stopped_it():
    pinned = _explain(failed_gates=["tests_pass"], pinned=True, pin_allows_escalation=False)
    assert pinned == {"would_climb": True, "failure_class": "capability", "blocked_by": "pinned"}
    off = _explain(failed_gates=["tests_pass"], ladder_enabled=False)
    assert off["blocked_by"] == "policy" and off["detail"] == "escalation is off"
    # The driver run failed: verification (and the bounce) never ran.
    early = _explain(outcome="failed", error="model never edited a file")
    assert (
        early["would_climb"] and early["blocked_by"] == "policy" and "no bounce" in early["detail"]
    )


def test_the_top_rung_and_off_ladder_do_not_climb():
    top = _explain(failed_gates=["tests_pass"], final_index=2, pinned=True)
    assert top == {"would_climb": False, "failure_class": "capability", "blocked_by": "top"}
    off = _explain(failed_gates=["tests_pass"], final_index=None)
    assert not off["would_climb"] and off["blocked_by"] == "off_ladder"


def test_a_policy_failure_never_would_climb():
    got = _explain(failed_gates=["no_test_weakening"])
    assert got == {"would_climb": False, "failure_class": "policy", "blocked_by": None}


def test_a_refused_climb_on_the_ladder_wins():
    esc = [
        {"to": "local:q30", "reason": "x"},
        {"to": None, "blocked": "claude_code: top-rung cap reached (2 of 3 today)", "block": "cap"},
    ]
    got = _explain(failed_gates=["tests_pass"], escalations=esc, final_index=1)
    assert got["blocked_by"] == "cap" and "cap reached" in got["detail"]


@pytest.mark.parametrize(
    ("text", "block"),
    [
        ("pinned", "pinned"),
        ("claude_code: top-rung cap reached (2 of 3 today)", "cap"),
        ("claude_code: top-rung use could not be counted", "cap"),
        ("claude_code: subscription accounts over_budget", "cap"),
        ("cloud: budget: monthly cap", "cap"),
        ("x: per-task cost cap", "cap"),
        ("codex: metered (driver_escalation_allow_metered is off)", "policy"),
        ("autonomy is paused", "policy"),
        ("escalation is off", "policy"),
        ("claude_code: not available", "unavailable"),
        ("already the top", "top"),
        ("not on the ladder", "off_ladder"),
        (None, None),
    ],
)
def test_block_of(text, block):
    assert ca.block_of(text) == block


@pytest.mark.parametrize(
    ("start", "shadow", "direction"),
    [
        ("best", "cheap", "shadow_cheaper"),
        ("best", "best", "same"),
        ("cheap", "balanced", "shadow_dearer"),
        (None, "cheap", "off_ladder"),
    ],
)
def test_pin_override(start, shadow, direction):
    assert ca.pin_override(start, shadow) == {
        "start_tier": start,
        "shadow_tier": shadow,
        "direction": direction,
    }


# ── Item 4: n, Wilson, too few, weighting ─────────────────────


def test_wilson_matches_the_textbook_values():
    lo, hi = rs.wilson(0.8, 10)
    assert round(lo, 3) == 0.490 and round(hi, 3) == 0.943
    assert rs.wilson(0.0, 0) == (0.0, 1.0)
    lo, hi = rs.wilson(0.0, 20)
    assert lo == 0.0 and 0.15 < hi < 0.17


def test_a_rate_says_too_few_until_twenty():
    small = rs.rate(3, 5)
    assert small["n"] == 5 and small["rate"] == 0.6 and not small["enough"]
    assert small["note"] == "too few runs" and small["low"] < 0.6 < small["high"]
    assert rs.rate(3, 5, labels=True)["note"] == "too few labels"
    big = rs.rate(10, 20)
    assert big["enough"] and big["note"] is None
    empty = rs.rate(0, 0)
    assert empty["rate"] is None and empty["low"] is None and not empty["enough"]


def test_the_weighted_keep_rate_undoes_the_stratified_draw():
    # 4 picks from a 40-row stratum (kept) and 4 from a 4-row one (not kept).
    pairs = [(True, 10.0)] * 4 + [(False, 1.0)] * 4
    got = rs.weighted_rate(pairs)
    assert got["rate"] == round(40 / 44, 3) and got["n"] == 8 and got["weighted"]
    assert got["n_eff"] < 8  # unequal weights cost precision
    assert rs.weighted_rate([])["rate"] is None
    assert rs.keep_weight({"size": 40, "picks": 4}) == 10.0
    assert rs.keep_weight(None) == 1.0 and rs.keep_weight({"size": 0, "picks": 1}) == 1.0


def test_compute_stats_weights_the_overall_rate():
    answers = [
        (True, "claude_code", "best", "nightly", None, 10.0),
        (False, "local", "cheap", "manual", None, 1.0),
    ]
    stats = keep_sample.compute_stats(answers)
    overall = stats["keep_rate"]
    assert overall["kept"] == 1 and overall["total"] == 2 and overall["unweighted"] == 0.5
    assert overall["rate"] == round(10 / 11, 3) and overall["note"] == "too few labels"
    # Within a tier the plain rate is unbiased: unweighted.
    assert stats["by_tier"]["best"]["rate"] == 1.0


async def test_the_draw_stores_each_picks_stratum_and_its_size():
    def row(driver, tier, i):
        return DevOutcomeLog(
            tenant_id="t1", task_id=f"{driver}-{i}", outcome="landed", properties={},
            final_driver=driver, final_tier=tier,
        )  # fmt: skip

    rows = [row("claude_code", "best", i) for i in range(10)] + [row("local", "cheap", 0)]
    session = FakeSession(FakeResult(rows))
    picked = await keep_sample._draw(session, "t1", keep_sample.datetime.now(), random.Random(1))
    strata = {r.task_id: r.properties["keep_stratum"] for r in picked}
    assert strata["local-0"] == {"key": "local/cheap", "size": 1, "picks": 1}
    best = [s for k, s in strata.items() if k.startswith("claude_code")]
    assert best and all(s == {"key": "claude_code/best", "size": 10, "picks": 7} for s in best)


# ── Item 5: the reverted flag ─────────────────────────────────


class _Nested(FakeSession):
    def begin_nested(self):
        @asynccontextmanager
        async def _cm():
            yield None

        return _cm()


async def test_mark_reverted_flags_the_latest_row_once():
    row = DevOutcomeLog(tenant_id="t1", task_id="task-1", outcome="landed", properties={})
    row.reverted = False
    session = _Nested(FakeResult([row]))
    assert await outcome_log.mark_reverted(session, "t1", "task-1", how="git_revert", sha="abc")
    assert row.reverted and row.reverted_at is not None
    assert row.properties["revert"]["how"] == "git_revert"
    assert row.properties["revert"]["sha"] == "abc"
    again = _Nested(FakeResult([row]))
    assert not await outcome_log.mark_reverted(again, "t1", "task-1", how="revert_pr")
    assert not await outcome_log.mark_reverted(_Nested(), "t1", None, how="git_revert")


async def test_mark_reverted_never_raises():
    class _Broken(_Nested):
        async def execute(self, *_a, **_k):
            raise RuntimeError("db down")

    assert await outcome_log.mark_reverted(_Broken(), "t1", "x", how="git_revert") is False


# ── Item 6: the card's numbers ────────────────────────────────


def _row(**kw):
    base = {
        "start": {"driver": "claude_code"},
        "final": {"driver": "claude_code", "tier": "best"},
        "shadow": {"tier": "cheap"},
        "escalations": [],
        "outcome": "landed",
        "owner_decision": None,
        "cost_usd": 1.0,
        "duration_ms": 60000,
        "billing": "subscription",
        "keep": None,
        "keep_by": None,
        "keep_weight": 1.0,
        "climb": None,
        "pin_override": {"start_tier": "best", "shadow_tier": "cheap"},
        "reverted": False,
        "undispatched": False,
    }
    return {**base, **kw}


def test_measures_over_outcome_rows():
    rows = [
        _row(keep=True, keep_by="owner"),
        _row(keep=False, keep_by="delegate"),  # a delegate's answer never counts
        _row(
            final={"driver": "local", "tier": "cheap"}, billing="local", cost_usd=0.0,
            duration_ms=120000, outcome="needs_human", pin_override=None,
            escalations=[{"to": None, "blocked": "pinned", "block": "pinned"}],
        ),
        _row(
            final={"driver": "local", "tier": "balanced"}, billing="local", cost_usd=0.0,
            escalations=[{"to": "local:q30"}], shadow={"tier": "best"}, pin_override=None,
        ),
        _row(start={"driver": None}, undispatched=True),  # never ran: not counted
    ]  # fmt: skip
    m = rs.measures(rows)
    assert m["dispatched"] == 4 and m["min_n"] == 20
    assert (m["top_tier_share"]["k"], m["top_tier_share"]["n"]) == (2, 4)
    assert m["top_tier_share"]["note"] == "too few runs"
    assert (m["escalation_rate"]["k"], m["blocked_climb_rate"]["k"]) == (1, 1)
    sa = m["shadow_agreement"]
    assert (sa["k"], sa["n"], sa["shadow_cheaper"], sa["shadow_dearer"]) == (1, 4, 2, 1)
    assert m["keep_rate"]["n"] == 1 and m["keep_rate"]["rate"] == 1.0
    cost = m["cost_per_kept"]
    assert cost["notional_usd"] == 2.0 and cost["gpu_minutes"] == 3.0 and cost["landed"] == 3
    assert cost["kept_estimate"] == 3.0 and cost["usd"] == round(2.0 / 3, 4)
    assert cost["note"] == "too few labels" and cost["n"] == 1


def test_measures_with_no_labels_has_no_cost_per_kept():
    m = rs.measures([_row()])
    assert m["keep_rate"]["rate"] is None and m["cost_per_kept"]["usd"] is None
    assert rs.measures([])["top_tier_share"]["rate"] is None


def test_the_api_row_carries_the_new_fields():
    r = DevOutcomeLog(
        tenant_id="t1", task_id="t", outcome="no_changes", attempt=1, task_type="code",
        escalations=[], reviews=[], shadow_reasons=[], reached_top=False, rounds_used=0,
        verification="not_run", review_verdict="skipped", duration_ms=0, cost_usd=0.0,
        reverted=True,
        properties={
            "climb": {"would_climb": False, "failure_class": None, "blocked_by": None},
            "pin_override": {"start_tier": "best", "shadow_tier": "cheap",
                             "direction": "shadow_cheaper"},
            "billing": "subscription",
            "keep": {"decided_by": "owner"},
            "keep_stratum": {"size": 6, "picks": 2},
        },
    )  # fmt: skip
    d = outcome_log._row_dict(r)
    assert d["reverted"] is True and d["billing"] == "subscription"
    assert d["pin_override"]["direction"] == "shadow_cheaper"
    assert d["climb"]["blocked_by"] is None and d["keep_by"] == "owner"
    assert d["keep_weight"] == 3.0 and d["undispatched"] is False


def test_the_summary_has_the_measures():
    s = outcome_log.summarize([_row(outcome="landed", reached_top=True, review_verdict="skipped")])
    assert s["measures"]["dispatched"] == 1 and s["reverted"] == 0
    assert SimpleNamespace(**s["measures"]["top_tier_share"]).n == 1

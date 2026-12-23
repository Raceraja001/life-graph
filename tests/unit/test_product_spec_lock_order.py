"""The spec step frees the dispatcher's transaction before it locks the task row.

Task a1d990b9 (2026-12-23): the verifier step's open transaction held a share lock on the
task row, and _store_spec's SELECT ... FOR UPDATE waited for it until Postgres killed the
idle transaction after exactly 600 seconds.
"""

from __future__ import annotations

from types import SimpleNamespace

from life_graph.drivers.base import DriverResult
from life_graph.drivers.product_spec_step import ProductSpecMixin


async def test_transaction_ends_before_the_spec_is_stored(monkeypatch):
    calls: list[str] = []

    class Step(ProductSpecMixin):
        async def _end_transaction(self, session):
            calls.append("end_transaction")

        async def _store_spec(self, run, draft):
            calls.append("store_spec")
            return {"approval_id": "a", "title": "t", "detail": "d", "spec": "s"}

        async def _emit(self, *_a, **_k):
            calls.append("emit")

    monkeypatch.setattr(ProductSpecMixin, "_read_spec", staticmethod(lambda _o: ({"x": 1}, [])))
    run = SimpleNamespace(
        tenant_id="t", task_id="1", session=object(),
        result=DriverResult(success=True, output="x", cost_usd=0.0),
    )  # fmt: skip
    await Step()._file_product_spec(run)
    assert calls[:2] == ["end_transaction", "store_spec"]

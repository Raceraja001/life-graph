"""A queued task says why it is not started (services/dev/tasks._show_wait)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from life_graph.models.db import AgentTask
from life_graph.services.dev.tasks import _show_wait

NOW = datetime(2026, 12, 23, 9, 0, tzinfo=UTC)


def test_the_reason_is_kept_and_not_rewritten_every_minute():
    task = AgentTask(properties={"kind": "dev_task"})
    _show_wait(task, "you are active (chat 4 min ago); no free cloud model available", NOW)
    first = task.properties
    assert first["kind"] == "dev_task"
    assert "no free cloud model" in first["waiting"]["reason"]
    later = NOW + timedelta(minutes=1)
    _show_wait(task, "you are active (chat 5 min ago); no free cloud model available", later)
    assert task.properties is first
    _show_wait(task, "outside local hours 23-7; no free cloud model available", later)
    assert task.properties["waiting"]["since"] == later.isoformat()

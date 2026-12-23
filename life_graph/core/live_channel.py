"""Which Redis channel carries an event to connected clients, and whose it is.

Shared by the API (``api/websocket.py``, which also listens and delivers) and
by the processes that only publish (``workers/live_events.py``), so the tenant
rules exist once.
"""

from __future__ import annotations

import contextlib
from typing import TYPE_CHECKING, Any

from life_graph.core.events import EventType
from life_graph.core.tenant import get_current_tenant_id, has_tenant_context

if TYPE_CHECKING:
    from life_graph.core.events import Event

#: Channel prefix shared by the WebSocket relay and the EventBus Redis bridge.
CHANNEL_PREFIX = "events:"

#: The one relay channel that is not a tenant's: events with no owner.
GLOBAL_CHANNEL = "events:*all*"

#: Event types that carry nothing of any tenant's and may go to every socket.
#: Only the worker's heartbeat: a job name and a duration (workers/live_events.py).
#: Every other EventType is about one tenant's memories, tasks, projects,
#: approvals or runs. Add one here only if it is truly global.
GLOBAL_EVENT_TYPES: frozenset[str] = frozenset(
    {EventType.WORKER_JOB_COMPLETED.value, EventType.WORKER_JOB_FAILED.value}
)


def event_tenant(event: Event) -> str | None:
    """The tenant an event belongs to, or None when that cannot be told.

    The payload's ``tenant_id`` (most emitters put one there) or the tenant
    context the event was emitted in. Should the two disagree, it is neither's.
    """
    payload = event.payload if isinstance(event.payload, dict) else {}
    named = payload.get("tenant_id")
    named = str(named) if named else None
    context: str | None = None
    if has_tenant_context():
        with contextlib.suppress(RuntimeError):
            context = get_current_tenant_id() or None
    if named and context and named != context:
        return None
    return named or context


def event_message(event: Event) -> dict[str, Any]:
    """*event* as clients receive it."""
    return {
        "type": event.type.value,
        "payload": event.payload,
        "timestamp": event.timestamp.isoformat(),
        "source": event.source,
    }


def event_channel(event: Event) -> str | None:
    """The channel to publish *event* on, or None when it may reach nobody."""
    tenant_id = event_tenant(event)
    if tenant_id:
        return f"{CHANNEL_PREFIX}{tenant_id}"
    return GLOBAL_CHANNEL if event.type.value in GLOBAL_EVENT_TYPES else None

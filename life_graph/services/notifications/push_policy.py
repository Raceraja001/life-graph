"""How urgent a Web Push is and how long the push service may hold it, by kind.

A late approval used to arrive as noise and a digest woke the phone like an
approval (feature scan 2026-11-30, study C): life-graph sent no ``Urgency``
and no ``TTL``. Now each push names its kind and gets RFC 8030 headers:

* ``approval`` -- ``Urgency: high``, held at most 4 h (an approval's buttons
  are worth nothing once it has gone stale);
* ``report`` -- ``normal``, 24 h (the morning report, urgent findings, alerts);
* ``info`` -- ``low``, 6 h (automation notices, tests).

A push the device never received (offline past its TTL, or dropped) is still
in ``push_log`` until it expires: race-app's service worker asks for it when
it reconnects (``POST /push/missed``). Ideas from ntfy's priorities
(Apache-2.0) and Happy's sequence catch-up (MIT); no code was ported.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

PushKind = Literal["approval", "report", "info"]


@dataclass(frozen=True)
class PushPolicy:
    urgency: str
    ttl_seconds: int


POLICIES: dict[str, PushPolicy] = {
    "approval": PushPolicy("high", 4 * 3600),
    "report": PushPolicy("normal", 24 * 3600),
    "info": PushPolicy("low", 6 * 3600),
}


def policy(kind: str | None) -> PushPolicy:
    """The policy of *kind*; an unknown kind is ``info``."""
    return POLICIES.get(kind or "info", POLICIES["info"])

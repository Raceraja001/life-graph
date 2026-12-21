"""Where a CLI driver's model endpoint is, and whether that is on this machine.

Kept apart from the drivers so the budget check (``verify_chain``) can ask
without importing a driver.
"""

from __future__ import annotations

import ipaddress
from urllib.parse import urlparse

from life_graph.config import settings


def is_local_endpoint(url: str | None) -> bool:
    """True when *url*'s host is this machine or a private network address."""
    host = urlparse(url or "").hostname or ""
    if not host:
        return False
    if host == "localhost" or host.endswith(".localhost"):
        return True
    try:
        addr = ipaddress.ip_address(host)
    except ValueError:
        return False
    return addr.is_loopback or addr.is_private


def _first_set(*values: str | None) -> str:
    """The first value that is not empty once stripped; "" when none is.

    Stripped before the test, not after: a blank setting ("   ", easy to
    leave in a .env) counts as unset and falls back, instead of resolving to
    "" and silently making the driver unavailable (found by the second-opinion
    review of task 8ca6c2eb, 2026-12-21).
    """
    for value in values:
        stripped = (value or "").strip()
        if stripped:
            return stripped
    return ""


def qwen_code_api_base() -> str:
    """The Qwen Code driver's endpoint; empty setting = the resident local model's."""
    return _first_set(settings.driver_qwen_code_api_base, settings.local_resident_api_base)


def qwen_code_model() -> str:
    """The Qwen Code driver's model; empty setting = the resident local model."""
    return _first_set(settings.driver_qwen_code_model, settings.local_resident_model)

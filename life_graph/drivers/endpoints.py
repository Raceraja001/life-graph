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


def qwen_code_api_base() -> str:
    """The Qwen Code driver's endpoint; empty setting = the resident local model's."""
    return (settings.driver_qwen_code_api_base or settings.local_resident_api_base or "").strip()


def qwen_code_model() -> str:
    """The Qwen Code driver's model; empty setting = the resident local model."""
    return (settings.driver_qwen_code_model or settings.local_resident_model or "").strip()

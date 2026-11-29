"""A sandboxed claude_code run has no session to resume, so it must not claim one."""

from __future__ import annotations

from unittest.mock import patch

from life_graph.drivers.base import ContextPacket
from life_graph.drivers.claude_code import ClaudeCodeDriver
from life_graph.drivers.run_health import RunHealthMixin


class _Run:
    session_ref = {"session_id": "0b9c1e7a-1111-2222-3333-444455556666", "account_id": None}


def test_supports_resume_follows_the_sandbox_setting():
    driver = ClaudeCodeDriver(binary="claude")
    with patch("life_graph.services.dev.sandbox.driver_sandbox_enabled", return_value=True):
        assert driver.supports_resume is False
    with patch("life_graph.services.dev.sandbox.driver_sandbox_enabled", return_value=False):
        assert driver.supports_resume is True


def test_sandboxed_stall_retry_redispatches_instead_of_resuming():
    driver = ClaudeCodeDriver(binary="claude")
    packet = ContextPacket(
        task_id="t1", tenant_id="tenant", task_type="code_change", instruction="do it"
    )
    with patch("life_graph.services.dev.sandbox.driver_sandbox_enabled", return_value=True):
        next_packet, resume = RunHealthMixin._continuation_call(
            _Run(), driver, packet, "keep going"
        )
    assert resume is None
    assert next_packet.instruction.startswith("keep going")
    assert next_packet.instruction.endswith("do it")

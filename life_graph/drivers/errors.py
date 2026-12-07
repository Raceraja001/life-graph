"""Errors shared by the dispatcher and the modules it is split into."""

from __future__ import annotations


class DispatchError(Exception):
    """Raised when a dispatch cannot proceed."""


class ClaudePausedError(DispatchError):
    """Claude refuses its login (services/dev/model_health.py): the task must wait, not fail."""

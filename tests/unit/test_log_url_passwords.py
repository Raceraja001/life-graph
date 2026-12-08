"""Logged URLs keep their host and lose their password."""

import pytest

from life_graph.core.logging import mask_log_secrets


@pytest.mark.parametrize(
    ("text", "masked"),
    [
        ("Redis connected: redis://:pw1@host:6379/0", "redis://:<redacted>@host:6379/0"),
        ("postgresql+asyncpg://user:p:w@db/x", "postgresql+asyncpg://user:<redacted>@db/x"),
        ("GET http://host:8080/a@b 200", "http://host:8080/a@b"),
    ],
)
def test_url_passwords_are_masked(text, masked):
    assert masked in mask_log_secrets(text)

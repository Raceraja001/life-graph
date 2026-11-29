import pytest

from life_graph.services.vault import parse_handle, SecretNotFoundError

# ---------------------------------------------------------------------------
# Test cases for the parse_handle function
# ---------------------------------------------------------------------------

# 1. Empty handle – should raise SecretNotFoundError


def test_parse_handle_invalid_empty() -> None:
    """Passing an empty string should trigger the not‑found error."""
    with pytest.raises(SecretNotFoundError):
        parse_handle("")

# 2. Too long token – > 64 characters – should raise SecretNotFoundError


def test_parse_handle_invalid_long() -> None:
    """Tokens longer than 64 characters are rejected."""
    long_token = "vault://" + "a" * 65
    with pytest.raises(SecretNotFoundError):
        parse_handle(long_token)

# 3. Handle containing the scheme – returns the bare token


def test_parse_handle_scheme() -> None:
    """A handle that starts with the vault scheme is stripped correctly."""
    assert parse_handle("vault://abc123") == "abc123"

# 4. Handle without scheme – should return as‑is


def test_parse_handle_no_scheme() -> None:
    """A bare token is returned unchanged."""
    assert parse_handle("abc123") == "abc123"

# 5. Leading/trailing slashes or whitespace are removed


def test_parse_handle_strip() -> None:
    """Whitespace and slashes around the token are stripped away."""
    assert parse_handle("  vault://abc123  ") == "abc123"
    assert parse_handle("/abc123/") == "abc123"
    assert parse_handle("vault://abc123/") == "abc123"

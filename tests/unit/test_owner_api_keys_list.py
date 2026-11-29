import pytest

from life_graph.config import Settings

# Helper to instantiate Settings with a specific owner_api_keys


def settings_with_keys(keys: str) -> Settings:
    """Return a Settings instance with the given owner_api_keys string."""
    return Settings(owner_api_keys=keys)


@pytest.mark.parametrize(
    "keys,expected",
    [
        ("", []),
        ("a", ["a"]),
        ("a,b", ["a", "b"]),
        (" a , b  ,c ", ["a", "b", "c"]),
        ("a,,b,", ["a", "b"]),
    ],
)
def test_owner_api_keys_list(keys, expected):
    settings = settings_with_keys(keys)
    assert settings.owner_api_keys_list == expected

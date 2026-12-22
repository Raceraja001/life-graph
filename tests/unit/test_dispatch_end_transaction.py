"""end_transaction survives a connection the server already closed (idle-in-transaction kill)."""

from __future__ import annotations

import pytest
from sqlalchemy import exc as sa_exc

from life_graph.drivers.dispatch_approvals import end_transaction


class _Session:
    """Just enough of an AsyncSession: in a transaction, commit raises *error*."""

    def __init__(self, error: Exception | None = None) -> None:
        self.error = error
        self.rolled_back = False
        self.committed = False

    def in_transaction(self) -> bool:
        return True

    async def commit(self) -> None:
        if self.error is not None:
            raise self.error
        self.committed = True

    async def rollback(self) -> None:
        self.rolled_back = True


def _dbapi_error(cls: type[sa_exc.DBAPIError], message: str) -> sa_exc.DBAPIError:
    return cls("COMMIT", None, Exception(message))


async def test_commits_normally() -> None:
    s = _Session()
    await end_transaction(s)
    assert s.committed and not s.rolled_back


async def test_a_closed_connection_rolls_back_and_goes_on() -> None:
    err = _dbapi_error(
        sa_exc.InterfaceError,
        "cannot call Transaction.commit(): the underlying connection is closed",
    )
    s = _Session(err)
    await end_transaction(s)
    assert s.rolled_back and not s.committed


async def test_an_invalidated_connection_rolls_back_and_goes_on() -> None:
    err = _dbapi_error(sa_exc.OperationalError, "server closed the connection")
    err.connection_invalidated = True
    s = _Session(err)
    await end_transaction(s)
    assert s.rolled_back


async def test_a_real_commit_error_still_raises() -> None:
    err = _dbapi_error(sa_exc.OperationalError, "deadlock detected")
    s = _Session(err)
    with pytest.raises(sa_exc.OperationalError):
        await end_transaction(s)
    assert not s.rolled_back


async def test_a_mock_without_transaction_is_left_alone() -> None:
    await end_transaction(object())

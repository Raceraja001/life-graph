import uuid
import pytest
from datetime import datetime

from life_graph.services.session_lifecycle import own_session, SessionNotFoundError
from life_graph.models.memory import Session as SessionModel
from life_graph.core.tenant import tenant_scope
from tests.unit.fakes import FakeSession, sql

# Helper to create a fake session containing a session row

def create_session_row(session_id: uuid.UUID, tenant_id: str) -> SessionModel:
    return SessionModel(
        id=session_id,
        tenant_id=tenant_id,
        started_at=datetime.utcnow(),
    )

@pytest.mark.asyncio
async def test_own_session_success():
    tenant_id = "test_tenant"
    session_id = uuid.uuid4()
    sess_row = create_session_row(session_id, tenant_id)
    fake_db = FakeSession(sess_row)

    with tenant_scope(tenant_id):
        sess = await own_session(fake_db, session_id)

    assert sess is sess_row
    # Check that SQL contains tenant filter
    sql_text = sql(fake_db.statements[0])
    assert f"{tenant_id}" in sql_text

@pytest.mark.asyncio
async def test_own_session_not_found():
    tenant_id = "test_tenant"
    session_id = uuid.uuid4()
    fake_db = FakeSession()  # no rows

    with tenant_scope(tenant_id):
        with pytest.raises(SessionNotFoundError) as exc:
            await own_session(fake_db, session_id)
        assert str(session_id) in str(exc.value)

@pytest.mark.asyncio
async def test_own_session_for_update():
    tenant_id = "test_tenant"
    session_id = uuid.uuid4()
    sess_row = create_session_row(session_id, tenant_id)
    fake_db = FakeSession(sess_row)

    with tenant_scope(tenant_id):
        sess = await own_session(fake_db, session_id, for_update=True)

    assert sess is sess_row
    sql_text = sql(fake_db.statements[0])
    assert "FOR UPDATE" in sql_text
    assert f"{tenant_id}" in sql_text

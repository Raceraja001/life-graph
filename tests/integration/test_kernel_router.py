"""Integration tests for OS Kernel Chief Router.

Tests the routing layer:
- POST /api/v1/kernel/route (classify + spawn)
- POST /api/v1/kernel/classify (classify only)
- GET /api/v1/kernel/sessions (session history)

Also tests regex intent classification (unit-style,
no DB needed).
"""

from __future__ import annotations

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from life_graph.main import app
from tests.integration.conftest import assert_ok, skip_on_db_error

TENANT_HEADERS = {
    "X-Tenant-ID": "test_router_tenant",
    "X-User-ID": "router-test-user",
}


@pytest_asyncio.fixture
async def client() -> AsyncClient:
    """HTTP client for router API tests."""
    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport,
        base_url="http://test",
        headers=TENANT_HEADERS,
    ) as c:
        yield c


# ── Intent Classification (unit tests, no DB) ───────────────


class TestIntentClassification:
    """ChiefRouter.classify — regex-based intent matching."""

    @pytest.fixture
    def router(self):
        """Create a ChiefRouter with dummy deps."""
        from life_graph.kernel.chief_router import (
            ChiefRouter,
        )

        return ChiefRouter(
            session_factory=None,  # type: ignore
            persona_service=None,
            process_manager=None,
        )

    def test_classify_code_intent(self, router):
        """Code-related messages classify as 'code'."""
        intent, conf = router.classify("Can you refactor the user service class?")
        assert intent == "code"
        assert conf >= 0.4

    def test_classify_code_debug(self, router):
        """Debug messages classify as 'code'."""
        intent, conf = router.classify("Fix the bug in the login endpoint")
        assert intent == "code"
        assert conf >= 0.4

    def test_classify_code_multiple_patterns(self, router):
        """Multiple code patterns increase confidence."""
        intent, conf = router.classify("Write a function to refactor the endpoint")
        assert intent == "code"
        # Multiple matches → higher confidence
        assert conf >= 0.55

    def test_classify_research_intent(self, router):
        """Research messages classify as 'research'."""
        intent, conf = router.classify("Research the best approach for caching")
        assert intent == "research"
        assert conf >= 0.4

    def test_classify_research_comparison(self, router):
        """Comparison queries classify as 'research'."""
        intent, conf = router.classify("Compare Redis vs Memcached pros and cons")
        assert intent == "research"

    def test_classify_deploy_intent(self, router):
        """Deploy messages classify as 'deploy'."""
        intent, conf = router.classify("Deploy the app to production using Docker")
        assert intent == "deploy"

    def test_classify_monitor_intent(self, router):
        """Monitor messages classify as 'monitor'."""
        intent, conf = router.classify("Check the health status and metrics")
        assert intent == "monitor"

    def test_classify_data_intent(self, router):
        """Data messages classify as 'data'."""
        intent, conf = router.classify("Write a SQL query for the database migration")
        assert intent == "data"

    def test_classify_docs_intent(self, router):
        """Documentation messages classify as 'docs'."""
        intent, conf = router.classify("Update the README with API documentation")
        assert intent == "docs"

    def test_classify_company_intent(self, router):
        """Company ERP/PM messages classify as 'company'."""
        intent, conf = router.classify("Update the sprint backlog and the ERP purchase orders")
        assert intent == "company"
        assert conf >= 0.4

    def test_classify_question_intent(self, router):
        """Questions classify as 'question'."""
        intent, conf = router.classify("How do I reset my password?")
        assert intent == "question"

    def test_classify_general_fallback(self, router):
        """Unmatched messages fall back to 'general'."""
        intent, conf = router.classify("Hello there, nice weather today")
        assert intent == "general"
        assert conf == 0.3

    def test_classify_empty_ish_message(self, router):
        """Short vague messages fall back to general."""
        intent, conf = router.classify("ok")
        assert intent == "general"
        assert conf == 0.3


# ── Default Routing Map ──────────────────────────────────────


class TestDefaultRouting:
    """Verify the DEFAULT_ROUTING map is correct."""

    def test_routing_map_completeness(self):
        from life_graph.kernel.chief_router import (
            DEFAULT_ROUTING,
        )

        expected_intents = {
            "code",
            "research",
            "deploy",
            "monitor",
            "data",
            "docs",
            "company",
            "question",
            "general",
        }
        assert set(DEFAULT_ROUTING.keys()) == expected_intents

    def test_routing_map_agents(self):
        from life_graph.kernel.chief_router import (
            DEFAULT_ROUTING,
        )

        # Jarvis is the only lead (docs/design/11_persona_roster_plan.md).
        assert set(DEFAULT_ROUTING.values()) == {"jarvis"}

    @pytest.mark.asyncio
    async def test_company_goes_to_jarvis_while_the_lead_is_on(self):
        """Company work reaches erp-pm through Jarvis (delegate_to_persona),
        so a "company" message routes to the lead like every other intent."""
        from unittest.mock import AsyncMock, MagicMock

        from life_graph.kernel.chief_router import ChiefRouter

        svc = MagicMock()
        svc.get_by_name = AsyncMock(return_value={"name": "jarvis"})
        svc.get_by_intent = AsyncMock(return_value={"name": "erp-pm"})
        router = ChiefRouter(session_factory=None, persona_service=svc, process_manager=None)  # type: ignore
        assert await router._resolve_agent("t1", "company") == "jarvis"
        svc.get_by_intent.assert_not_called()

    @pytest.mark.asyncio
    async def test_company_goes_to_erp_pm_when_the_lead_is_off(self):
        """With Jarvis switched off, the intent mapping picks erp-pm, whose
        intent_tags carry "company"."""
        from unittest.mock import AsyncMock, MagicMock

        from life_graph.kernel.chief_router import ChiefRouter
        from life_graph.kernel.personas import _BUILTIN_PERSONAS

        erp = next(p for p in _BUILTIN_PERSONAS if p["name"] == "erp-pm")
        assert "company" in erp["intent_tags"]
        svc = MagicMock()
        svc.get_by_name = AsyncMock(return_value=None)
        svc.get_by_intent = AsyncMock(return_value={"name": "erp-pm"})
        router = ChiefRouter(session_factory=None, persona_service=svc, process_manager=None)  # type: ignore
        assert await router._resolve_agent("t1", "company") == "erp-pm"
        svc.get_by_intent.assert_awaited_once_with("t1", "company")


# ── Classify Endpoint ────────────────────────────────────────


class TestClassifyEndpoint:
    """POST /api/v1/kernel/classify"""

    @pytest.mark.asyncio
    @skip_on_db_error
    async def test_classify_returns_200(
        self,
        client: AsyncClient,
    ):
        """Classify endpoint returns intent metadata."""
        response = await client.post(
            "/api/v1/kernel/classify",
            json={"message": "Refactor the user service"},
        )
        assert_ok(response, 200)
        data = response.json()["data"]
        assert data["intent"] == "code"
        assert data["method"] == "regex"
        assert "confidence" in data
        assert "all_scores" in data

    @pytest.mark.asyncio
    @skip_on_db_error
    async def test_classify_general_fallback(
        self,
        client: AsyncClient,
    ):
        """Unmatched messages return 'general' intent."""
        response = await client.post(
            "/api/v1/kernel/classify",
            json={"message": "Hello there!"},
        )
        assert_ok(response, 200)
        data = response.json()["data"]
        assert data["intent"] == "general"
        assert data["confidence"] == 0.3

    @pytest.mark.asyncio
    @skip_on_db_error
    async def test_classify_missing_message(
        self,
        client: AsyncClient,
    ):
        """Missing message returns 422."""
        response = await client.post(
            "/api/v1/kernel/classify",
            json={},
        )
        assert_ok(response, 422)

    @pytest.mark.asyncio
    @skip_on_db_error
    async def test_classify_research_intent(
        self,
        client: AsyncClient,
    ):
        """Research message is classified correctly."""
        response = await client.post(
            "/api/v1/kernel/classify",
            json={
                "message": "Investigate the best practices for WebSocket scaling",
            },
        )
        assert_ok(response, 200)
        data = response.json()["data"]
        assert data["intent"] == "research"
        assert data["confidence"] >= 0.4

    @pytest.mark.asyncio
    @skip_on_db_error
    async def test_classify_shows_all_scores(
        self,
        client: AsyncClient,
    ):
        """Classify returns all non-zero intent scores."""
        response = await client.post(
            "/api/v1/kernel/classify",
            json={
                "message": "Research and implement a code refactoring tool",
            },
        )
        assert_ok(response, 200)
        data = response.json()["data"]
        # Should show scores for both code + research
        assert len(data["all_scores"]) >= 2


# ── Route Endpoint ───────────────────────────────────────────


class TestRouteEndpoint:
    """POST /api/v1/kernel/route"""

    @pytest.mark.asyncio
    @skip_on_db_error
    async def test_route_returns_201(
        self,
        client: AsyncClient,
    ):
        """Routing a message creates session and task."""
        response = await client.post(
            "/api/v1/kernel/route",
            json={"message": "Refactor the auth service"},
        )
        assert_ok(response, 201)

        data = response.json()["data"]
        assert "session_id" in data
        assert data["classified_intent"] == "code"  # still classified and recorded
        assert data["routed_to"] == "jarvis"  # the lead hands code to cody itself
        assert data["task_status"] == "queued"
        assert "task_id" in data

    @pytest.mark.asyncio
    @skip_on_db_error
    async def test_route_missing_message(
        self,
        client: AsyncClient,
    ):
        """Missing message returns 422."""
        response = await client.post(
            "/api/v1/kernel/route",
            json={},
        )
        assert_ok(response, 422)

    @pytest.mark.asyncio
    @skip_on_db_error
    async def test_route_with_project_id(
        self,
        client: AsyncClient,
    ):
        """Route with project_id passes it through."""
        import uuid as _uuid

        response = await client.post(
            "/api/v1/kernel/route",
            json={
                "message": "Deploy the app to staging",
                "project_id": str(_uuid.uuid4()),
            },
        )
        assert_ok(response, 201)


# ── Sessions Endpoint ────────────────────────────────────────


class TestSessionsEndpoint:
    """GET /api/v1/kernel/sessions"""

    @pytest.mark.asyncio
    @skip_on_db_error
    async def test_list_sessions_returns_200(
        self,
        client: AsyncClient,
    ):
        """Listing sessions returns paginated data."""
        response = await client.get(
            "/api/v1/kernel/sessions",
        )
        assert_ok(response, 200)

        body = response.json()
        assert "data" in body
        assert "meta" in body
        assert isinstance(body["data"], list)

    @pytest.mark.asyncio
    @skip_on_db_error
    async def test_list_sessions_with_intent_filter(
        self,
        client: AsyncClient,
    ):
        """Sessions can be filtered by intent."""
        response = await client.get(
            "/api/v1/kernel/sessions",
            params={"intent": "code"},
        )
        assert_ok(response, 200)

    @pytest.mark.asyncio
    @skip_on_db_error
    async def test_list_sessions_pagination(
        self,
        client: AsyncClient,
    ):
        """Pagination params are respected."""
        response = await client.get(
            "/api/v1/kernel/sessions",
            params={"limit": 5, "offset": 0},
        )
        assert_ok(response, 200)

        meta = response.json()["meta"]
        assert meta["page_size"] == 5


# ── Target Agent Override ────────────────────────────────────


class TestTargetAgentOverride:
    """POST /api/v1/kernel/route with an explicit target_agent."""

    @pytest.mark.asyncio
    @skip_on_db_error
    async def test_target_agent_bypasses_classification(
        self,
        client: AsyncClient,
    ):
        response = await client.post(
            "/api/v1/kernel/route",
            json={
                "message": "this text is irrelevant to routing",
                "target_agent": "jarvis",
            },
        )
        assert_ok(response, 201)
        data = response.json()["data"]
        assert data["routed_to"] == "jarvis"
        assert data["classified_intent"] == "override"

    @pytest.mark.asyncio
    async def test_route_unit_skips_classify_when_target_agent_set(self):
        import uuid as _uuid
        from unittest.mock import AsyncMock

        from life_graph.kernel.chief_router import ChiefRouter

        router = ChiefRouter(
            session_factory=None,
            persona_service=None,
            process_manager=None,
        )
        router.classify = AsyncMock()  # type: ignore[method-assign]
        router._create_session = AsyncMock(return_value=_uuid.uuid4())  # type: ignore[method-assign]
        router._process_manager = AsyncMock()
        router._process_manager.spawn = AsyncMock(
            return_value={"task_id": str(_uuid.uuid4())},
        )

        await router.route(
            tenant_id="test_tenant",
            message="anything",
            target_agent="jarvis",
        )

        router.classify.assert_not_called()

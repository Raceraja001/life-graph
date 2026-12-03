"""/design routes: gallery, preview, describe, house rules, owner-only create."""

from __future__ import annotations

import httpx
import pytest
import pytest_asyncio
from fastapi import FastAPI

from life_graph.api import design as api
from life_graph.api.middleware import TenantMiddleware
from life_graph.config import settings
from life_graph.core.tenant import get_current_tenant_id
from life_graph.services.design import kit

OWNER_KEY = "owner-key-0123456789"
SERVICE_KEY = "svc-key-9876543210"
T = "t-design"
BASE = "/api/v1/design"
FAKE_KIT = {
    "ok": True,
    "seed": {"brand": ["#3b82f6"]},
    "notes": [],
    "adjustments": [],
    "contrast": {"light": [{"fg": "foreground", "bg": "background", "ratio": 14.2, "pass": True}]},
    "files": {
        "theme.css": ":root{}",
        "tailwind-theme.css": "@theme{}",
        "tokens.json": '{"color": {"light": {"primary": {"$value": "#2563eb"}, "scale": {}}}}',
        "DESIGN.md": "---",
        "SKILL.md": "---",
    },
}


@pytest.fixture(autouse=True)
def keys(monkeypatch):
    monkeypatch.setattr(settings, "api_key", None)
    monkeypatch.setattr(settings, "service_api_keys", f"{SERVICE_KEY},{OWNER_KEY}")
    monkeypatch.setattr(settings, "owner_api_keys", OWNER_KEY)


@pytest_asyncio.fixture
async def client():
    app = FastAPI()
    app.add_middleware(TenantMiddleware)
    app.include_router(api.router, prefix="/api/v1")
    app.dependency_overrides[get_current_tenant_id] = lambda: T
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
        yield c


def _as(key):
    return {"Authorization": f"Bearer {key}", "X-Tenant-ID": T}


async def test_gallery_list_and_one_style(client):
    r = await client.get(f"{BASE}/gallery", headers=_as(SERVICE_KEY))
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["counts"]["imported"] == len(data["styles"]) and data["excluded"]
    first = data["styles"][0]
    assert set(first) == {
        "id",
        "name",
        "source",
        "licence",
        "description",
        "tags",
        "preview",
        "status",
        "seed",
    }
    r = await client.get(f"{BASE}/gallery/{first['id']}", headers=_as(SERVICE_KEY))
    assert r.status_code == 200 and r.json()["data"]["source_palette"]
    r = await client.get(f"{BASE}/gallery?source=tweakcn&status=adjusted", headers=_as(SERVICE_KEY))
    assert all(
        s["source"] == "tweakcn" and s["status"] == "adjusted" for s in r.json()["data"]["styles"]
    )
    assert (
        await client.get(f"{BASE}/gallery/no/such", headers=_as(SERVICE_KEY))
    ).status_code == 404


async def test_preview_maps_kit_answers_and_errors(client, monkeypatch):
    async def generate(seed, **kw):
        if seed["brand"] == ["#000001"]:
            raise kit.SeedError("bad seed")
        if seed["brand"] == ["#000002"]:
            raise kit.KitUnavailableError("node_modules missing")
        return FAKE_KIT

    monkeypatch.setattr(kit, "generate", generate)
    r = await client.post(
        f"{BASE}/kits/preview", json={"seed": {"brand": "#3b82f6"}}, headers=_as(SERVICE_KEY)
    )
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["palettes"] == {"light": {"primary": "#2563eb"}} and data["lowest_ratio"] == 14.2
    assert data["all_pass"] is True and "files" not in data and data["css"] == ":root{}"
    r = await client.post(
        f"{BASE}/kits/preview",
        json={"style_id": "bergside/clean", "include_files": True},
        headers=_as(SERVICE_KEY),
    )
    assert r.status_code == 200 and set(r.json()["data"]["files"]) == set(api._PREVIEW_FILES)
    for brand, code in (("#000001", 400), ("#000002", 503)):
        r = await client.post(
            f"{BASE}/kits/preview", json={"seed": {"brand": brand}}, headers=_as(SERVICE_KEY)
        )
        assert r.status_code == code
    r = await client.post(f"{BASE}/kits/preview", json={}, headers=_as(SERVICE_KEY))
    assert r.status_code == 422
    r = await client.post(
        f"{BASE}/kits/preview", json={"style_id": "x/none"}, headers=_as(SERVICE_KEY)
    )
    assert r.status_code == 404


async def test_describe_and_house_rules(client, monkeypatch):
    monkeypatch.setattr(settings, "design_describe_llm", False)
    r = await client.post(
        f"{BASE}/describe", json={"text": "calm teal, rounded"}, headers=_as(SERVICE_KEY)
    )
    assert r.status_code == 200
    out = r.json()["data"]
    assert (
        out["source"] == "rules" and out["seed"]["feel"] == "calm" and out["seed"]["radius"] == "lg"
    )
    r = await client.get(f"{BASE}/house-rules", headers=_as(SERVICE_KEY))
    assert r.json()["data"]["version"] == "1"


async def test_create_app_is_owner_only(client, monkeypatch):
    calls = []

    async def create(tenant_id, name, seed, **kw):
        calls.append((tenant_id, name, seed, kw))
        from pathlib import Path

        from life_graph.services.design.new_app import Created

        return Created(Path("/apps/habit"), {"id": "p1"}, FAKE_KIT, "@fontsource/inter", [])

    monkeypatch.setattr(api.new_app, "create", create)
    body = {"name": "Habit tracker", "style_id": "bergside/clean", "item": "habit"}
    r = await client.post(f"{BASE}/apps", json=body, headers=_as(SERVICE_KEY))
    assert r.status_code == 403 and not calls
    r = await client.post(f"{BASE}/apps", json=body, headers=_as(OWNER_KEY))
    assert r.status_code == 201
    data = r.json()["data"]
    assert data["path"] == "/apps/habit" and data["project"] == {"id": "p1"}
    assert data["kit"]["lowest_ratio"] == 14.2
    tenant, name, seed, kw = calls[0]
    assert (tenant, name) == (T, "Habit tracker") and seed["brand"] and kw["item"] == "habit"
    assert kw["approved_by"]

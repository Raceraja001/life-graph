"""Product deploys: the pure pieces (contract, router config, health state, secrets)."""

from __future__ import annotations

import json
from datetime import UTC, datetime

import pytest

from life_graph.services.dev.deploy import build, health, host, router
from life_graph.services.dev.deploy.contract import Contract, ContractError, parse, read


def test_a_vite_app_needs_no_deploy_file(tmp_path):
    with pytest.raises(ContractError, match="nothing says how"):
        read(tmp_path)
    (tmp_path / "package.json").write_text("{}")
    assert read(tmp_path) == Contract()


@pytest.mark.parametrize(
    "raw",
    [
        {"kind": "server"},
        {"kind": "vm"},
        {"start": "node x"},
        {"output": "../../etc"},
        {"output": "/etc"},
        {"health": "http://elsewhere/"},
        {"health": "/x y"},
        {"privileged": "yes"},
        {"build": 5},
    ],
)
def test_bad_contracts_are_refused(raw):
    with pytest.raises(ContractError):
        parse(raw)


def test_a_linked_deploy_file_is_refused(tmp_path):
    (tmp_path / "other").write_text(json.dumps({"kind": "static"}))
    (tmp_path / "deploy.json").symlink_to(tmp_path / "other")
    with pytest.raises(ContractError, match="plain file"):
        read(tmp_path)


def test_docker_build_runs_nothing_from_the_repo():
    server = parse({"kind": "server", "start": 'node "a b".js\nRUN evil'})
    for c in (Contract(), server):
        assert not [ln for ln in build.dockerfile(c).splitlines() if ln.startswith("RUN")]


def test_router_answers_only_the_edge_network_and_hides_identity():
    text = router.caddyfile([router.Route(router.live_ports()[0], "lgp-a")], "172.30.0.0/16")
    sites = len(router.live_ports()) + len(router.preview_ports())
    assert text.count("not remote_ip 172.30.0.0/16") == text.count("abort @outside") == sites
    assert "reverse_proxy lgp-a:8080" in text and "header_up -Tailscale-*" in text
    assert text.count("404") == sites - 1


def test_health_alerts_once_down_and_once_up():
    now = datetime(2026, 12, 7, tzinfo=UTC)
    said, state = [], {}
    for ok in (True, False, False, False, True, True):
        state, say = health.after(state, ok, now)
        said.append(say)
    assert said == [None, None, "down", None, "up", None]


def test_secrets_need_mode_600_and_are_redacted(tmp_path, monkeypatch):
    monkeypatch.setattr(host.settings, "product_deploy_secrets_dir", str(tmp_path))
    assert host.read_secrets("app") == {}
    path = tmp_path / "app.env"
    path.write_text("# note\nAPI_KEY='abc=123'\nbad line\n")
    path.chmod(0o644)
    with pytest.raises(host.DeployError, match="600"):
        host.read_secrets("app")
    path.chmod(0o600)
    assert host.read_secrets("app") == {"API_KEY": "abc=123"}
    assert host.redact("key abc=123!", {"API_KEY": "abc=123"}) == "key [secret]!"


async def test_only_product_things_can_be_removed():
    for remove in (host.remove_container, host.remove_image, host.remove_volume):
        with pytest.raises(host.DeployError, match="refusing"):
            await remove("life_graph_db")
    with pytest.raises(host.DeployError, match="live data"):
        await host.remove_volume("lgp-1234-data")

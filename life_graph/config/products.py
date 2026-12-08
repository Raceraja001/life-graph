"""Product deploys: previews and production releases (services/dev/deploy/)."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ProductDeploySettings(BaseModel):
    """Off until ``product_deploy_public_url`` is set. See docs/OPERATIONS.md, "Product deploys"."""

    # Where people open products, without a port: "https://host.example". A front
    # door (``tailscale serve``) must send each port below to the same loopback port.
    product_deploy_public_url: str = ""
    # One port per live product, and one per running preview ("first-last").
    product_deploy_live_ports: str = Field("6443-6446", pattern=r"^\d{4,5}-\d{4,5}$")
    product_deploy_preview_ports: str = Field("6450-6455", pattern=r"^\d{4,5}-\d{4,5}$")
    # Build scratch, router config and data backups. Keep it on a local Linux disk.
    product_deploy_state_dir: str = "~/.local/state/life-graph/products"
    # ``<slug>.env`` per product, mode 600. Only production containers get it.
    product_deploy_secrets_dir: str = "~/.config/life-graph/products"
    product_deploy_caddy_image: str = "caddy:2"
    product_deploy_node_image: str = "node:22-bookworm-slim"
    product_deploy_static_memory: str = "64m"
    product_deploy_server_memory: str = "384m"
    # A preview with no new commit for this long is removed; it can be started again.
    product_deploy_preview_days: float = Field(3.0, gt=0)
    product_deploy_health_timeout: int = Field(60, ge=1, le=600)
    product_deploy_poll_seconds: int = Field(120, ge=5)

    # Websites (services/dev/site): the model for design, words and critique, the most one
    # site may cost before it pauses and asks, and the longest one step may run.
    site_flow_model: str = "opus"
    site_flow_cap_usd: float = Field(40.0, gt=0)
    site_flow_timeout_seconds: int = Field(3000, ge=60)

    @property
    def product_deploy_enabled(self) -> bool:
        return bool(self.product_deploy_public_url.strip())

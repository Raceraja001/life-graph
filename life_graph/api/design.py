"""New apps: the style gallery, kit previews, describe-a-style, and create-app.

race-app's "New app" flow (docs/research/2026-12-03-new-app-design-decision.md,
item 5) is built against these; services/design/ holds the logic.

- ``GET  /design/gallery``             styles (filter: ``q``, ``source``, ``status``) + counts
- ``GET  /design/gallery/{id}``        one style with its source palette and contrast notes
- ``POST /design/kits/preview``        the kit for a seed or a style: palettes, contrast, CSS
- ``POST /design/describe``            a sentence -> a seed (+ the closest styles)
- ``GET  /design/house-rules``         the current house rules
- ``POST /design/apps``                create an app from the starter + a kit (owner only)
"""

from __future__ import annotations

import json
from typing import Any, Literal

from fastapi import APIRouter, HTTPException, Query, Request, status
from pydantic import BaseModel, Field, model_validator

from life_graph.api.auth import ingress_for
from life_graph.api.responses import success_response
from life_graph.core.tenant import get_current_tenant_id
from life_graph.services.design import gallery, house_rules, kit, new_app

router = APIRouter(prefix="/design", tags=["design"])

Mode = Literal["light", "dark"]
_BOTH_MODES: tuple[Mode, ...] = ("light", "dark")
_PREVIEW_FILES = ("theme.css", "tailwind-theme.css", "tokens.json", "DESIGN.md", "SKILL.md")


class Fonts(BaseModel):
    model_config = {"extra": "forbid"}

    heading: str | None = Field(None, max_length=60, examples=["Poppins"])
    body: str | None = Field(None, max_length=60, examples=["Inter"])
    mono: str | None = Field(None, max_length=60, examples=["JetBrains Mono"])


class Seed(BaseModel):
    """A style seed. Only ``brand`` is required; fonts must be Google Fonts families
    (others are replaced, and the answer's ``notes`` say so)."""

    model_config = {"extra": "forbid"}

    name: str | None = Field(None, max_length=60)
    brand: list[str] = Field(..., min_length=1, max_length=3, examples=[["#3b82f6"]])
    feel: Literal["balanced", "calm", "vivid", "muted", "playful", "mono"] = "balanced"
    density: Literal["compact", "comfortable", "spacious"] = "comfortable"
    radius: Literal["none", "sm", "md", "lg", "full"] = "md"
    fonts: Fonts = Field(default_factory=Fonts)
    modes: list[Mode] = Field(default_factory=lambda: list(_BOTH_MODES))

    @model_validator(mode="before")
    @classmethod
    def _brand_as_list(cls, data: Any) -> Any:
        if isinstance(data, dict) and isinstance(data.get("brand"), str):
            data = {**data, "brand": [data["brand"]]}
        return data

    def as_seed(self) -> dict[str, Any]:
        out = self.model_dump(exclude_none=True)
        out["fonts"] = self.fonts.model_dump(exclude_none=True)
        return out


class SeedOrStyle(BaseModel):
    model_config = {"extra": "forbid"}

    seed: Seed | None = None
    style_id: str | None = Field(None, max_length=120, examples=["bergside/clean"])

    @model_validator(mode="after")
    def _one(self) -> SeedOrStyle:
        if (self.seed is None) == (self.style_id is None):
            raise ValueError("give exactly one of seed and style_id")
        return self

    def resolve(self) -> dict[str, Any]:
        if self.seed is not None:
            return self.seed.as_seed()
        style = gallery.get_style(self.style_id or "")
        if style is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, f"no style {self.style_id!r}")
        return dict(style["seed"])


class PreviewBody(SeedOrStyle):
    include_files: bool = Field(
        False,
        description="Also return every generated file (DESIGN.md, SKILL.md, tokens.json, ...)",
    )


class DescribeBody(BaseModel):
    model_config = {"extra": "forbid"}

    text: str = Field(
        ..., min_length=1, max_length=500, examples=["calm green, rounded, serif headings"]
    )


class CreateAppBody(SeedOrStyle):
    name: str = Field(..., min_length=1, max_length=80, examples=["Habit tracker"])
    description: str | None = Field(None, max_length=500)
    item: str = Field(
        "item", max_length=30, description="What one entry of the starter list is called"
    )
    path: str | None = Field(
        None, max_length=500, description="Absolute folder to create (default: new-app root / slug)"
    )
    github: bool | None = Field(
        None,
        description="Give the app a private GitHub repository with CI and pr_mode github "
        "(default: the design_new_app_github setting). Never public.",
    )


def _kit_error(exc: Exception) -> HTTPException:
    if isinstance(exc, kit.SeedError):
        return HTTPException(status.HTTP_400_BAD_REQUEST, str(exc))
    return HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, str(exc))


def preview_of(generated: dict[str, Any], include_files: bool) -> dict[str, Any]:
    """The preview answer: per-mode role colours and contrast, the CSS to theme a frame."""
    tokens = json.loads(generated["files"]["tokens.json"])
    palettes = {
        mode: {role: tok["$value"] for role, tok in group.items() if role != "scale"}
        for mode, group in tokens["color"].items()
    }
    out = {
        "seed": generated["seed"],
        "notes": generated.get("notes") or [],
        "adjustments": generated.get("adjustments") or [],
        "palettes": palettes,
        "contrast": generated["contrast"],
        "lowest_ratio": kit.lowest_ratio(generated["contrast"]),
        "all_pass": all(p["pass"] for ps in generated["contrast"].values() for p in ps),
        "css": generated["files"]["theme.css"],
    }
    if include_files:
        out["files"] = {k: generated["files"][k] for k in _PREVIEW_FILES}
    return out


@router.get("/gallery", summary="List gallery styles")
async def list_gallery(
    q: str | None = Query(
        None, max_length=100, description="Words to match in name, tags, description"
    ),
    source: Literal["bergside", "tweakcn"] | None = None,
    status_: Literal["ok", "adjusted"] | None = Query(None, alias="status"),
) -> dict[str, Any]:
    data = gallery.load()
    return success_response(
        data={
            "styles": gallery.list_styles(query=q, source=source, status=status_),
            "counts": data.get("counts") or {},
            "sources": data.get("sources") or [],
            "excluded": data.get("excluded") or [],
        }
    )


@router.get("/gallery/{style_id:path}", summary="One gallery style")
async def get_gallery_style(style_id: str) -> dict[str, Any]:
    style = gallery.get_style(style_id)
    if style is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"no style {style_id!r}")
    return success_response(data=style)


@router.post("/kits/preview", summary="Generate the design kit for a seed or a gallery style")
async def preview_kit(body: PreviewBody) -> dict[str, Any]:
    try:
        generated = await kit.generate(body.resolve())
    except (kit.SeedError, kit.KitUnavailableError) as exc:
        raise _kit_error(exc) from exc
    return success_response(data=preview_of(generated, body.include_files))


@router.post("/describe", summary="Describe a style in words -> a seed")
async def describe_style(body: DescribeBody) -> dict[str, Any]:
    return success_response(data=await gallery.describe(body.text))


@router.get("/house-rules", summary="The owner's house rules (current version)")
async def get_house_rules() -> dict[str, Any]:
    rules = house_rules.current()
    return success_response(data={"version": rules.version, "text": rules.text})


@router.post("/apps", summary="Create an app from the starter template and a kit", status_code=201)
async def create_app(body: CreateAppBody, request: Request) -> dict[str, Any]:
    """Owner only: it writes a new repository on the host and registers it as a project."""
    ingress = ingress_for(request)
    if not ingress.owner_verified:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "creating an app writes a repository on the host: only the owner may (an owner API key "
            "or a paired device)",
        )
    try:
        created = await new_app.create(
            get_current_tenant_id(),
            body.name,
            body.resolve(),
            path=body.path,
            description=body.description,
            item=body.item,
            approved_by=ingress.actor,
            github=body.github,
        )
    except new_app.NewAppError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    except (kit.SeedError, kit.KitUnavailableError) as exc:
        raise _kit_error(exc) from exc
    return success_response(
        data={
            "path": str(created.path),
            "project": created.project,
            "fonts": created.fonts,
            "notes": created.notes,
            "kit": {
                "seed": created.kit["seed"],
                "lowest_ratio": kit.lowest_ratio(created.kit["contrast"]),
                "adjustments": created.kit.get("adjustments") or [],
            },
        }
    )

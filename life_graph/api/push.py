"""Web Push subscription + test API.

`POST /push/subscriptions` saves a browser push subscription;
`DELETE /push/subscriptions` removes one; `GET /push/vapid-key` hands the
frontend the public VAPID key; `POST /push/test` sends a test notification
to every subscription on the caller's tenant; `POST /push/actions` redeems
an Approve / Reject tap on an approval push (services/notifications/push_actions.py);
`POST /push/notice` tells the owner about trouble (phones and Telegram);
`POST /push/missed` returns the unexpired pushes a device missed (push_policy.py).
See docs/specs/web-push-notifications.md.
"""

from __future__ import annotations

from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field

from life_graph.api.responses import success_response
from life_graph.config import settings
from life_graph.core.tenant import get_current_tenant_id
from life_graph.services.approvals import ApprovalActionError
from life_graph.services.dev import ui_artifacts
from life_graph.services.notifications import push_actions
from life_graph.services.notifications.decision_hash import STALE_DIFF
from life_graph.services.notifications.webpush import PushService
from life_graph.storage.database import async_session
from life_graph.watchers.channels.telegram_channel import TelegramChannel

router = APIRouter(prefix="/push", tags=["push"])


def _service() -> PushService:
    # PushService manages its own sessions, so it takes the session factory
    # directly rather than a per-request Depends(get_session) session.
    return PushService(async_session)


class SubKeys(BaseModel):
    p256dh: str
    auth: str


class SubscribeBody(BaseModel):
    endpoint: str
    keys: SubKeys


class UnsubscribeBody(BaseModel):
    endpoint: str


@router.post("/subscriptions", summary="Save a browser push subscription")
async def subscribe(body: SubscribeBody, request: Request):
    await _service().save_subscription(
        body.model_dump(), user_agent=request.headers.get("user-agent")
    )
    return success_response(data={"ok": True})


@router.delete("/subscriptions", summary="Remove a browser push subscription")
async def unsubscribe(body: UnsubscribeBody):
    await _service().delete_subscription(body.endpoint)
    return success_response(data={"ok": True})


@router.get("/vapid-key", summary="Get the public VAPID key")
async def vapid_key():
    return success_response(data={"key": settings.vapid_public_key})


@router.post("/test", summary="Send a test push notification to the caller's tenant")
async def test_push(tenant_id: str = Depends(get_current_tenant_id)):
    delivered = await _service().send_to_tenant(
        tenant_id, "Life Graph", "Test notification \U0001f389", "/m"
    )
    return success_response(data={"delivered": delivered})


class NoticeBody(BaseModel):
    """Trouble seen by another of the owner's apps (race-app: a version that did not go live)."""

    model_config = {"extra": "forbid"}

    title: str = Field(..., min_length=1, max_length=200)
    body: str = Field("", max_length=1500)
    url: str = Field("/", max_length=500, pattern=r"^/")


@router.post("/notice", summary="Tell the owner about trouble, on phones and Telegram")
async def notice(
    body: NoticeBody, tenant_id: str = Depends(get_current_tenant_id)
) -> dict[str, Any]:
    """``delivered`` counts devices, ``telegram`` says whether a paired chat got it.
    race-app is opened over plain http, where browsers allow no Web Push, so
    Telegram is often the only way to the owner's phone."""
    delivered = await _service().send_to_tenant(
        tenant_id, body.title, body.body, body.url, kind="report"
    )
    telegram = await TelegramChannel(session_factory=async_session).send(
        config={},
        tenant_id=tenant_id,
        severity="important",
        title=body.title,
        details=body.body,
        watcher_name=None,
    )
    return success_response(data={"delivered": delivered, "telegram": telegram})


class ActionBody(BaseModel):
    """One tap on an approval push's button: its single-use token and the button."""

    model_config = {"extra": "forbid"}

    token: str = Field(..., min_length=1, max_length=200)
    action: Literal["approve", "reject"]


@router.post("/actions", summary="Redeem an Approve / Reject tap on an approval push")
async def push_action(
    body: ActionBody, tenant_id: str = Depends(get_current_tenant_id)
) -> dict[str, Any]:
    """The token is the credential: single-use, short-lived, bound to the
    approval, its task, the decision hash and the button's decision. Approve
    decides as the owner; Reject only marks the approval as waiting for the
    owner's reason (never a silent reject). 401 ``token_refused: <reason>``,
    409 ``stale_diff`` / ``already_resolved``, 502 when the side effect failed.
    The token is never logged or echoed."""
    try:
        data = await push_actions.perform(async_session, tenant_id, body.token, body.action)
    except push_actions.TokenRefusedError as exc:
        raise HTTPException(status_code=401, detail=f"token_refused: {exc.reason}") from None
    except push_actions.StaleDiffError:
        raise HTTPException(status_code=409, detail=STALE_DIFF) from None
    except push_actions.AlreadyResolvedError as exc:
        raise HTTPException(
            status_code=409, detail=f"already_resolved: This approval is already {exc}."
        ) from None
    except ApprovalActionError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from None
    return success_response(data=data)


class MissedBody(BaseModel):
    """A device asking what it missed: its own subscription, and the last ``seq`` it saw."""

    model_config = {"extra": "forbid"}

    endpoint: str = Field(..., min_length=8, max_length=1000)
    auth: str = Field(..., min_length=8, max_length=200)
    since: int | None = Field(None, ge=0)


@router.post("/missed", summary="Pushes a device missed (unexpired, after its last seq)")
async def push_missed(
    body: MissedBody, tenant_id: str = Depends(get_current_tenant_id)
) -> dict[str, Any]:
    """race-app's service worker calls this (through the gateway's
    ``/lg-push/missed`` relay) when it reconnects or sees a gap in ``seq``.
    The subscription's endpoint and ``auth`` secret are the credential; 404
    when they match no subscription of this tenant. ``since`` omitted: only
    ``latest`` (nothing is replayed to a new device). Items never carry an
    approval's button tokens: a missed approval opens the Inbox."""
    data = await _service().missed(tenant_id, body.endpoint, body.auth, body.since)
    if data is None:
        raise HTTPException(status_code=404, detail="Unknown subscription")
    return success_response(data=data)


@router.get(
    "/shots/{artifact_id}",
    summary="The screenshot an approval push shows (Android), by its short-lived token",
    response_class=Response,
)
async def push_shot(
    artifact_id: str,
    t: str = Query(..., min_length=1, max_length=200),
    tenant_id: str = Depends(get_current_tenant_id),
) -> Response:
    """The push's ``image`` (services/notifications/approval_push.py): the
    notification fetches it without the owner's key, so the token is the
    credential. It opens only this image, expires with the push's buttons, and
    is never logged. 404 for a wrong, expired or other tenant's token."""
    async with async_session() as session:
        row = await ui_artifacts.shared(session, tenant_id, artifact_id, t)
    if row is None:
        raise HTTPException(status_code=404, detail="Not found")
    return Response(
        content=row.data,
        media_type=row.content_type,
        headers={"Cache-Control": "private, max-age=600"},
    )

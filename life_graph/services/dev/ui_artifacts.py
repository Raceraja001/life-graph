"""Before/after screenshots of a dev task's UI check, kept for review.

The ``ui_geometry`` verifier renders a UI change at phone width on the base
commit ("before") and on the agent's worktree ("after"); :func:`replace`
stores those PNGs as the task's artifacts (table ``dev_task_artifacts``). The
owner sees them on the approval and in the diff view (race-app), through
``GET /kernel/drivers/tasks/{id}/screenshots``. A task keeps only its latest
set: each check replaces the previous one.

One image can also ride on the approval push (Android shows it): :func:`share`
mints a short-lived token for it (only its SHA-256 is stored) and
:func:`shared` redeems it, so the notification can fetch the image without the
owner's API key (race-app relays ``/lg-push/shot/<id>?t=<token>``).

Everything is tenant-scoped; nothing here reads the worktree.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import logging
import secrets
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from sqlalchemy import delete, select

from life_graph.models.db import DevTaskArtifact
from life_graph.storage.database import async_session

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
#: One screenshot may not exceed this (a 390x844 PNG is ~50-200 KB).
MAX_BYTES = 2_000_000
#: A task keeps at most this many screenshots.
MAX_PER_TASK = 12
PHASES = ("before", "after")


@dataclass(frozen=True)
class Shot:
    """One rendered screenshot, as the check produced it."""

    phase: str
    route: str
    width: int
    scheme: str
    png: bytes


def decode_png(b64: str | None) -> bytes | None:
    """The PNG in a base64 string, or None when it is not a PNG within the size cap."""
    if not b64 or len(b64) > MAX_BYTES * 4 // 3 + 8:
        return None
    try:
        raw = base64.b64decode(b64, validate=True)
    except (binascii.Error, ValueError):
        return None
    if not raw.startswith(PNG_MAGIC) or len(raw) > MAX_BYTES:
        return None
    return raw


def _valid(shot: Shot) -> bool:
    return (
        shot.phase in PHASES
        and bool(shot.route)
        and 0 < shot.width <= 4000
        and shot.scheme in ("dark", "light")
        and shot.png.startswith(PNG_MAGIC)
        and len(shot.png) <= MAX_BYTES
    )


async def replace(
    session: AsyncSession, tenant_id: str, task_id: str, shots: list[Shot]
) -> list[str]:
    """Make *shots* the task's screenshots (dropping the previous set); their ids.

    Invalid shots are skipped; at most :data:`MAX_PER_TASK` are kept, "after"
    shots first. The caller commits.
    """
    keep = [s for s in shots if _valid(s)]
    keep.sort(key=lambda s: (s.phase != "after", s.route, s.scheme))
    keep = keep[:MAX_PER_TASK]
    await session.execute(
        delete(DevTaskArtifact).where(
            DevTaskArtifact.tenant_id == tenant_id,
            DevTaskArtifact.task_id == str(task_id),
            DevTaskArtifact.kind == "screenshot",
        )
    )
    ids = []
    for s in keep:
        row = DevTaskArtifact(
            id=uuid.uuid4(),
            tenant_id=tenant_id,
            task_id=str(task_id),
            kind="screenshot",
            phase=s.phase,
            route=s.route[:100],
            width=s.width,
            scheme=s.scheme,
            content_type="image/png",
            data=s.png,
            size_bytes=len(s.png),
            sha256=hashlib.sha256(s.png).hexdigest(),
        )
        session.add(row)
        ids.append(str(row.id))
    return ids


async def store(tenant_id: str, task_id: str, shots: list[Shot]) -> list[str]:
    """:func:`replace` in its own session (the verifier has none). Best-effort:
    a storage failure never fails the check; it returns []."""
    if not tenant_id or not task_id or not shots:
        return []
    try:
        async with async_session() as session:
            ids = await replace(session, tenant_id, task_id, shots)
            await session.commit()
        return ids
    except Exception:  # noqa: BLE001 — review pictures are a nicety, not a gate
        logger.warning("Could not store the UI screenshots of task %s", task_id, exc_info=True)
        return []


def describe(row: DevTaskArtifact) -> dict[str, Any]:
    """What the API lists for one screenshot (no bytes)."""
    return {
        "id": str(row.id),
        "phase": row.phase,
        "route": row.route,
        "width": row.width,
        "scheme": row.scheme,
        "content_type": row.content_type,
        "size_bytes": row.size_bytes,
        "sha256": row.sha256,
        "created_at": row.created_at.isoformat() if row.created_at else None,
    }


async def list_for_task(
    session: AsyncSession, tenant_id: str, task_id: str
) -> list[DevTaskArtifact]:
    rows = (
        await session.execute(
            select(DevTaskArtifact)
            .where(
                DevTaskArtifact.tenant_id == tenant_id,
                DevTaskArtifact.task_id == str(task_id),
                DevTaskArtifact.kind == "screenshot",
            )
            .order_by(DevTaskArtifact.route, DevTaskArtifact.scheme, DevTaskArtifact.phase)
        )
    ).scalars()
    return list(rows)


def pairs(rows: list[DevTaskArtifact]) -> list[dict[str, Any]]:
    """Before/after pairs per route, width and scheme (either side may be missing)."""
    grouped: dict[tuple[str, int, str], dict[str, Any]] = {}
    for row in rows:
        key = (row.route, row.width, row.scheme)
        entry = grouped.setdefault(
            key,
            {
                "route": row.route,
                "width": row.width,
                "scheme": row.scheme,
                "before": None,
                "after": None,
            },
        )
        entry[row.phase] = str(row.id)
    return list(grouped.values())


async def get(
    session: AsyncSession, tenant_id: str, task_id: str, artifact_id: str
) -> DevTaskArtifact | None:
    try:
        pk = uuid.UUID(str(artifact_id))
    except ValueError:
        return None
    row = await session.get(DevTaskArtifact, pk)
    if row is None or row.tenant_id != tenant_id or row.task_id != str(task_id):
        return None
    return row


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


async def push_image(
    session: AsyncSession,
    tenant_id: str,
    task_id: str | None,
    ttl: timedelta,
    *,
    now: datetime | None = None,
) -> tuple[str, str] | None:
    """``(artifact_id, token)`` for the task's "after" phone shot (else its phone
    mockup), or None.

    Prefers the dark render of the first route. The token is minted here and
    only its hash stored; it expires with the push's buttons. The caller commits.
    """
    if not task_id:
        return None
    rows = [r for r in await list_for_task(session, tenant_id, task_id) if r.phase == "after"]
    rows.sort(key=lambda r: (r.scheme != "dark", r.route))
    if not rows:
        # A task waiting on its mockup (services/dev/ui_mockup.py): the phone mockup.
        rows = list(
            (
                await session.execute(
                    select(DevTaskArtifact).where(
                        DevTaskArtifact.tenant_id == tenant_id,
                        DevTaskArtifact.task_id == str(task_id),
                        DevTaskArtifact.kind == "mockup",
                    )
                )
            ).scalars()
        )
        rows.sort(key=lambda r: r.width)
    if not rows:
        return None
    row = rows[0]
    token = secrets.token_urlsafe(24)
    row.share_token_hash = _hash(token)
    row.share_expires_at = (now or datetime.now(UTC)) + ttl
    return str(row.id), token


async def shared(
    session: AsyncSession,
    tenant_id: str,
    artifact_id: str,
    token: str,
    *,
    now: datetime | None = None,
) -> DevTaskArtifact | None:
    """The artifact a push's image token opens, or None (wrong, expired, other tenant)."""
    if not token or len(token) > 200:
        return None
    try:
        pk = uuid.UUID(str(artifact_id))
    except ValueError:
        return None
    row = await session.get(DevTaskArtifact, pk)
    if row is None or row.tenant_id != tenant_id or not row.share_token_hash:
        return None
    if not secrets.compare_digest(row.share_token_hash, _hash(token)):
        return None
    expires = row.share_expires_at
    if expires is None:
        return None
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=UTC)
    if expires <= (now or datetime.now(UTC)):
        return None
    return row

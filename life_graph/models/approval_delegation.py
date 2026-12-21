"""Owner-granted approval delegations (services/approval_delegation.py).

A row lets one named non-owner service key (an agent such as Claude Code)
decide one kind of approval on the owner's behalf, but only when the
server-checked conditions in ``conditions`` hold. Only the owner creates or
revokes one (api/approvals.py). Rows are never deleted: a revoked or expired
rule stays as the record of what was allowed when.

Migration 083 creates the table. Tenant-scoped (CHARTER invariant 4).
"""

from __future__ import annotations

import uuid
from datetime import datetime  # noqa: TC003

from sqlalchemy import DateTime, Index, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from life_graph.models.base import Base, _utcnow


class ApprovalDelegation(Base):
    """One delegation rule: which key may decide which approvals, and when."""

    __tablename__ = "approval_delegations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[str] = mapped_column(String(64), nullable=False)
    # The approval kind it covers (services/approval_delegation.DELEGABLE_KINDS).
    kind: Mapped[str] = mapped_column(String(40), nullable=False)
    # The delegate's key label, as api/approval_identity.key_label gives it.
    delegate: Mapped[str] = mapped_column(String(64), nullable=False)
    # A display name for the audit trail ("claude").
    name: Mapped[str] = mapped_column(String(40), nullable=False)
    conditions: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default="{}")
    created_by: Mapped[str] = mapped_column(String(128), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revoked_by: Mapped[str | None] = mapped_column(String(128), nullable=True)

    __table_args__ = (Index("ix_approval_delegations_tenant", "tenant_id"),)

"""Dispatch step 4m: mockup-first for larger UI tasks (services/dev/ui_mockup.py).

Runs in the fresh worktree right after the triage gate (step 4t), before the driver
implements anything. Outcomes, kept in ``properties.ui_mockup`` on the task row:

* not wanted (small UI change, not a UI task, ``mockup_first: false``) -> nothing changes;
* wanted, but the project's design system cannot export a page -> ``unavailable`` with
  why, and the task proceeds exactly as before ("mockup unavailable");
* wanted and available -> the driver writes one mockup page, the sandbox renders and
  screenshots it, a ``ui_mockup`` approval is filed with the phone and desktop shots,
  and the task parks (``park.reason = "ui_mockup"``, released only by the owner's
  decision: services/approvals.py). The path follows ``design_system.kind``: Astryx
  exports the page to one offline file (services/dev/ui_mockup.py); every other kind
  gets a static preview page rendered and checked by the project's own dev server, in
  dark and light (services/dev/ui_mockup_preview.py);
* the owner rejected it once (``revise``) -> a new mockup with their reason;
* approved -> the implementation run gets the approved mockup (Astryx: source restored
  from the exported file with ``astryx experimental import``; preview: the page itself,
  put back in the worktree as the reference and removed before the change is verified
  and lands), plus its landmarks, in its packet, and ``ui_geometry`` compares the result
  with the mockup's landmarks;
* the mockup could not be made (the run failed, the export was refused) -> ``failed``
  with why; the worktree is reset and the task proceeds as before.
"""

from __future__ import annotations

import logging
import subprocess
import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from life_graph.core.events import EventType
from life_graph.drivers.base import DriverResult
from life_graph.models.db import AgentTask, Approval
from life_graph.services.dev import task_events, ui_mockup, ui_mockup_preview

if TYPE_CHECKING:
    from life_graph.drivers.dispatcher import _DispatchRun

logger = logging.getLogger(__name__)

_HARDENED_GIT = ["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null"]


def park_result(state: dict[str, Any], error: str) -> DriverResult:
    """The dispatch's result for a task parked on its mockup approval."""
    return DriverResult(
        success=False,
        error=error,
        metadata={
            "park": {
                "reason": ui_mockup.PARK_REASON,
                # Only the owner's decision on the approval releases it, never the clock.
                "awaits_answer": True,
                "resume_at": None,
                "approval_id": state.get("approval_id"),
            },
            "ui_mockup": ui_mockup.view(state),
        },
    )


def approval_detail(state: dict[str, Any], why: str) -> str:
    """The approval's ``detail``: every surface shows it, so it says what is asked."""
    rev = int(state.get("revision") or 0)
    attached = (
        "Phone (390px) and desktop (1440px) screenshots are attached, dark and light; the "
        "preview page was rendered by the app's own dev server."
        if state.get("path") == ui_mockup.PATH_PREVIEW
        else "Phone (390px) and desktop (1440px) screenshots are attached, with the mockup file."
    )
    lines = [
        f"A mockup of this UI change, made with the project's design system ({why}).",
        attached,
        "Approve and the agent builds it to match. Reject with a reason and it makes "
        + (
            "one more mockup."
            if rev < ui_mockup.MAX_REVISIONS
            else "no more: the task is dismissed."
        ),
        "Only the owner decides this one; delegates cannot.",
    ]
    if rev:
        lines.insert(1, f"Revision {rev}: your earlier reason was: {state.get('reason')}")
    checks = state.get("checks") or {}
    if checks.get("line"):
        lines.append(str(checks["line"]))
        lines.extend(f"- {f}" for f in (checks.get("findings") or [])[:5])
    warnings = (state.get("export") or {}).get("warnings") or []
    if warnings:
        lines.append(f"Export warnings: {'; '.join(str(w)[:120] for w in warnings[:3])}")
    return "\n".join(lines)


class MockupMixin:
    """Step 4m for TaskDispatcher (see module docstring)."""

    _session_factory: Any

    async def _save_mockup_state(self, run: _DispatchRun, state: dict[str, Any]) -> None:
        """Write ``properties.ui_mockup`` on the row, best-effort."""
        try:
            async with self._session_factory() as session:
                task = (
                    await session.execute(
                        select(AgentTask)
                        .where(
                            AgentTask.id == uuid.UUID(str(run.task_id)),
                            AgentTask.tenant_id == run.tenant_id,
                        )
                        .with_for_update()
                    )
                ).scalar_one_or_none()
                if task is None:
                    return
                task.properties = {**(task.properties or {}), "ui_mockup": state}
                await session.commit()
        except Exception:  # noqa: BLE001 - the task event still says it
            logger.warning("mockup: could not save the state on %s", run.task_id, exc_info=True)

    def _mockup_event(self, run: _DispatchRun, text: str, **data: Any) -> None:
        task_events.emit(
            run.tenant_id, run.task_id, "mockup", text, data=data or None, source="dispatcher"
        )

    def _sandbox_ctx(self, run: _DispatchRun) -> dict[str, Any]:
        # The project's sandbox settings (all sandbox_*), from the registry, as triage does.
        ctx = run.packet.project_context or {}
        return {k: v for k, v in ctx.items() if str(k).startswith("sandbox_")}

    def _preview_ctx(self, run: _DispatchRun) -> dict[str, Any]:
        # The preview path also renders with the registry's ui_recipe and checks its tokens.
        ctx = run.packet.project_context or {}
        return {
            **self._sandbox_ctx(run),
            "ui_recipe": ctx.get("ui_recipe"),
            "design_system": ctx.get("design_system"),
            "house_rules": ctx.get("house_rules"),
        }

    def _drop_mockup_reference(self, run: _DispatchRun) -> None:
        """Remove the approved preview page put back as the build's reference, so it is
        neither verified nor landed (preview path). Idempotent; best-effort."""
        rel = getattr(run, "mockup_reference", None)
        if not rel or run.workdir is None:
            return
        page = run.workdir / rel
        try:
            if page.is_file():
                page.unlink()
                self._mockup_event(run, f"removed the mockup reference {rel} before landing")
            folder = page.parent
            if folder.is_dir() and not any(folder.iterdir()):
                folder.rmdir()
        except OSError:
            logger.warning("mockup: could not remove the reference %s", page, exc_info=True)

    def _reset_worktree(self, run: _DispatchRun) -> None:
        """Drop whatever the mockup round wrote, so the implementation starts clean."""
        if run.worktree is None:
            return
        for args in (["reset", "-q", "--hard", "HEAD"], ["clean", "-fdq"]):
            try:
                subprocess.run(
                    [*_HARDENED_GIT, *args], cwd=str(run.workdir), capture_output=True, timeout=60
                )
            except Exception:  # noqa: BLE001
                logger.warning("mockup: could not reset %s", run.workdir, exc_info=True)

    async def _mockup_gate(self, run: _DispatchRun) -> bool:
        """Step 4m. True when the run must stop here (parked on the mockup approval)."""
        if run.continuation_round or run.seed or run.handoff or run.spec_first:
            return False
        if run.worktree is None or run.task_type not in ("code", "code_change"):
            return False
        props = await self._task_properties(run)  # type: ignore[attr-defined]
        if props is None or props.get("_unreadable"):
            return False
        state = dict(props.get("ui_mockup") or {})
        current = state.get("state")
        if current == ui_mockup.APPROVED:
            await self._use_approved_mockup(run, state)
            return False
        if current in (ui_mockup.UNAVAILABLE, ui_mockup.FAILED, ui_mockup.DISMISSED):
            return False  # decided once for this task; proceeds as before
        if current == ui_mockup.PENDING:
            # Released without a decision ("resume now"): the approval still waits.
            self._mockup_event(run, "mockup still waiting for the owner's decision")
            run.result = park_result(state, "Waiting for the owner to decide the UI mockup")
            run.mockup_halted = True
            return True
        why = ui_mockup.wants_mockup(
            props, run.instruction, (run.packet.project_context or {}).get("mockup_first")
        )
        if current == ui_mockup.REVISE:
            why = state.get("why") or "the owner asked for a revision"
        elif why is None:
            return False
        ctx = run.packet.project_context or {}
        ds, missing = ui_mockup.availability(ctx.get("design_system"), ctx.get("ui_recipe"))
        entry = None
        if ds is not None and ui_mockup.path_of(ds) == ui_mockup.PATH_PREVIEW:
            entry, missing = ui_mockup_preview.app_entry(run.workdir, ds)
            if entry is None:
                ds = None
        if ds is None:
            record = {"state": ui_mockup.UNAVAILABLE, "why": f"mockup unavailable: {missing}"}
            await self._save_mockup_state(run, {**state, **record, "wanted": why})
            self._mockup_event(run, record["why"], wanted=why)
            return False
        return await self._make_mockup(run, state, ds, str(why), entry)

    async def _make_mockup(
        self,
        run: _DispatchRun,
        state: dict[str, Any],
        ds: dict[str, str],
        why: str,
        entry: ui_mockup_preview.AppEntry | None = None,
    ) -> bool:
        path = ui_mockup.path_of(ds)
        revision = int(state.get("revision") or 0)
        original = run.packet.instruction
        again = state if state.get("state") == ui_mockup.REVISE else None
        if path == ui_mockup.PATH_PREVIEW and entry is not None:
            page = ui_mockup_preview.page_path(ds, run.task_id, entry)
            run.packet.instruction = ui_mockup_preview.preview_instruction(
                original, ds, page, entry, again
            )
        else:
            page = ui_mockup.page_path(ds, run.task_id)
            run.packet.instruction = ui_mockup.mockup_instruction(original, ds, page, again)
        self._mockup_event(
            run, f"making a mockup first: {why}", page=page, revision=revision, path=path
        )
        try:
            result, _ = await self._drive(  # type: ignore[attr-defined]
                run, run.driver, run.packet, run.workdir, attempt=1, book_first=True
            )
            await self._book_spend(run, result, governor_too=True)  # type: ignore[attr-defined]
        finally:
            run.packet.instruction = original
        rendered, error = None, ""
        if not result.success:
            error = f"the mockup run failed: {(result.error or 'no reason given')[:300]}"
        else:
            title = (run.instruction.strip().splitlines() or ["Mockup"])[0][:80]
            await self._end_transaction(run.session)  # type: ignore[attr-defined]
            if path == ui_mockup.PATH_PREVIEW and entry is not None:
                rendered, error = await ui_mockup_preview.render(
                    run.workdir, self._preview_ctx(run), ds, entry, page, title, run.task_id
                )
            else:
                rendered, error = await ui_mockup.render(
                    run.workdir, self._sandbox_ctx(run), ds, page, title
                )
        source = None
        if rendered is not None:
            try:
                source = (run.workdir / page).read_text(encoding="utf-8")[
                    : ui_mockup.MAX_SOURCE_CHARS * 2
                ]
            except OSError:
                source = None
        self._reset_worktree(run)
        if rendered is None:
            record = {**state, "state": ui_mockup.FAILED, "why": f"mockup unavailable: {error}"}
            await self._save_mockup_state(run, record)
            self._mockup_event(run, record["why"])
            logger.info("Task %s: no mockup (%s); proceeding", run.task_id, error)
            return False
        record = {
            **{k: v for k, v in state.items() if k in ("reason", "reasons")},
            "state": ui_mockup.PENDING,
            "why": why,
            "path": path,
            "revision": revision,
            "page": page,
            "landmarks": rendered.landmarks,
            "export": rendered.export,
            "checks": rendered.checks,
            "source": source,
            "made_at": datetime.now(UTC).isoformat(),
        }
        try:
            approval = await self._file_mockup_approval(run, record, rendered)
        except Exception as exc:  # noqa: BLE001 - nothing to approve: proceed as before
            logger.warning("Task %s: filing the mockup failed", run.task_id, exc_info=True)
            failed = {**state, "state": ui_mockup.FAILED, "why": f"mockup unavailable: {exc}"}
            await self._save_mockup_state(run, failed)
            return False
        self._mockup_event(
            run, "mockup ready: waiting for the owner", approval_id=approval["approval_id"]
        )
        await self._emit(  # type: ignore[attr-defined]
            EventType.APPROVAL_FILED,
            {
                "tenant_id": run.tenant_id,
                "kind": ui_mockup.APPROVAL_KIND,
                "approval_id": approval["approval_id"],
                "title": approval["title"],
                "detail": approval["detail"],
            },
        )
        run.result = park_result(
            approval["state"], "Waiting for the owner to approve the UI mockup"
        )
        run.mockup_halted = True
        return True

    async def _file_mockup_approval(
        self, run: _DispatchRun, record: dict[str, Any], rendered: ui_mockup.Render
    ) -> dict[str, Any]:
        """Store the artifacts, file the approval and save the state in one transaction."""
        title_line = (run.instruction.strip().splitlines() or ["UI change"])[0]
        async with self._session_factory() as session:
            ids = await ui_mockup.store(session, run.tenant_id, run.task_id, rendered)
            task = (
                await session.execute(
                    select(AgentTask)
                    .where(
                        AgentTask.id == uuid.UUID(str(run.task_id)),
                        AgentTask.tenant_id == run.tenant_id,
                    )
                    .with_for_update()
                )
            ).scalar_one()
            props = dict(task.properties or {})
            project_id = str(task.project_id) if getattr(task, "project_id", None) else None
            state = {**record, "artifacts": ids}
            detail = approval_detail(state, str(record["why"]))
            appr = Approval(
                tenant_id=run.tenant_id,
                kind=ui_mockup.APPROVAL_KIND,
                title=f"Approve the mockup: {title_line[:100]}",
                detail=detail,
                source="driver_mockup",
                source_ref=str(run.task_id),
                payload={
                    "task_id": str(run.task_id),
                    "project_id": project_id,
                    "revision": record["revision"],
                    "max_revisions": ui_mockup.MAX_REVISIONS,
                    "why": record["why"],
                    "page": record["page"],
                    # The card's phone/desktop pair, in the primary scheme.
                    "screenshots": [
                        {"id": ids["shots"][str(w)], "width": w, "scheme": ui_mockup.SCHEME}
                        for w in ui_mockup.WIDTHS
                    ],
                    # The same at every scheme rendered (the preview path adds light).
                    "screenshots_all": [
                        {"id": ids["shots"][str(w)], "width": w, "scheme": ui_mockup.SCHEME}
                        for w in ui_mockup.WIDTHS
                    ]
                    + [
                        {"id": sid, "width": int(w), "scheme": scheme}
                        for scheme, by_w in (ids.get("schemes") or {}).items()
                        for w, sid in by_w.items()
                    ],
                    "html_id": ids["html"],
                    "path": record.get("path") or ui_mockup.PATH_ASTRYX,
                    **({"checks": record["checks"]} if record.get("checks") else {}),
                    "owner_only": True,
                },
            )
            session.add(appr)
            await session.flush()
            state["approval_id"] = str(appr.id)
            task.properties = {**props, "ui_mockup": state}
            await session.commit()
        return {"approval_id": str(appr.id), "title": appr.title, "detail": detail, "state": state}

    async def _use_approved_mockup(self, run: _DispatchRun, state: dict[str, Any]) -> None:
        """Put the approved mockup in the packet and hand its landmarks to ui_geometry."""
        if state.get("path") == ui_mockup.PATH_PREVIEW:
            self._use_approved_preview(run, state)
            return
        source, info = None, {}
        ds, _ = ui_mockup.availability((run.packet.project_context or {}).get("design_system"))
        if ds is not None and ui_mockup.path_of(ds) == ui_mockup.PATH_ASTRYX:
            try:
                async with self._session_factory() as session:
                    html = await ui_mockup.html_of(session, run.tenant_id, run.task_id)
                if html:
                    await self._end_transaction(run.session)  # type: ignore[attr-defined]
                    source, info = await ui_mockup.restore_source(
                        run.workdir, self._sandbox_ctx(run), ds, html
                    )
            except Exception:  # noqa: BLE001 - the stored copy below still serves
                logger.warning("mockup: import of the approved file failed", exc_info=True)
        restored = source is not None
        source = source or state.get("source")
        run.packet.instruction += ui_mockup.approved_block(state, source)
        run.mockup_landmarks = (state.get("landmarks") or {}).get(str(ui_mockup.PHONE)) or None
        self._mockup_event(
            run,
            "building from the approved mockup"
            + (" (restored with astryx import)" if restored else " (stored copy)"),
            restored=restored,
            **({"edited": info.get("edited")} if "edited" in info else {}),
        )

    def _use_approved_preview(self, run: _DispatchRun, state: dict[str, Any]) -> None:
        """Preview path: the approved page goes back into the worktree as the build's
        reference (removed before the change is verified and lands) and into the packet."""
        source, page = state.get("source"), str(state.get("page") or "")
        restored = False
        if source and page and run.workdir is not None and not page.startswith(("/", "~")):
            target = run.workdir / page
            try:
                if ".." not in page and not target.exists():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(str(source), encoding="utf-8")
                    run.mockup_reference = page
                    restored = True
            except OSError:
                logger.warning("mockup: could not restore the preview %s", page, exc_info=True)
        run.packet.instruction += ui_mockup.approved_block(state, source, reference=restored)
        run.mockup_landmarks = (state.get("landmarks") or {}).get(str(ui_mockup.PHONE)) or None
        self._mockup_event(
            run,
            "building from the approved mockup"
            + (f" (preview page restored at {page} as the reference)" if restored else ""),
            restored=restored,
        )

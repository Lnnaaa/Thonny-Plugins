"""Integrasi dengan Thonny: menangkap state editor/runner lalu mengirimnya ke worker."""

from __future__ import annotations

import logging
import os
import time
import tkinter as tk
from typing import TYPE_CHECKING, Any, Optional

from .activity import EditorSnapshot, Phase, build_activity
from .constants import CLIENT_ID, OPTION_PREFIX
from .presence import PresenceWorker
from .settings import PresenceSettings

if TYPE_CHECKING:
    from thonny.workbench import Workbench

logger = logging.getLogger(__name__)

REFRESH_DEBOUNCE_MS = 750
FOCUS_POLL_MS = 5_000
SYNC_POLL_MS = 1_000
_RUN_COMMANDS = {"run"}
_DEBUG_COMMANDS = {"debug", "fastdebug"}

_controller: Optional["DiscordPresenceController"] = None


def get_controller() -> Optional["DiscordPresenceController"]:
    return _controller


def set_controller(controller: Optional["DiscordPresenceController"]) -> None:
    global _controller
    _controller = controller


def _command_name(command: Any) -> str:
    name = getattr(command, "name", None)
    if name is None and hasattr(command, "get"):
        name = command.get("name")
    return name.lower() if isinstance(name, str) else ""


class DiscordPresenceController:
    def __init__(self, workbench: "Workbench") -> None:
        self._workbench = workbench
        self._worker = PresenceWorker(CLIENT_ID)
        self._phase = Phase.EDITING
        self._start_timestamp: Optional[int] = None
        self._refresh_job: Optional[str] = None
        self._poll_job: Optional[str] = None
        self._sync_job: Optional[str] = None
        self._unfocused_since: Optional[float] = None
        self._idle_cleared = False
        self._active = False
        self._closing = False

    # -- lifecycle ----------------------------------------------------------------

    def install(self) -> None:
        """Dipanggil setelah WorkbenchReady, saat editor notebook sudah ada."""
        wb = self._workbench
        wb.get_editor_notebook().bind("<<NotebookTabChanged>>", self._on_editor_event, True)
        wb.bind_class("EditorCodeViewText", "<<TextChange>>", self._on_editor_event, True)
        wb.bind("CommandAccepted", self._on_command_accepted, True)
        wb.bind("ToplevelResponse", self._on_program_finished, True)
        wb.bind("BackendTerminated", self._on_program_finished, True)
        wb.bind("WorkbenchClose", self._on_close, True)
        if self.settings.enabled:
            self.enable()
        self._sync_job = wb.after(SYNC_POLL_MS, self._sync_enabled)

    @property
    def settings(self) -> PresenceSettings:
        return PresenceSettings.from_getter(
            lambda name: self._workbench.get_option(OPTION_PREFIX + name)
        )

    def enable(self) -> None:
        if self._active:
            return
        self._active = True
        self._start_timestamp = int(time.time())
        self._worker.start()
        self._schedule_poll()
        self.request_refresh()

    def disable(self) -> None:
        if not self._active:
            return
        self._active = False
        self._cancel_jobs()
        self._idle_cleared = False
        self._unfocused_since = None
        self._worker.stop()  # clear presence, tutup koneksi, hentikan thread

    def reconnect(self) -> None:
        if not self._active:
            return
        self._worker.reconnect()
        self.request_refresh()

    def reload_settings(self) -> None:
        """Dipanggil setelah dialog opsi di-OK: terapkan enable/disable dan segarkan presence."""
        if self.settings.enabled:
            self.enable()
            self.request_refresh()
        else:
            self.disable()

    def _sync_enabled(self) -> None:
        """Samakan status aktif dengan option 'enabled' (pola Autosave)."""
        self._sync_job = None
        try:
            wanted = self.settings.enabled
            if wanted and not self._active:
                self.enable()
            elif not wanted and self._active:
                self.disable()
        except Exception:
            logger.exception("Discord RPC: sinkronisasi toggle gagal")
        finally:
            if not self._closing:
                self._sync_job = self._workbench.after(SYNC_POLL_MS, self._sync_enabled)

    def shutdown(self) -> None:
        self._closing = True
        self._active = False
        self._cancel_jobs()
        if self._sync_job is not None:
            try:
                self._workbench.after_cancel(self._sync_job)
            except tk.TclError:
                logger.debug("after_cancel sync gagal", exc_info=True)
            self._sync_job = None
        self._worker.stop()

    # -- event handlers -----------------------------------------------------------

    def _on_editor_event(self, _event: Optional[tk.Event] = None) -> None:
        self.request_refresh()

    def _on_command_accepted(self, event: Any) -> None:
        name = _command_name(getattr(event, "command", None))
        if name in _DEBUG_COMMANDS:
            self._phase = Phase.DEBUGGING
        elif name in _RUN_COMMANDS:
            self._phase = Phase.RUNNING
        else:
            return
        self.request_refresh()

    def _on_program_finished(self, _event: Optional[Any] = None) -> None:
        if self._phase is not Phase.EDITING:
            self._phase = Phase.EDITING
            self.request_refresh()

    def _on_close(self, _event: Optional[Any] = None) -> None:
        self.shutdown()

    # -- refresh & idle -----------------------------------------------------------

    def request_refresh(self) -> None:
        if not self._active or self._idle_cleared or self._refresh_job is not None:
            return
        self._refresh_job = self._workbench.after(REFRESH_DEBOUNCE_MS, self._refresh_now)

    def _refresh_now(self) -> None:
        self._refresh_job = None
        if not self._active or self._idle_cleared:
            return
        try:
            snapshot = self._capture_snapshot()
        except tk.TclError:
            logger.debug("Widget editor sudah dihancurkan saat refresh", exc_info=True)
            return
        if self._start_timestamp is None:
            self._start_timestamp = int(time.time())
        self._worker.submit(build_activity(snapshot, self._phase, self.settings, self._start_timestamp))

    def _capture_snapshot(self) -> Optional[EditorSnapshot]:
        editor = self._workbench.get_editor_notebook().get_current_editor()
        if editor is None:
            return None
        text = editor.get_text_widget()
        line, column = (int(part) for part in text.index("insert").split("."))
        total_lines = int(text.index("end-1c").split(".")[0])
        path = editor.get_filename()
        size = 0
        if self.settings.uses_file_size:
            size = self._file_size(path, editor)
        return EditorSnapshot(
            file_path=path,
            current_line=line,
            current_column=column + 1,
            total_lines=total_lines,
            file_size_bytes=size,
        )

    @staticmethod
    def _file_size(path: Optional[str], editor: Any) -> int:
        if path:
            try:
                return os.stat(path).st_size
            except OSError:
                pass
        return len(editor.get_content().encode("utf-8"))

    def _schedule_poll(self) -> None:
        if self._poll_job is None:
            self._poll_job = self._workbench.after(FOCUS_POLL_MS, self._poll_focus)

    def _poll_focus(self) -> None:
        self._poll_job = None
        if not self._active:
            return
        timeout = self.settings.idle_timeout
        if timeout > 0:
            if self._has_focus():
                self._unfocused_since = None
                if self._idle_cleared:
                    self._idle_cleared = False
                    self._start_timestamp = int(time.time())
                    self.request_refresh()
            else:
                now = time.monotonic()
                if self._unfocused_since is None:
                    self._unfocused_since = now
                elif now - self._unfocused_since >= timeout and not self._idle_cleared:
                    self._idle_cleared = True
                    self._start_timestamp = None
                    self._worker.submit(None)
        self._schedule_poll()

    def _has_focus(self) -> bool:
        try:
            return self._workbench.focus_displayof() is not None
        except (KeyError, tk.TclError):  # widget popdown ttk tidak terdaftar di nametowidget
            return True

    def _cancel_jobs(self) -> None:
        # Sengaja tidak membatalkan _sync_job: polling toggle harus tetap hidup saat RPC mati.
        for job in (self._refresh_job, self._poll_job):
            if job is not None:
                try:
                    self._workbench.after_cancel(job)
                except tk.TclError:
                    logger.debug("after_cancel gagal", exc_info=True)
        self._refresh_job = None
        self._poll_job = None
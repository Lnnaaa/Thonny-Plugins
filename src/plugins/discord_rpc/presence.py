"""Worker thread yang membungkus pypresence: koneksi, throttle, dan reconnect.

Seluruh I/O Discord berjalan di thread terpisah agar mainloop Tk tidak pernah
terblokir. Modul ini tidak bergantung pada Thonny/Tk.
"""

from __future__ import annotations

import asyncio
import logging
import threading
import time
from enum import Enum
from typing import Callable, Mapping, Optional, Protocol

from .constants import MIN_UPDATE_INTERVAL_SECONDS, RECONNECT_DELAY_SECONDS

logger = logging.getLogger(__name__)


class ConnectionStatus(Enum):
    DISCONNECTED = "disconnected"
    CONNECTED = "connected"


class PresenceBackend(Protocol):
    def connect(self) -> None: ...

    def update(self, payload: Mapping[str, object]) -> None: ...

    def clear(self) -> None: ...

    def close(self) -> None: ...


class PypresenceBackend:
    """Adapter tipis ke ``pypresence.Presence`` dengan event loop milik thread worker."""

    def __init__(self, client_id: str) -> None:
        from pypresence import Presence  # impor lambat: plugin tetap termuat tanpa dependensi

        self._loop = asyncio.new_event_loop()
        self._presence = Presence(client_id, loop=self._loop)

    def connect(self) -> None:
        self._presence.connect()

    def update(self, payload: Mapping[str, object]) -> None:
        self._presence.update(**payload)

    def clear(self) -> None:
        self._presence.clear()

    def close(self) -> None:
        try:
            self._presence.close()
        finally:
            self._loop.close()


BackendFactory = Callable[[str], PresenceBackend]


class PresenceWorker:
    """Menerima payload terbaru (coalescing) dan mengirimnya dengan batas laju."""

    def __init__(
        self,
        client_id: str,
        backend_factory: BackendFactory = PypresenceBackend,
        min_interval: float = MIN_UPDATE_INTERVAL_SECONDS,
        reconnect_delay: float = RECONNECT_DELAY_SECONDS,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._client_id = client_id
        self._backend_factory = backend_factory
        self._min_interval = min_interval
        self._reconnect_delay = reconnect_delay
        self._clock = clock

        self._cond = threading.Condition()
        self._pending: Optional[dict[str, object]] = None
        self._has_pending = False
        self._reconnect_requested = False
        self._stopping = False
        self._thread: Optional[threading.Thread] = None
        self._status = ConnectionStatus.DISCONNECTED

    @property
    def status(self) -> ConnectionStatus:
        return self._status

    def start(self) -> None:
        with self._cond:
            if self._thread is not None and self._thread.is_alive():
                return
            self._stopping = False
            self._pending = None
            self._has_pending = False
            self._reconnect_requested = False
            self._thread = threading.Thread(
                target=self._run, name="thonny-discord-rpc", daemon=True
            )
            self._thread.start()

    def stop(self, timeout: float = 2.0) -> None:
        with self._cond:
            self._stopping = True
            self._cond.notify_all()
            thread = self._thread
        if thread is not None:
            thread.join(timeout)

    def submit(self, payload: Optional[Mapping[str, object]]) -> None:
        """Antrikan payload terbaru; ``None`` berarti hapus presence. Payload lama tertimpa."""
        with self._cond:
            self._pending = dict(payload) if payload is not None else None
            self._has_pending = True
            self._cond.notify_all()

    def reconnect(self) -> None:
        with self._cond:
            self._reconnect_requested = True
            self._cond.notify_all()

    # -- internal -----------------------------------------------------------------

    def _run(self) -> None:
        backend: Optional[PresenceBackend] = None
        last_sent_at = float("-inf")
        retry_at = 0.0
        try:
            while True:
                with self._cond:
                    while True:
                        if self._stopping:
                            return
                        if self._reconnect_requested:
                            self._reconnect_requested = False
                            retry_at = 0.0
                            last_sent_at = float("-inf")
                            self._close(backend)
                            backend = None
                        if not self._has_pending:
                            self._cond.wait()
                            continue
                        ready_at = last_sent_at + self._min_interval if backend else retry_at
                        delay = ready_at - self._clock()
                        if delay <= 0:
                            break
                        self._cond.wait(delay)
                    payload = self._pending
                    self._has_pending = False
                    self._pending = None

                if backend is None:
                    if payload is None:
                        continue  # tidak ada yang perlu dihapus jika belum terhubung
                    backend = self._connect()
                    if backend is None:
                        retry_at = self._clock() + self._reconnect_delay
                        self._requeue(payload)
                        continue

                if self._send(backend, payload):
                    last_sent_at = self._clock()
                else:
                    self._close(backend)
                    backend = None
                    retry_at = self._clock() + self._reconnect_delay
                    if payload is not None:
                        self._requeue(payload)
        finally:
            self._close(backend, clear_first=True)

    def _requeue(self, payload: dict[str, object]) -> None:
        with self._cond:
            if not self._has_pending:  # payload yang lebih baru tidak boleh tertimpa
                self._pending = payload
                self._has_pending = True

    def _connect(self) -> Optional[PresenceBackend]:
        try:
            backend = self._backend_factory(self._client_id)
            backend.connect()
        except Exception as error:  # pypresence melempar DiscordNotFound/InvalidPipe/OSError, dll.
            logger.info("Discord RPC: koneksi gagal (%s)", error)
            self._status = ConnectionStatus.DISCONNECTED
            return None
        logger.info("Discord RPC: terhubung")
        self._status = ConnectionStatus.CONNECTED
        return backend

    def _send(self, backend: PresenceBackend, payload: Optional[Mapping[str, object]]) -> bool:
        try:
            if payload is None:
                backend.clear()
            else:
                backend.update(payload)
        except Exception as error:  # koneksi putus atau Discord menolak payload
            logger.warning("Discord RPC: gagal mengirim presence (%s)", error)
            return False
        return True

    def _close(self, backend: Optional[PresenceBackend], clear_first: bool = False) -> None:
        self._status = ConnectionStatus.DISCONNECTED
        if backend is None:
            return
        if clear_first:
            try:
                backend.clear()
            except Exception as error:  # best effort saat shutdown
                logger.debug("Discord RPC: clear saat shutdown gagal (%s)", error)
        try:
            backend.close()
        except Exception as error:
            logger.debug("Discord RPC: close gagal (%s)", error)


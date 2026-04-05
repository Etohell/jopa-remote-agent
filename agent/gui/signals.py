from __future__ import annotations

import asyncio

from PySide6.QtCore import QThread, Signal

from agent.runtime import AgentRuntime, RuntimeSnapshot


class RuntimeThread(QThread):
    log_message = Signal(str, str)
    snapshot_changed = Signal(object)

    def __init__(self, runtime: AgentRuntime) -> None:
        super().__init__()
        self._runtime = runtime
        self._runtime.set_callbacks(
            log_callback=self._handle_log,
            status_callback=self._handle_status,
        )

    def request_stop(self) -> None:
        self._runtime.request_stop()

    def run(self) -> None:
        asyncio.run(self._runtime.run())

    def _handle_log(self, level: str, message: str) -> None:
        self.log_message.emit(level, message)

    def _handle_status(self, snapshot: RuntimeSnapshot) -> None:
        self.snapshot_changed.emit(snapshot)

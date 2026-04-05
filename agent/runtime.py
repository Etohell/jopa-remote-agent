from __future__ import annotations

import asyncio
import json
import logging
import threading
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

import httpx

from agent.client import BackendClient
from agent.config import (
    DEFAULT_CONFIG_PATH,
    AgentConfig,
    default_config,
    load_config,
    load_or_create_config,
    pending_result_path,
    save_config,
)
from agent.runner import TaskRunner
from agent.utils.files import atomic_write_json
from agent.utils.network import primary_ip_address
from agent.utils.system import hostname, os_type

LOGGER = logging.getLogger("agent.runtime")

RUNTIME_STATE_IDLE = "idle"
RUNTIME_STATE_REGISTERING = "registering"
RUNTIME_STATE_RUNNING = "running"
RUNTIME_STATE_STOPPING = "stopping"
RUNTIME_STATE_STOPPED = "stopped"
RUNTIME_STATE_ERROR = "error"

RuntimeLogCallback = Callable[[str, str], None]
RuntimeStatusCallback = Callable[["RuntimeSnapshot"], None]


@dataclass(slots=True)
class RuntimeSnapshot:
    state: str = RUNTIME_STATE_IDLE
    connection_status: str = "idle"
    token_present: bool = False
    auto_start: bool = False
    pending_result_present: bool = False
    last_heartbeat_at: str | None = None
    last_error: str | None = None
    hostname: str = ""
    agent_name: str | None = None
    server_url: str = ""
    poll_interval: int = 5


class AgentRuntime:
    def __init__(
        self,
        config_path: Path = DEFAULT_CONFIG_PATH,
        *,
        log_callback: RuntimeLogCallback | None = None,
        status_callback: RuntimeStatusCallback | None = None,
    ) -> None:
        self.config_path = config_path
        self._runner = TaskRunner()
        self._stop_requested = threading.Event()
        self._log_callback = log_callback
        self._status_callback = status_callback
        self._config: AgentConfig | None = None
        self._snapshot = RuntimeSnapshot(
            hostname=hostname(),
            agent_name=hostname(),
            server_url=default_config().server_url,
            poll_interval=default_config().poll_interval,
        )

    @property
    def snapshot(self) -> RuntimeSnapshot:
        return replace(self._snapshot)

    @property
    def config(self) -> AgentConfig | None:
        return self._config

    def set_callbacks(
        self,
        *,
        log_callback: RuntimeLogCallback | None = None,
        status_callback: RuntimeStatusCallback | None = None,
    ) -> None:
        self._log_callback = log_callback
        self._status_callback = status_callback

    def load_current_config(self, *, create_if_missing: bool = True) -> AgentConfig:
        config = load_or_create_config(self.config_path) if create_if_missing else load_config(self.config_path)
        self._refresh_snapshot_from_config(config)
        self._emit_log("INFO", f"Config loaded from {self.config_path}")
        return config

    def save_current_config(self, config: AgentConfig) -> AgentConfig:
        normalized = config.normalized()
        save_config(normalized, self.config_path)
        self._refresh_snapshot_from_config(normalized)
        self._emit_log("INFO", f"Config saved to {self.config_path}")
        return normalized

    def preview_config(self, config: AgentConfig) -> AgentConfig:
        normalized = config.normalized()
        self._refresh_snapshot_from_config(normalized)
        return normalized

    def request_stop(self) -> None:
        if self._snapshot.state in {RUNTIME_STATE_IDLE, RUNTIME_STATE_STOPPED, RUNTIME_STATE_ERROR}:
            self._emit_log("WARNING", "Stop requested while runtime is not running")
            return

        if self._snapshot.state != RUNTIME_STATE_STOPPING:
            self._snapshot.state = RUNTIME_STATE_STOPPING
            self._snapshot.connection_status = "stopping"
            self._emit_status()
            self._emit_log("INFO", "Stop requested")
        self._stop_requested.set()

    async def run(self) -> None:
        if self._snapshot.state in {RUNTIME_STATE_REGISTERING, RUNTIME_STATE_RUNNING, RUNTIME_STATE_STOPPING}:
            raise RuntimeError("Runtime is already running")

        self._stop_requested.clear()
        self._snapshot.last_error = None
        self._snapshot.connection_status = "connecting"
        self._emit_status()

        try:
            config = self.load_current_config(create_if_missing=True)
            spool_path = pending_result_path(self.config_path)
            pending_result = load_pending_result(spool_path)
            self._snapshot.pending_result_present = pending_result is not None
            self._emit_status()
            if pending_result is not None:
                self._emit_log("INFO", f"Recovered pending result for task {pending_result['task_id']} from {spool_path}")

            async with BackendClient(config.server_url, config.agent_token) as client:
                if not config.agent_token:
                    self._snapshot.state = RUNTIME_STATE_REGISTERING
                    self._snapshot.connection_status = "registering"
                    self._emit_status()
                    self._emit_log("INFO", "Registering agent with backend")

                config = await register_if_needed(client, config, self.config_path)
                self._refresh_snapshot_from_config(config)
                self._snapshot.state = RUNTIME_STATE_RUNNING
                self._emit_status()
                self._emit_log("INFO", "Agent runtime started")

                while not self._stop_requested.is_set():
                    try:
                        was_connected = self._snapshot.connection_status == "connected"
                        heartbeat = await client.heartbeat()
                        self._snapshot.connection_status = "connected"
                        self._snapshot.last_heartbeat_at = _timestamp_now()
                        self._snapshot.last_error = None
                        self._emit_status()
                        if not was_connected:
                            self._emit_log("INFO", "Backend connection available")
                        self._emit_log("DEBUG", f"Heartbeat acknowledged: {heartbeat.get('status', 'ok')}")

                        if pending_result is not None:
                            self._emit_log("INFO", f"Retrying pending result for task {pending_result['task_id']}")

                        pending_result = await submit_pending_result(client, pending_result, spool_path)
                        self._snapshot.pending_result_present = pending_result is not None
                        self._emit_status()

                        if pending_result is None and not self._stop_requested.is_set():
                            task = await client.get_next_task()
                            if task is not None:
                                task_id = str(task["id"])
                                task_type = str(task.get("task_type", "unknown"))
                                self._emit_log("INFO", f"Task received: {task_id} ({task_type})")
                                result = await self._runner.execute_task(task)
                                self._emit_log(
                                    "INFO",
                                    f"Task executed: {task_id} exit_code={result['exit_code']} success={result['success']}",
                                )
                                if not bool(result.get("success")):
                                    self._emit_log("WARNING", f"Task execution failed for {task_id}")
                                pending_result = save_pending_result(spool_path, task_id, result)
                                self._snapshot.pending_result_present = True
                                self._emit_status()
                                pending_result = await submit_pending_result(client, pending_result, spool_path)
                                self._snapshot.pending_result_present = pending_result is not None
                                self._emit_status()
                                if pending_result is None:
                                    self._emit_log("INFO", f"Result submitted for task {task_id}")
                    except httpx.HTTPStatusError as exc:
                        status_code = exc.response.status_code
                        message = f"Backend returned HTTP {status_code}: {exc.response.text}"
                        self._snapshot.connection_status = "disconnected"
                        self._snapshot.last_error = message
                        self._emit_status()
                        self._emit_log("ERROR", message)
                        if status_code == httpx.codes.UNAUTHORIZED:
                            raise RuntimeError("Agent authentication failed. Check agent_token.") from exc
                    except httpx.HTTPError as exc:
                        message = f"Network error while talking to backend: {exc}"
                        self._snapshot.connection_status = "disconnected"
                        self._snapshot.last_error = message
                        self._emit_status()
                        self._emit_log("WARNING", message)
                    except Exception as exc:
                        message = f"Unexpected agent loop error: {exc}"
                        self._snapshot.connection_status = "disconnected"
                        self._snapshot.last_error = message
                        self._emit_status()
                        self._emit_log("ERROR", message)
                        LOGGER.exception("Unexpected agent loop error")

                    await self._sleep_with_stop(config.poll_interval)
        except Exception as exc:
            message = str(exc) or exc.__class__.__name__
            self._snapshot.state = RUNTIME_STATE_ERROR
            self._snapshot.last_error = message
            self._snapshot.connection_status = "disconnected"
            self._emit_status()
            self._emit_log("ERROR", message)
        finally:
            self._snapshot.pending_result_present = pending_result_path(self.config_path).exists()
            if self._snapshot.state != RUNTIME_STATE_ERROR:
                self._snapshot.state = RUNTIME_STATE_STOPPED
                self._snapshot.connection_status = "stopped"
            self._emit_status()
            self._emit_log("INFO", "Agent runtime stopped")

    async def _sleep_with_stop(self, seconds: int) -> None:
        remaining = max(int(seconds), 0)
        while remaining > 0 and not self._stop_requested.is_set():
            await asyncio.sleep(min(0.25, remaining))
            remaining -= 0.25

    def _refresh_snapshot_from_config(self, config: AgentConfig) -> None:
        self._config = config
        self._snapshot.hostname = hostname()
        self._snapshot.agent_name = config.agent_name or hostname()
        self._snapshot.server_url = config.server_url
        self._snapshot.poll_interval = config.poll_interval
        self._snapshot.token_present = bool(config.agent_token)
        self._snapshot.auto_start = bool(config.auto_start)
        self._snapshot.pending_result_present = pending_result_path(self.config_path).exists()
        self._emit_status()

    def _emit_log(self, level: str, message: str) -> None:
        log_method = getattr(LOGGER, level.lower(), LOGGER.info)
        log_method(message)
        if self._log_callback is not None:
            self._log_callback(level, message)

    def _emit_status(self) -> None:
        if self._status_callback is not None:
            self._status_callback(replace(self._snapshot))


async def register_if_needed(client: BackendClient, config: AgentConfig, config_path: Path) -> AgentConfig:
    if config.agent_token:
        client.set_agent_token(config.agent_token)
        return config

    if not config.invite_code:
        raise RuntimeError("invite_code is required when agent_token is missing")

    token = await client.register_agent(
        config.invite_code,
        name=config.agent_name or hostname(),
        hostname=hostname(),
        os_type=os_type(),
        ip_address=primary_ip_address(),
    )
    updated = AgentConfig(
        server_url=config.server_url,
        host_ui_url=config.host_ui_url,
        agent_token=token,
        invite_code=None,
        agent_name=config.agent_name or hostname(),
        poll_interval=config.poll_interval,
        auto_start=config.auto_start,
    )
    save_config(updated, config_path)
    client.set_agent_token(token)
    return updated


async def submit_pending_result(
    client: BackendClient,
    pending_result: dict[str, Any] | None,
    spool_path: Path,
) -> dict[str, Any] | None:
    if pending_result is None:
        return None

    task_id = str(pending_result["task_id"])
    result = _normalize_result_payload(pending_result["result"])

    try:
        await client.submit_task_result(
            task_id,
            stdout=result["stdout"],
            stderr=result["stderr"],
            exit_code=result["exit_code"],
            success=result["success"],
        )
        clear_pending_result(spool_path)
        return None
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code in {httpx.codes.CONFLICT, httpx.codes.NOT_FOUND}:
            clear_pending_result(spool_path)
            return None
        raise


def _normalize_result_payload(result: dict[str, Any]) -> dict[str, Any]:
    success = result.get("success")
    if not isinstance(success, bool):
        raise ValueError("Task result success must be a boolean")

    return {
        "stdout": str(result.get("stdout", "")),
        "stderr": str(result.get("stderr", "")),
        "exit_code": int(result.get("exit_code", 1)),
        "success": success,
    }


def load_pending_result(spool_path: Path) -> dict[str, Any] | None:
    if not spool_path.exists():
        return None
    try:
        payload = json.loads(spool_path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict) or "task_id" not in payload or "result" not in payload:
            raise ValueError("Pending result file has invalid structure")
        _normalize_result_payload(payload["result"])
        return payload
    except (OSError, json.JSONDecodeError, ValueError):
        clear_pending_result(spool_path)
        return None


def save_pending_result(spool_path: Path, task_id: str, result: dict[str, Any]) -> dict[str, Any]:
    payload = {
        "task_id": str(task_id),
        "result": _normalize_result_payload(result),
    }
    atomic_write_json(spool_path, payload)
    return payload


def clear_pending_result(spool_path: Path) -> None:
    spool_path.unlink(missing_ok=True)


async def run_agent(config_path: Path = DEFAULT_CONFIG_PATH) -> None:
    runtime = AgentRuntime(config_path)
    await runtime.run()


def _timestamp_now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")

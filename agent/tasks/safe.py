from __future__ import annotations

import asyncio
import json
from typing import Any

from agent.utils.files import disk_usage
from agent.utils.network import ping_host, port_check, primary_ip_address
from agent.utils.system import docker_ps, list_processes, service_status, system_info


def _json_stdout(payload: Any) -> str:
    return json.dumps(payload, indent=2, ensure_ascii=False, sort_keys=True)


def _require_str(params: dict[str, Any], *keys: str) -> str:
    for key in keys:
        value = params.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    raise ValueError(f"Missing required parameter. Expected one of: {', '.join(keys)}")


def _safe_task_sync(task_type: str, params_json: dict[str, Any]) -> dict[str, Any]:
    if task_type == "system_info":
        payload = system_info(ip_address=primary_ip_address())
        return {"stdout": _json_stdout(payload), "stderr": "", "exit_code": 0, "success": True}

    if task_type == "disk_usage":
        target_path = params_json.get("path") or params_json.get("target")
        payload = disk_usage(target_path)
        return {"stdout": _json_stdout(payload), "stderr": "", "exit_code": 0, "success": True}

    if task_type == "ping_check":
        host = _require_str(params_json, "host", "target")
        count = int(params_json.get("count", 4))
        timeout_seconds = int(params_json.get("timeout_seconds", 5))
        payload = ping_host(host, count=count, timeout_seconds=timeout_seconds)
        stderr = payload.pop("stderr", "")
        payload["check_passed"] = bool(payload.get("reachable"))
        return {
            "stdout": _json_stdout(payload),
            "stderr": stderr,
            "exit_code": 0,
            "success": True,
        }

    if task_type == "service_status":
        service_name = _require_str(params_json, "service_name", "name")
        payload = service_status(service_name)
        stderr = payload.pop("stderr", "")
        payload["check_passed"] = bool(payload.get("is_running"))
        return {
            "stdout": _json_stdout(payload),
            "stderr": stderr,
            "exit_code": 0,
            "success": True,
        }

    if task_type == "docker_ps":
        payload = docker_ps(all_containers=bool(params_json.get("all", False)))
        return {"stdout": _json_stdout(payload), "stderr": "", "exit_code": 0, "success": True}

    if task_type == "process_list":
        limit = params_json.get("limit")
        payload = list_processes(limit=int(limit) if limit is not None else None)
        return {"stdout": _json_stdout(payload), "stderr": "", "exit_code": 0, "success": True}

    if task_type == "port_check":
        host = str(params_json.get("host") or "127.0.0.1")
        if "port" not in params_json:
            raise ValueError("port_check requires a port parameter")
        port = int(params_json["port"])
        timeout_seconds = float(params_json.get("timeout_seconds", 3.0))
        payload = port_check(host, port, timeout_seconds=timeout_seconds)
        payload["check_passed"] = bool(payload.get("open"))
        return {
            "stdout": _json_stdout(payload),
            "stderr": "",
            "exit_code": 0,
            "success": True,
        }

    raise ValueError(f"Unsupported safe task type: {task_type}")


async def execute_safe_task(task_type: str, params_json: dict[str, Any]) -> dict[str, Any]:
    return await asyncio.to_thread(_safe_task_sync, task_type, params_json)

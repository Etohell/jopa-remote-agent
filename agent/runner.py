from __future__ import annotations

import traceback
from typing import Any

from agent.tasks import execute_dangerous_task, execute_safe_task

SAFE_TASK_TYPES = {
    "system_info",
    "disk_usage",
    "ping_check",
    "service_status",
    "docker_ps",
    "process_list",
    "port_check",
}

DANGEROUS_TASK_TYPES = {
    "custom_command",
    "run_script",
}


class TaskRunner:
    async def execute_task(self, task: dict[str, Any]) -> dict[str, Any]:
        task_type = str(task.get("task_type", ""))
        params_json = task.get("params_json") or {}

        try:
            if task_type in SAFE_TASK_TYPES:
                return await execute_safe_task(task_type, params_json)
            if task_type in DANGEROUS_TASK_TYPES:
                return await execute_dangerous_task(task_type, params_json)
            raise ValueError(f"Unsupported task type: {task_type}")
        except Exception:
            return {
                "stdout": "",
                "stderr": traceback.format_exc(),
                "exit_code": 1,
                "success": False,
            }

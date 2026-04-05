from __future__ import annotations

import json
import os
import platform
import shutil
import socket
import subprocess
from typing import Any


def command_exists(name: str) -> bool:
    return shutil.which(name) is not None


def hostname() -> str:
    return socket.gethostname()


def os_type() -> str:
    return platform.system().lower()


def system_info(ip_address: str) -> dict[str, Any]:
    return {
        "hostname": hostname(),
        "os_type": os_type(),
        "platform": platform.platform(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "python_version": platform.python_version(),
        "cpu_count": os.cpu_count(),
        "ip_address": ip_address,
    }


def list_processes(limit: int | None = None) -> list[dict[str, str]]:
    if os.name == "nt":
        command = ["tasklist", "/FO", "CSV"]
    else:
        command = ["ps", "-eo", "pid=,comm=,args="]

    completed = subprocess.run(command, capture_output=True, text=True, timeout=30, check=False)
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip() or "Failed to list processes")

    processes: list[dict[str, str]] = []
    lines = completed.stdout.splitlines()

    if os.name == "nt":
        import csv
        from io import StringIO

        reader = csv.reader(StringIO(completed.stdout))
        next(reader, None)
        for row in reader:
            if len(row) >= 2:
                processes.append({"image_name": row[0], "pid": row[1]})
    else:
        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue
            parts = stripped.split(None, 2)
            if len(parts) >= 2:
                processes.append(
                    {
                        "pid": parts[0],
                        "name": parts[1],
                        "command": parts[2] if len(parts) > 2 else parts[1],
                    }
                )

    return processes[:limit] if limit else processes


def service_status(name: str) -> dict[str, Any]:
    if os.name == "nt":
        command = ["sc", "query", name]
        completed = subprocess.run(command, capture_output=True, text=True, timeout=30, check=False)
        output = completed.stdout
        is_running = "RUNNING" in output
        return {
            "service_name": name,
            "exit_code": completed.returncode,
            "stdout": completed.stdout,
            "stderr": completed.stderr,
            "is_running": is_running,
        }

    if command_exists("systemctl"):
        command = ["systemctl", "show", name, "--no-pager", "--property=Id,LoadState,ActiveState,SubState"]
        completed = subprocess.run(command, capture_output=True, text=True, timeout=30, check=False)
        properties: dict[str, str] = {}
        for line in completed.stdout.splitlines():
            if "=" in line:
                key, value = line.split("=", 1)
                properties[key] = value
        is_running = properties.get("ActiveState") == "active"
        return {
            "service_name": name,
            "exit_code": completed.returncode,
            "stdout": completed.stdout,
            "stderr": completed.stderr,
            "is_running": is_running,
            "properties": properties,
        }

    command = ["service", name, "status"]
    completed = subprocess.run(command, capture_output=True, text=True, timeout=30, check=False)
    return {
        "service_name": name,
        "exit_code": completed.returncode,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
        "is_running": completed.returncode == 0,
    }


def docker_ps(all_containers: bool = False) -> list[dict[str, Any]]:
    if not command_exists("docker"):
        raise RuntimeError("docker command is not available")

    command = ["docker", "ps", "--no-trunc", "--format", "{{json .}}"]
    if all_containers:
        command.insert(2, "-a")

    completed = subprocess.run(command, capture_output=True, text=True, timeout=30, check=False)
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip() or "docker ps failed")

    containers: list[dict[str, Any]] = []
    for line in completed.stdout.splitlines():
        stripped = line.strip()
        if stripped:
            containers.append(json.loads(stripped))
    return containers

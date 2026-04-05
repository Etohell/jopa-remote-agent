from __future__ import annotations

import os
import socket
import subprocess
from typing import Any


def primary_ip_address() -> str:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        try:
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
        except OSError:
            return "127.0.0.1"


def ping_host(host: str, count: int = 4, timeout_seconds: int = 5) -> dict[str, Any]:
    if os.name == "nt":
        command = ["ping", "-n", str(count), "-w", str(timeout_seconds * 1000), host]
    else:
        command = ["ping", "-c", str(count), "-W", str(timeout_seconds), host]

    completed = subprocess.run(command, capture_output=True, text=True, timeout=max(timeout_seconds * count, 5), check=False)
    return {
        "host": host,
        "count": count,
        "timeout_seconds": timeout_seconds,
        "reachable": completed.returncode == 0,
        "exit_code": completed.returncode,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
    }


def port_check(host: str, port: int, timeout_seconds: float = 3.0) -> dict[str, Any]:
    try:
        with socket.create_connection((host, port), timeout=timeout_seconds):
            is_open = True
            error = ""
    except OSError as exc:
        is_open = False
        error = str(exc)

    return {
        "host": host,
        "port": port,
        "timeout_seconds": timeout_seconds,
        "open": is_open,
        "error": error,
    }

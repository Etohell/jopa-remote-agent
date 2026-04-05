from __future__ import annotations

import asyncio
import os
import stat
import sys
from pathlib import Path
from typing import Any

from agent.utils.files import temporary_script
from agent.utils.system import command_exists


async def _run_exec(
    argv: list[str],
    *,
    cwd: str | None = None,
    env: dict[str, str] | None = None,
    timeout_seconds: int = 300,
) -> dict[str, Any]:
    process = await asyncio.create_subprocess_exec(
        *argv,
        cwd=cwd,
        env=_merge_env(env),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    return await _communicate(process, timeout_seconds)


async def _run_shell(
    command: str,
    *,
    cwd: str | None = None,
    env: dict[str, str] | None = None,
    timeout_seconds: int = 300,
) -> dict[str, Any]:
    process = await asyncio.create_subprocess_shell(
        command,
        cwd=cwd,
        env=_merge_env(env),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    return await _communicate(process, timeout_seconds)


async def _communicate(process: asyncio.subprocess.Process, timeout_seconds: int) -> dict[str, Any]:
    try:
        stdout_bytes, stderr_bytes = await asyncio.wait_for(process.communicate(), timeout=timeout_seconds)
    except asyncio.TimeoutError:
        process.kill()
        stdout_bytes, stderr_bytes = await process.communicate()
        return {
            "stdout": stdout_bytes.decode("utf-8", errors="replace"),
            "stderr": _append_timeout(stderr_bytes.decode("utf-8", errors="replace"), timeout_seconds),
            "exit_code": 1,
            "success": False,
        }

    exit_code = int(process.returncode or 0)
    return {
        "stdout": stdout_bytes.decode("utf-8", errors="replace"),
        "stderr": stderr_bytes.decode("utf-8", errors="replace"),
        "exit_code": exit_code,
        "success": exit_code == 0,
    }


def _append_timeout(stderr: str, timeout_seconds: int) -> str:
    message = f"Command timed out after {timeout_seconds} seconds"
    return f"{stderr.rstrip()}\n{message}".strip()


def _merge_env(overrides: dict[str, str] | None) -> dict[str, str]:
    if not overrides:
        return os.environ.copy()
    env = os.environ.copy()
    env.update({str(key): str(value) for key, value in overrides.items()})
    return env


def _script_suffix(params_json: dict[str, Any]) -> str:
    extension = params_json.get("extension")
    if isinstance(extension, str) and extension.strip():
        return extension if extension.startswith(".") else f".{extension}"
    if os.name == "nt":
        return ".ps1"
    return ".sh"


def _script_command(path: Path, params_json: dict[str, Any]) -> list[str]:
    interpreter = params_json.get("interpreter")
    args = [str(arg) for arg in params_json.get("args", [])]

    if isinstance(interpreter, str) and interpreter.strip():
        return [interpreter, str(path), *args]

    suffix = path.suffix.lower()
    if os.name == "nt":
        if suffix in {".bat", ".cmd"}:
            return [os.environ.get("COMSPEC", "cmd.exe"), "/c", str(path), *args]
        return ["powershell", "-ExecutionPolicy", "Bypass", "-File", str(path), *args]

    if suffix == ".py":
        return [sys.executable, str(path), *args]
    if suffix == ".ps1" and command_exists("pwsh"):
        return ["pwsh", "-File", str(path), *args]

    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return ["/bin/sh", str(path), *args]


async def execute_dangerous_task(task_type: str, params_json: dict[str, Any]) -> dict[str, Any]:
    timeout_seconds = int(params_json.get("timeout_seconds", 300))
    cwd = params_json.get("cwd")
    env = params_json.get("env")

    if task_type == "custom_command":
        command = params_json.get("command")
        argv = params_json.get("argv")

        if isinstance(command, str) and command.strip():
            return await _run_shell(command, cwd=cwd, env=env, timeout_seconds=timeout_seconds)

        if isinstance(argv, list) and argv:
            return await _run_exec([str(arg) for arg in argv], cwd=cwd, env=env, timeout_seconds=timeout_seconds)

        raise ValueError("custom_command requires either command or argv")

    if task_type == "run_script":
        script = params_json.get("script")
        if not isinstance(script, str) or not script.strip():
            raise ValueError("run_script requires a script parameter")

        with temporary_script(script, suffix=_script_suffix(params_json)) as script_path:
            return await _run_exec(
                _script_command(script_path, params_json),
                cwd=cwd,
                env=env,
                timeout_seconds=timeout_seconds,
            )

    raise ValueError(f"Unsupported dangerous task type: {task_type}")

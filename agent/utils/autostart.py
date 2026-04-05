from __future__ import annotations

import os
import sys
from pathlib import Path

if os.name == "nt":
    import winreg


RUN_KEY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_VALUE_NAME = "JOPAAgent"


def is_supported() -> bool:
    return os.name == "nt"


def enable_autostart(config_path: Path) -> None:
    if not is_supported():
        raise RuntimeError("Автозапуск поддерживается только в Windows.")

    command = _build_launch_command(config_path)
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_SET_VALUE) as key:
        winreg.SetValueEx(key, RUN_VALUE_NAME, 0, winreg.REG_SZ, command)


def disable_autostart() -> None:
    if not is_supported():
        return
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_SET_VALUE) as key:
            winreg.DeleteValue(key, RUN_VALUE_NAME)
    except FileNotFoundError:
        return
    except OSError:
        return


def is_autostart_enabled() -> bool:
    if not is_supported():
        return False
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_READ) as key:
            value, _ = winreg.QueryValueEx(key, RUN_VALUE_NAME)
            return bool(value)
    except FileNotFoundError:
        return False
    except OSError:
        return False


def sync_autostart(enabled: bool, config_path: Path) -> None:
    if enabled:
        enable_autostart(config_path)
    else:
        disable_autostart()


def _build_launch_command(config_path: Path) -> str:
    if getattr(sys, "frozen", False):
        executable = Path(sys.executable).resolve()
        return f'"{executable}" --config "{config_path}"'

    executable = Path(sys.executable).resolve()
    pythonw = executable.with_name("pythonw.exe")
    launcher = pythonw if pythonw.exists() else executable
    project_root = Path(__file__).resolve().parents[2]
    return f'"C:\\Windows\\System32\\cmd.exe" /c cd /d "{project_root}" && "{launcher}" -m agent.main --config "{config_path}"'

from __future__ import annotations

import argparse
import asyncio
import ctypes
import logging
import sys
from pathlib import Path

from agent.config import DEFAULT_CONFIG_PATH, runtime_log_path
from agent.runtime import run_agent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Remote infrastructure management agent")
    parser.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_CONFIG_PATH,
        help=f"Path to JSON config file (default: {DEFAULT_CONFIG_PATH})",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run the existing headless runtime instead of the desktop GUI",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    log_path = runtime_log_path(args.config)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    handlers: list[logging.Handler] = [
        logging.FileHandler(log_path, encoding="utf-8"),
    ]

    if args.headless:
        handlers.append(logging.StreamHandler())

    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=handlers,
    )

    if args.headless:
        asyncio.run(run_agent(args.config))
        return

    _hide_console_window()

    from agent.gui.app import run_gui

    raise SystemExit(run_gui(args.config))


def _hide_console_window() -> None:
    if sys.platform != "win32":
        return
    try:
        kernel32 = ctypes.windll.kernel32
        user32 = ctypes.windll.user32
        window = kernel32.GetConsoleWindow()
        if window:
            user32.ShowWindow(window, 0)
    except Exception:
        return


if __name__ == "__main__":
    main()

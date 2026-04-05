from __future__ import annotations

import json
import os
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlparse, urlunparse

from agent.utils.files import atomic_write_json
from agent.utils.system import hostname


def app_storage_dir() -> Path:
    if getattr(sys, "frozen", False):
        base = Path(os.getenv("APPDATA", Path.home() / "AppData" / "Roaming")) / "JOPA"
        base.mkdir(parents=True, exist_ok=True)
        return base
    return Path(__file__).resolve().parent


DEFAULT_CONFIG_PATH = app_storage_dir() / "agent_config.json"


@dataclass(slots=True)
class AgentConfig:
    server_url: str
    host_ui_url: str | None = None
    agent_token: str | None = None
    invite_code: str | None = None
    agent_name: str | None = None
    poll_interval: int = 5
    auto_start: bool = False

    def normalized(self) -> "AgentConfig":
        server_url = self.server_url.strip().rstrip("/")
        host_ui_url = self.host_ui_url.strip().rstrip("/") if self.host_ui_url else None
        invite_code = self.invite_code.strip() if self.invite_code else None
        agent_token = self.agent_token.strip() if self.agent_token else None
        agent_name = self.agent_name.strip() if self.agent_name else None

        if not server_url:
            raise ValueError("server_url is required")
        if not _is_valid_server_url(server_url):
            raise ValueError("server_url must be a valid http:// or https:// URL")
        if not host_ui_url:
            host_ui_url = default_host_ui_url(server_url)
        if not _is_valid_server_url(host_ui_url):
            raise ValueError("host_ui_url must be a valid http:// or https:// URL")
        if self.poll_interval <= 0:
            raise ValueError("poll_interval must be greater than zero")

        return AgentConfig(
            server_url=server_url,
            host_ui_url=host_ui_url,
            agent_token=agent_token,
            invite_code=invite_code,
            agent_name=agent_name,
            poll_interval=int(self.poll_interval),
            auto_start=bool(self.auto_start),
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def default_config() -> AgentConfig:
    return AgentConfig(
        server_url="http://localhost:8000",
        host_ui_url="http://localhost:4173",
        agent_token=None,
        invite_code=None,
        agent_name=hostname(),
        poll_interval=5,
        auto_start=False,
    )


def create_example_config(path: Path = DEFAULT_CONFIG_PATH) -> None:
    atomic_write_json(path, default_config().to_dict())


def load_config(path: Path = DEFAULT_CONFIG_PATH) -> AgentConfig:
    if not path.exists():
        create_example_config(path)
        raise FileNotFoundError(
            f"Config file not found. Created example config at {path}. "
            "Fill in server_url and invite_code or agent_token, then start the agent again."
        )

    raw = json.loads(path.read_text(encoding="utf-8"))
    return AgentConfig(**raw).normalized()


def load_or_create_config(path: Path = DEFAULT_CONFIG_PATH) -> AgentConfig:
    if not path.exists():
        config = default_config().normalized()
        save_config(config, path)
        return config
    return load_config(path)


def save_config(config: AgentConfig, path: Path = DEFAULT_CONFIG_PATH) -> None:
    atomic_write_json(path, config.normalized().to_dict())


def pending_result_path(config_path: Path = DEFAULT_CONFIG_PATH) -> Path:
    return config_path.with_name(f"{config_path.stem}_pending_result.json")


def runtime_log_path(config_path: Path = DEFAULT_CONFIG_PATH) -> Path:
    return config_path.with_name("agent_runtime.log")


def _is_valid_server_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def default_host_ui_url(server_url: str) -> str:
    parsed = urlparse(server_url)
    hostname = parsed.hostname or "localhost"
    netloc = hostname
    return urlunparse((parsed.scheme or "http", f"{netloc}:4173", "", "", "", ""))

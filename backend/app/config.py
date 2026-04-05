from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Remote Infra MVP"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/infra_mvp"
    admin_password_hash: str
    host_api_token: str
    script_encryption_key: str
    invite_code_ttl_hours: int = 24
    agent_offline_after_seconds: int = 30
    api_prefix: str = "/api"

    model_config = SettingsConfigDict(
        env_file=(".env1", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

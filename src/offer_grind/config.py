from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str
    database_pool_size: int = 5
    database_max_overflow: int = 5
    database_pool_timeout_seconds: int = 30
    database_pool_recycle_seconds: int = 1800
    mcp_host: str = "127.0.0.1"
    mcp_port: int = 8000


def load_settings() -> Settings:
    # pyright treats BaseSettings fields without defaults as required __init__ args,
    # even though pydantic-settings populates them from env vars / .env at runtime.
    return Settings()  # type: ignore[call-arg]

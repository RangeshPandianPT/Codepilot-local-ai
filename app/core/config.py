"""Application configuration management using Pydantic Settings."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Centralized, type-safe application settings."""

    model_config = SettingsConfigDict(
        env_prefix="CODEPILOT_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Application metadata
    app_name: str = "Local AI Software Engineer"
    app_version: str = "0.1.0"
    app_env: Literal["development", "test", "production"] = "development"
    debug: bool = False

    # API server
    api_host: str = "127.0.0.1"
    api_port: int = Field(default=8000, ge=1, le=65535)

    # Managed filesystem paths
    workspace_dir: Path = Path("./data/workspaces")
    backup_dir: Path = Path("./data/backups")
    log_dir: Path = Path("./data/logs")

    # Database
    database_url: str = "sqlite+aiosqlite:///./data/codepilot.db"

    # Local LLM (Ollama)
    ollama_base_url: str = "http://127.0.0.1:11434"
    primary_model_tag: str = "qwen2.5-coder:7b-instruct-q4_K_M"
    llm_context_window: int = Field(default=8192, ge=1024, le=131072)
    llm_temperature: float = Field(default=0.1, ge=0.0, le=2.0)

    # Logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    log_json: bool = False

    @field_validator("workspace_dir", "backup_dir", "log_dir", mode="before")
    @classmethod
    def _coerce_path(cls, value: str | Path) -> Path:
        """Convert path strings to resolved Path objects."""
        path = Path(value) if not isinstance(value, Path) else value
        if str(path).strip() == "":
            raise ValueError("Directory path must not be empty.")
        return path

    def ensure_directories(self) -> None:
        """Create required runtime directories if they do not exist."""
        for directory in (self.workspace_dir, self.backup_dir, self.log_dir):
            directory.mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()

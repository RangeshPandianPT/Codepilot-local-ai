"""Unit tests for Pydantic Settings configuration."""

from pathlib import Path

import pytest
from app.core.config import Settings
from pydantic import ValidationError


def test_settings_defaults_and_directory_creation(tmp_path: Path) -> None:
    settings = Settings(
        workspace_dir=tmp_path / "ws",
        backup_dir=tmp_path / "bak",
        log_dir=tmp_path / "logs",
    )
    settings.ensure_directories()

    assert settings.workspace_dir.is_dir()
    assert settings.backup_dir.is_dir()
    assert settings.log_dir.is_dir()
    assert settings.api_port == 8000


def test_settings_rejects_empty_directory_path() -> None:
    with pytest.raises(ValidationError):
        Settings(workspace_dir="   ")


def test_settings_rejects_invalid_port() -> None:
    with pytest.raises(ValidationError):
        Settings(api_port=70000)

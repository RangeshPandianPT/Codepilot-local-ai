"""Shared pytest fixtures for unit tests."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from app.core.config import get_settings


@pytest.fixture(autouse=True)
def _isolated_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Isolate environment variables and database paths per test."""
    monkeypatch.setenv("CODEPILOT_APP_ENV", "test")
    monkeypatch.setenv("CODEPILOT_WORKSPACE_DIR", str(tmp_path / "workspaces"))
    monkeypatch.setenv("CODEPILOT_BACKUP_DIR", str(tmp_path / "backups"))
    monkeypatch.setenv("CODEPILOT_LOG_DIR", str(tmp_path / "logs"))
    monkeypatch.setenv("CODEPILOT_DATABASE_URL", f"sqlite+aiosqlite:///{tmp_path / 'test.db'}")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()

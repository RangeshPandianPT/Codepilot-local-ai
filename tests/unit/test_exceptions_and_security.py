"""Unit tests for typed exceptions and security helpers."""

from pathlib import Path

import pytest
from app.core.exceptions import NotFoundError, SecurityViolationError
from app.core.security import redact_secrets, resolve_safe_path


def test_exception_serialization() -> None:
    exc = NotFoundError("Repo not found", details={"repo_id": "123"})
    payload = exc.to_dict(request_id="req-1")

    assert exc.status_code == 404
    assert payload["error"]["code"] == "NOT_FOUND"
    assert payload["error"]["message"] == "Repo not found"
    assert payload["error"]["request_id"] == "req-1"


def test_resolve_safe_path_allows_inner_path(tmp_path: Path) -> None:
    target = resolve_safe_path(tmp_path, "repo/src/main.py")
    assert target == (tmp_path / "repo" / "src" / "main.py").resolve()


def test_resolve_safe_path_blocks_traversal(tmp_path: Path) -> None:
    with pytest.raises(SecurityViolationError):
        resolve_safe_path(tmp_path, "../../etc/passwd")


def test_redact_secrets_masks_github_tokens() -> None:
    raw = "Using token ghp_1234567890abcdefghij123456 and Bearer secret.jwt.token"
    masked = redact_secrets(raw)

    assert "ghp_" not in masked
    assert "secret.jwt.token" not in masked
    assert masked.count("[REDACTED_SECRET]") == 2

"""Core security helpers: path traversal guards and secret redaction."""

import re
from pathlib import Path

from app.core.exceptions import SecurityViolationError

_SECRET_PATTERNS = (
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"Bearer\s+[A-Za-z0-9._\-]+", re.IGNORECASE),
)


def resolve_safe_path(base_dir: Path, target_path: str | Path) -> Path:
    """Resolve target_path and verify it stays strictly inside base_dir.

    Raises SecurityViolationError if path traversal is detected.
    """
    resolved_base = base_dir.resolve()
    candidate = (resolved_base / target_path).resolve()
    if not candidate.is_relative_to(resolved_base):
        raise SecurityViolationError(
            "Path traversal detected: target escapes workspace boundary.",
            details={"target": str(target_path)},
        )
    return candidate


def redact_secrets(text: str) -> str:
    """Mask known token/secret patterns before writing logs."""
    redacted = text
    for pattern in _SECRET_PATTERNS:
        redacted = pattern.sub("[REDACTED_SECRET]", redacted)
    return redacted

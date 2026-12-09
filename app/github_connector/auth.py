"""OS keyring integration for secure GitHub Personal Access Token storage."""

import keyring
from keyring.errors import KeyringError, PasswordDeleteError

from app.core.exceptions import ExternalServiceError, ValidationError

_SERVICE_NAME = "codepilot-local-ai"
_USERNAME = "github_pat"


class GitHubTokenStore:
    """Manages GitHub PAT persistence in the operating system keyring."""

    def __init__(
        self,
        *,
        service_name: str = _SERVICE_NAME,
        username: str = _USERNAME,
    ) -> None:
        self._service_name = service_name
        self._username = username

    def save_token(self, token: str) -> None:
        """Persist a non-empty GitHub PAT in the OS keyring."""
        cleaned = token.strip()
        if not cleaned:
            raise ValidationError("GitHub token must not be empty.")
        try:
            keyring.set_password(self._service_name, self._username, cleaned)
        except KeyringError as exc:
            raise ExternalServiceError(
                "Failed to store GitHub token in OS keyring.",
                details={"reason": str(exc)},
            ) from exc

    def get_token(self) -> str | None:
        """Retrieve the stored GitHub PAT, or None if not configured."""
        try:
            token = keyring.get_password(self._service_name, self._username)
        except KeyringError as exc:
            raise ExternalServiceError(
                "Failed to read GitHub token from OS keyring.",
                details={"reason": str(exc)},
            ) from exc
        return token.strip() if token else None

    def delete_token(self) -> bool:
        """Remove the stored GitHub PAT from the OS keyring."""
        try:
            keyring.delete_password(self._service_name, self._username)
            return True
        except PasswordDeleteError:
            return False
        except KeyringError as exc:
            raise ExternalServiceError(
                "Failed to delete GitHub token from OS keyring.",
                details={"reason": str(exc)},
            ) from exc

    def has_token(self) -> bool:
        """Return True if a GitHub PAT is currently stored."""
        return self.get_token() is not None

"""Typed domain exception hierarchy and FastAPI error serialization."""

from typing import Any


class AppException(Exception):
    """Base exception for all domain and application errors."""

    status_code: int = 500
    error_code: str = "INTERNAL_ERROR"

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        error_code: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        if status_code is not None:
            self.status_code = status_code
        if error_code is not None:
            self.error_code = error_code
        self.details = details or {}

    def to_dict(self, request_id: str | None = None) -> dict[str, Any]:
        """Serialize exception into a structured API error payload."""
        payload: dict[str, Any] = {
            "error": {
                "code": self.error_code,
                "message": self.message,
                "details": self.details,
            }
        }
        if request_id:
            payload["error"]["request_id"] = request_id
        return payload


class ConfigurationError(AppException):
    """Raised when application configuration or environment is invalid."""

    status_code = 500
    error_code = "CONFIGURATION_ERROR"


class ValidationError(AppException):
    """Raised when input validation fails at the domain layer."""

    status_code = 422
    error_code = "VALIDATION_ERROR"


class NotFoundError(AppException):
    """Raised when a requested resource does not exist."""

    status_code = 404
    error_code = "NOT_FOUND"


class SecurityViolationError(AppException):
    """Raised on path traversal, unapproved writes, or policy breaches."""

    status_code = 403
    error_code = "SECURITY_VIOLATION"


class ExternalServiceError(AppException):
    """Raised when Ollama, GitHub, or Docker communication fails."""

    status_code = 502
    error_code = "EXTERNAL_SERVICE_ERROR"

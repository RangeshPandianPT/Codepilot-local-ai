"""Async GitHub REST API v3 client."""

import re
from typing import Any

import httpx

from app.core.exceptions import (
    ExternalServiceError,
    NotFoundError,
    SecurityViolationError,
    ValidationError,
)
from app.github_connector.schemas import GitHubAuthStatus, GitHubRepoInfo, GitHubUser

_GITHUB_API_BASE = "https://api.github.com"
_REPO_SLUG_RE = re.compile(
    r"^(?:https?://github\.com/)?([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?$"
)


def parse_github_repo_slug(location: str) -> tuple[str, str]:
    """Extract (owner, repo) from a GitHub URL or 'owner/repo' string."""
    match = _REPO_SLUG_RE.match(location.strip())
    if not match:
        raise ValidationError(
            "Invalid GitHub repository URL or 'owner/repo' identifier.",
            details={"location": location},
        )
    return match.group(1), match.group(2)


class GitHubClient:
    """Async REST client for GitHub API v3."""

    def __init__(
        self,
        *,
        token: str | None = None,
        base_url: str = _GITHUB_API_BASE,
        timeout: float = 15.0,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._token = token
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._transport = transport

    def _build_headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "CodePilot-Local-AI/0.1.0",
        }
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        return headers

    async def _request(self, method: str, path: str) -> httpx.Response:
        url = f"{self._base_url}{path}"
        try:
            async with httpx.AsyncClient(
                timeout=self._timeout,
                transport=self._transport,
            ) as client:
                response = await client.request(
                    method, url, headers=self._build_headers()
                )
        except httpx.HTTPError as exc:
            raise ExternalServiceError(
                "GitHub API request failed.",
                details={"reason": str(exc)},
            ) from exc

        self._raise_for_status(response, path)
        return response

    @staticmethod
    def _raise_for_status(response: httpx.Response, path: str) -> None:
        status = response.status_code
        if status < 400:
            return
        if status == 401:
            raise SecurityViolationError(
                "GitHub authentication failed. Verify your Personal Access Token."
            )
        if status == 403:
            remaining = response.headers.get("X-RateLimit-Remaining")
            if remaining == "0":
                raise ExternalServiceError(
                    "GitHub API rate limit exceeded.",
                    details={"reset_at": response.headers.get("X-RateLimit-Reset")},
                )
            raise SecurityViolationError(
                "Access forbidden by GitHub API for this resource.",
                details={"path": path},
            )
        if status == 404:
            raise NotFoundError(
                "GitHub repository or resource not found.",
                details={"path": path},
            )
        raise ExternalServiceError(
            f"GitHub API returned unexpected status {status}.",
            details={"path": path, "status_code": status},
        )

    async def verify_auth(self) -> GitHubAuthStatus:
        """Validate the configured token against /user."""
        if not self._token:
            return GitHubAuthStatus(configured=False, authenticated=False)

        response = await self._request("GET", "/user")
        data: dict[str, Any] = response.json()
        user = GitHubUser(login=str(data["login"]), name=data.get("name"))
        raw_scopes = response.headers.get("X-OAuth-Scopes", "")
        scopes = [s.strip() for s in raw_scopes.split(",") if s.strip()]
        return GitHubAuthStatus(
            configured=True,
            authenticated=True,
            username=user.login,
            scopes=scopes,
        )

    async def get_repository(self, location: str) -> GitHubRepoInfo:
        """Fetch repository metadata for a GitHub URL or 'owner/repo' slug."""
        owner, repo = parse_github_repo_slug(location)
        response = await self._request("GET", f"/repos/{owner}/{repo}")
        data: dict[str, Any] = response.json()
        return GitHubRepoInfo(
            full_name=str(data["full_name"]),
            name=str(data["name"]),
            owner=str(data["owner"]["login"]),
            private=bool(data.get("private", False)),
            default_branch=str(data.get("default_branch") or "main"),
            clone_url=str(data["clone_url"]),
            html_url=str(data["html_url"]),
            description=data.get("description"),
            language=data.get("language"),
        )

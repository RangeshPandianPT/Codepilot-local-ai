"""Pydantic schemas for GitHub integration."""

from pydantic import BaseModel, Field


class GitHubUser(BaseModel):
    """Authenticated GitHub user summary."""

    login: str
    name: str | None = None


class GitHubAuthStatus(BaseModel):
    """Status of stored GitHub Personal Access Token."""

    configured: bool
    authenticated: bool = False
    username: str | None = None
    scopes: list[str] = Field(default_factory=list)


class GitHubRepoInfo(BaseModel):
    """GitHub repository metadata returned by REST API."""

    full_name: str
    name: str
    owner: str
    private: bool
    default_branch: str
    clone_url: str
    html_url: str
    description: str | None = None
    language: str | None = None

"""Unit tests for GitHub connector, keyring token store, and slug parsing."""

import httpx
import pytest
from app.core.exceptions import NotFoundError, SecurityViolationError, ValidationError
from app.github_connector.auth import GitHubTokenStore
from app.github_connector.client import GitHubClient, parse_github_repo_slug


def test_parse_github_repo_slug_variants() -> None:
    assert parse_github_repo_slug("octocat/Hello-World") == ("octocat", "Hello-World")
    assert parse_github_repo_slug("https://github.com/octocat/Hello-World.git") == (
        "octocat",
        "Hello-World",
    )
    assert parse_github_repo_slug("https://github.com/octocat/Hello-World/") == (
        "octocat",
        "Hello-World",
    )


def test_parse_github_repo_slug_rejects_invalid() -> None:
    with pytest.raises(ValidationError):
        parse_github_repo_slug("https://example.com/not-github")


def test_token_store_crud_with_mocked_keyring(monkeypatch: pytest.MonkeyPatch) -> None:
    storage: dict[tuple[str, str], str] = {}

    def fake_set(service: str, user: str, pwd: str) -> None:
        storage[(service, user)] = pwd

    def fake_get(service: str, user: str) -> str | None:
        return storage.get((service, user))

    def fake_del(service: str, user: str) -> None:
        from keyring.errors import PasswordDeleteError

        if (service, user) not in storage:
            raise PasswordDeleteError("missing")
        del storage[(service, user)]

    monkeypatch.setattr("app.github_connector.auth.keyring.set_password", fake_set)
    monkeypatch.setattr("app.github_connector.auth.keyring.get_password", fake_get)
    monkeypatch.setattr("app.github_connector.auth.keyring.delete_password", fake_del)

    store = GitHubTokenStore()
    assert not store.has_token()

    with pytest.raises(ValidationError):
        store.save_token("   ")

    store.save_token("ghp_testtoken123456")
    assert store.has_token()
    assert store.get_token() == "ghp_testtoken123456"
    assert store.delete_token() is True
    assert store.delete_token() is False
    assert store.get_token() is None


async def test_github_client_verify_auth_and_get_repo() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/user":
            return httpx.Response(
                200,
                json={"login": "octocat", "name": "The Octocat"},
                headers={"X-OAuth-Scopes": "repo, read:user"},
            )
        if request.url.path == "/repos/octocat/Hello-World":
            return httpx.Response(
                200,
                json={
                    "full_name": "octocat/Hello-World",
                    "name": "Hello-World",
                    "owner": {"login": "octocat"},
                    "private": False,
                    "default_branch": "main",
                    "clone_url": "https://github.com/octocat/Hello-World.git",
                    "html_url": "https://github.com/octocat/Hello-World",
                    "description": "Sample repo",
                    "language": "Python",
                },
            )
        return httpx.Response(404, json={"message": "Not Found"})

    client = GitHubClient(token="ghp_test", transport=httpx.MockTransport(handler))
    auth = await client.verify_auth()
    assert auth.configured is True
    assert auth.authenticated is True
    assert auth.username == "octocat"
    assert auth.scopes == ["repo", "read:user"]

    repo = await client.get_repository("https://github.com/octocat/Hello-World")
    assert repo.full_name == "octocat/Hello-World"
    assert repo.default_branch == "main"

    with pytest.raises(NotFoundError):
        await client.get_repository("octocat/missing")


async def test_github_client_handles_401() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"message": "Bad credentials"})

    client = GitHubClient(token="bad", transport=httpx.MockTransport(handler))
    with pytest.raises(SecurityViolationError):
        await client.verify_auth()

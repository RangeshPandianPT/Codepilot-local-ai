"""Unit/integration tests for /api/v1/repos endpoints."""

from pathlib import Path

import pytest
from app.api.v1.repos import get_token_store
from app.db.base import Base
from app.db.session import dispose_engine, get_engine
from app.github_connector.auth import GitHubTokenStore
from app.main import create_app
from fastapi.testclient import TestClient
from git import Repo


def _init_temp_repo(path: Path) -> None:
    repo = Repo.init(path, initial_branch="main")
    (path / "main.py").write_text("def hello() -> str:\n    return 'world'\n", encoding="utf-8")
    with repo.config_writer() as cw:
        cw.set_value("user", "name", "Tester")
        cw.set_value("user", "email", "tester@example.com")
    repo.index.add(["main.py"])
    repo.index.commit("feat: initial hello")
    repo.close()


class _InMemoryTokenStore(GitHubTokenStore):
    def __init__(self) -> None:
        super().__init__()
        self._token: str | None = None

    def save_token(self, token: str) -> None:
        self._token = token.strip()

    def get_token(self) -> str | None:
        return self._token

    def delete_token(self) -> bool:
        existed = self._token is not None
        self._token = None
        return existed


@pytest.fixture
async def _db_tables() -> None:
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await dispose_engine()


async def test_repos_lifecycle_endpoints(tmp_path: Path, _db_tables: None) -> None:
    repo_dir = tmp_path / "my_local_repo"
    _init_temp_repo(repo_dir)

    app = create_app()
    fake_store = _InMemoryTokenStore()
    app.dependency_overrides[get_token_store] = lambda: fake_store

    with TestClient(app) as client:
        # Token status initially unconfigured
        status_resp = client.get("/api/v1/repos/github/token/status")
        assert status_resp.status_code == 200
        assert status_resp.json()["configured"] is False

        # Connect local repo
        create_resp = client.post(
            "/api/v1/repos",
            json={"source_type": "local", "location": str(repo_dir)},
        )
        assert create_resp.status_code == 201
        created = create_resp.json()
        repo_id = created["id"]
        assert created["name"] == "my_local_repo"
        assert created["latest_snapshot"]["file_count"] == 1
        assert "Python" in created["latest_snapshot"]["profile"]["languages"]

        # List & get
        list_resp = client.get("/api/v1/repos")
        assert list_resp.status_code == 200
        assert len(list_resp.json()) == 1

        get_resp = client.get(f"/api/v1/repos/{repo_id}")
        assert get_resp.status_code == 200

        # Branches & commits
        branches_resp = client.get(f"/api/v1/repos/{repo_id}/branches")
        assert branches_resp.status_code == 200
        assert branches_resp.json()[0]["name"] == "main"

        commits_resp = client.get(f"/api/v1/repos/{repo_id}/commits")
        assert commits_resp.status_code == 200
        assert commits_resp.json()[0]["message"] == "feat: initial hello"

        # Sync
        sync_resp = client.post(f"/api/v1/repos/{repo_id}/sync")
        assert sync_resp.status_code == 200
        assert sync_resp.json()["status"] == "READY"

        # Delete
        del_resp = client.delete(f"/api/v1/repos/{repo_id}")
        assert del_resp.status_code == 204

        missing_resp = client.get(f"/api/v1/repos/{repo_id}")
        assert missing_resp.status_code == 404

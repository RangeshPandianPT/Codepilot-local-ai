"""Repository connection, discovery, Git metadata, and GitHub auth endpoints."""

from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ValidationError
from app.db.models.repository import Repository, RepositorySnapshot
from app.db.session import get_db_session
from app.github_connector.auth import GitHubTokenStore
from app.github_connector.client import GitHubClient
from app.github_connector.schemas import GitHubAuthStatus
from app.repo_manager.git_ops import BranchInfo, CommitInfo
from app.repo_manager.manager import RepositoryManager
from app.repo_manager.structure_analyzer import ProjectProfile

router = APIRouter(prefix="/repos", tags=["repositories"])


def get_token_store() -> GitHubTokenStore:
    """Dependency returning the OS keyring GitHub token store."""
    return GitHubTokenStore()


def get_repo_manager(
    token_store: GitHubTokenStore = Depends(get_token_store),
) -> RepositoryManager:
    """Dependency returning RepositoryManager."""
    return RepositoryManager(token_store=token_store)


class ConnectRepoRequest(BaseModel):
    """Request payload to connect a local Git repo or clone a GitHub repo."""

    source_type: Literal["local", "github"]
    location: str = Field(min_length=1)
    name: str | None = None
    branch: str | None = None
    shallow: bool = True


class SnapshotResponse(BaseModel):
    """Repository snapshot metadata and structure profile."""

    id: str
    commit_sha: str
    branch_name: str
    status: str
    file_count: int
    indexed_at: datetime
    profile: ProjectProfile


class RepositoryResponse(BaseModel):
    """Registered repository response payload."""

    id: str
    name: str
    source_type: str
    local_path: str
    remote_url: str | None
    default_branch: str
    created_at: datetime
    latest_snapshot: SnapshotResponse | None = None


class GitHubTokenRequest(BaseModel):
    """Request payload to store a GitHub Personal Access Token."""

    token: str = Field(min_length=1)


def _to_snapshot_response(snapshot: RepositorySnapshot) -> SnapshotResponse:
    return SnapshotResponse(
        id=snapshot.id,
        commit_sha=snapshot.commit_sha,
        branch_name=snapshot.branch_name,
        status=snapshot.status,
        file_count=snapshot.file_count,
        indexed_at=snapshot.indexed_at,
        profile=ProjectProfile.model_validate_json(snapshot.profile_json),
    )


def _to_repo_response(repo: Repository) -> RepositoryResponse:
    latest = _to_snapshot_response(repo.snapshots[0]) if repo.snapshots else None
    return RepositoryResponse(
        id=repo.id,
        name=repo.name,
        source_type=repo.source_type,
        local_path=repo.local_path,
        remote_url=repo.remote_url,
        default_branch=repo.default_branch,
        created_at=repo.created_at,
        latest_snapshot=latest,
    )


@router.post("/github/token", response_model=GitHubAuthStatus)
async def save_github_token(
    payload: GitHubTokenRequest,
    token_store: GitHubTokenStore = Depends(get_token_store),
) -> GitHubAuthStatus:
    """Store a GitHub PAT in the OS keyring and verify it."""
    token_store.save_token(payload.token)
    client = GitHubClient(token=token_store.get_token())
    return await client.verify_auth()


@router.get("/github/token/status", response_model=GitHubAuthStatus)
async def get_github_token_status(
    verify: bool = Query(default=False),
    token_store: GitHubTokenStore = Depends(get_token_store),
) -> GitHubAuthStatus:
    """Check whether a GitHub PAT is stored (and optionally verify with GitHub)."""
    token = token_store.get_token()
    if not token:
        return GitHubAuthStatus(configured=False, authenticated=False)
    if not verify:
        return GitHubAuthStatus(configured=True, authenticated=False)
    return await GitHubClient(token=token).verify_auth()


@router.delete("/github/token", status_code=status.HTTP_204_NO_CONTENT)
async def delete_github_token(
    token_store: GitHubTokenStore = Depends(get_token_store),
) -> None:
    """Remove any stored GitHub PAT from the OS keyring."""
    token_store.delete_token()


@router.post("", response_model=RepositoryResponse, status_code=status.HTTP_201_CREATED)
async def connect_repository(
    payload: ConnectRepoRequest,
    session: AsyncSession = Depends(get_db_session),
    manager: RepositoryManager = Depends(get_repo_manager),
) -> RepositoryResponse:
    """Connect a local Git repository or clone an authorized GitHub repository."""
    if payload.source_type == "local":
        repo = await manager.connect_local(
            session,
            local_path=payload.location,
            name=payload.name,
        )
    elif payload.source_type == "github":
        repo = await manager.connect_github(
            session,
            location=payload.location,
            branch=payload.branch,
            shallow=payload.shallow,
        )
    else:  # pragma: no cover
        raise ValidationError("Unsupported repository source_type.")
    return _to_repo_response(repo)


@router.get("", response_model=list[RepositoryResponse])
async def list_repositories(
    session: AsyncSession = Depends(get_db_session),
    manager: RepositoryManager = Depends(get_repo_manager),
) -> list[RepositoryResponse]:
    """List all connected repositories."""
    repos = await manager.list_repositories(session)
    return [_to_repo_response(r) for r in repos]


@router.get("/{repo_id}", response_model=RepositoryResponse)
async def get_repository(
    repo_id: str,
    session: AsyncSession = Depends(get_db_session),
    manager: RepositoryManager = Depends(get_repo_manager),
) -> RepositoryResponse:
    """Retrieve repository metadata and latest structure snapshot."""
    repo = await manager.get_repository(session, repo_id)
    return _to_repo_response(repo)


@router.post("/{repo_id}/sync", response_model=SnapshotResponse)
async def sync_repository(
    repo_id: str,
    session: AsyncSession = Depends(get_db_session),
    manager: RepositoryManager = Depends(get_repo_manager),
) -> SnapshotResponse:
    """Re-scan repository structure and record a fresh snapshot."""
    snapshot = await manager.sync_repository(session, repo_id)
    return _to_snapshot_response(snapshot)


@router.get("/{repo_id}/branches", response_model=list[BranchInfo])
async def list_branches(
    repo_id: str,
    session: AsyncSession = Depends(get_db_session),
    manager: RepositoryManager = Depends(get_repo_manager),
) -> list[BranchInfo]:
    """List local branches for a connected repository."""
    return await manager.list_branches(session, repo_id)


@router.get("/{repo_id}/commits", response_model=list[CommitInfo])
async def list_commits(
    repo_id: str,
    limit: int = Query(default=20, ge=1, le=100),
    session: AsyncSession = Depends(get_db_session),
    manager: RepositoryManager = Depends(get_repo_manager),
) -> list[CommitInfo]:
    """List recent commits for a connected repository."""
    return await manager.list_commits(session, repo_id, limit=limit)


@router.delete("/{repo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_repository(
    repo_id: str,
    delete_workspace_files: bool = Query(default=False),
    session: AsyncSession = Depends(get_db_session),
    manager: RepositoryManager = Depends(get_repo_manager),
) -> None:
    """Disconnect a repository and optionally remove its managed clone directory."""
    await manager.delete_repository(
        session,
        repo_id,
        delete_workspace_files=delete_workspace_files,
    )

"""RepositoryManager orchestrating local/GitHub connection, snapshots, and audit logs."""

import json
import shutil
from pathlib import Path
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import get_settings
from app.core.exceptions import NotFoundError, ValidationError
from app.core.security import resolve_safe_path
from app.db.models.audit_log import AuditLog
from app.db.models.repository import Repository, RepositorySnapshot
from app.github_connector.auth import GitHubTokenStore
from app.github_connector.client import GitHubClient
from app.repo_manager.git_ops import BranchInfo, CommitInfo, GitOps
from app.repo_manager.structure_analyzer import ProjectProfile, StructureAnalyzer


class RepositoryManager:
    """Service layer for connecting, syncing, inspecting, and deleting repositories."""

    def __init__(
        self,
        *,
        token_store: GitHubTokenStore | None = None,
        analyzer: StructureAnalyzer | None = None,
    ) -> None:
        self._token_store = token_store or GitHubTokenStore()
        self._analyzer = analyzer or StructureAnalyzer()

    async def connect_local(
        self,
        session: AsyncSession,
        *,
        local_path: str,
        name: str | None = None,
    ) -> Repository:
        """Register an existing local Git repository and create its initial snapshot."""
        resolved = Path(local_path).expanduser().resolve()
        GitOps.open_repo(resolved).close()

        existing = await session.scalar(
            select(Repository).where(Repository.local_path == str(resolved))
        )
        if existing is not None:
            raise ValidationError(
                "Repository is already registered.",
                details={"repository_id": existing.id, "local_path": str(resolved)},
            )

        commit_sha, branch_name = GitOps.get_head_info(resolved)
        repo = Repository(
            id=str(uuid4()),
            name=(name or resolved.name).strip(),
            source_type="local",
            local_path=str(resolved),
            remote_url=None,
            default_branch=branch_name,
        )
        snapshot = self._create_snapshot(repo.id, resolved, commit_sha, branch_name)

        session.add(repo)
        session.add(snapshot)
        session.add(
            self._audit("REPO_CONNECTED", repo.id, {"source_type": "local", "path": str(resolved)})
        )
        await session.commit()
        return await self.get_repository(session, repo.id)

    async def connect_github(
        self,
        session: AsyncSession,
        *,
        location: str,
        branch: str | None = None,
        shallow: bool = True,
        github_client: GitHubClient | None = None,
    ) -> Repository:
        """Fetch GitHub metadata, clone into managed workspace, and create snapshot."""
        token = self._token_store.get_token()
        client = github_client or GitHubClient(token=token)
        info = await client.get_repository(location)

        settings = get_settings()
        settings.ensure_directories()
        target_branch = branch or info.default_branch
        workspace_name = f"{info.owner}__{info.name}__{uuid4().hex[:8]}"
        dest_dir = resolve_safe_path(settings.workspace_dir, workspace_name)

        GitOps.clone_repo(
            info.clone_url,
            dest_dir,
            branch=target_branch,
            token=token,
            depth=1 if shallow else None,
        ).close()

        commit_sha, active_branch = GitOps.get_head_info(dest_dir)
        repo = Repository(
            id=str(uuid4()),
            name=info.full_name,
            source_type="github",
            local_path=str(dest_dir),
            remote_url=info.html_url,
            default_branch=active_branch,
        )
        snapshot = self._create_snapshot(repo.id, dest_dir, commit_sha, active_branch)

        session.add(repo)
        session.add(snapshot)
        session.add(
            self._audit(
                "REPO_CONNECTED",
                repo.id,
                {"source_type": "github", "full_name": info.full_name, "branch": active_branch},
            )
        )
        await session.commit()
        return await self.get_repository(session, repo.id)

    async def sync_repository(self, session: AsyncSession, repo_id: str) -> RepositorySnapshot:
        """Re-analyze the repository and record a new snapshot."""
        repo = await self.get_repository(session, repo_id)
        repo_path = Path(repo.local_path)
        commit_sha, branch_name = GitOps.get_head_info(repo_path)
        snapshot = self._create_snapshot(repo.id, repo_path, commit_sha, branch_name)

        session.add(snapshot)
        session.add(
            self._audit("REPO_SYNCED", repo.id, {"commit_sha": commit_sha, "branch": branch_name})
        )
        await session.commit()
        await session.refresh(snapshot)
        return snapshot

    async def list_repositories(self, session: AsyncSession) -> list[Repository]:
        """Return all registered repositories with their snapshots."""
        result = await session.scalars(
            select(Repository)
            .options(selectinload(Repository.snapshots))
            .order_by(Repository.created_at.desc())
        )
        return list(result.all())

    async def get_repository(self, session: AsyncSession, repo_id: str) -> Repository:
        """Fetch a single repository by ID or raise NotFoundError."""
        repo = await session.scalar(
            select(Repository)
            .options(selectinload(Repository.snapshots))
            .where(Repository.id == repo_id)
        )
        if repo is None:
            raise NotFoundError("Repository not found.", details={"repo_id": repo_id})
        return repo

    async def list_branches(self, session: AsyncSession, repo_id: str) -> list[BranchInfo]:
        """List local Git branches for a registered repository."""
        repo = await self.get_repository(session, repo_id)
        return GitOps.list_branches(Path(repo.local_path))

    async def list_commits(
        self, session: AsyncSession, repo_id: str, *, limit: int = 20
    ) -> list[CommitInfo]:
        """List recent Git commits for a registered repository."""
        repo = await self.get_repository(session, repo_id)
        return GitOps.list_commits(Path(repo.local_path), limit=limit)

    async def delete_repository(
        self,
        session: AsyncSession,
        repo_id: str,
        *,
        delete_workspace_files: bool = False,
    ) -> None:
        """Delete repository metadata and optionally remove managed clone directory."""
        repo = await self.get_repository(session, repo_id)
        local_path = Path(repo.local_path)
        source_type = repo.source_type

        await session.delete(repo)
        session.add(
            self._audit(
                "REPO_DELETED",
                repo_id,
                {"delete_workspace_files": delete_workspace_files, "source_type": source_type},
            )
        )
        await session.commit()

        if delete_workspace_files and source_type == "github" and local_path.exists():
            settings = get_settings()
            if local_path.resolve().is_relative_to(settings.workspace_dir.resolve()):
                shutil.rmtree(local_path, ignore_errors=True)

    def _create_snapshot(
        self,
        repo_id: str,
        repo_path: Path,
        commit_sha: str,
        branch_name: str,
    ) -> RepositorySnapshot:
        profile: ProjectProfile = self._analyzer.analyze(repo_path)
        return RepositorySnapshot(
            id=str(uuid4()),
            repository_id=repo_id,
            commit_sha=commit_sha,
            branch_name=branch_name,
            status="READY",
            file_count=profile.total_files,
            profile_json=profile.model_dump_json(),
        )

    @staticmethod
    def _audit(event_type: str, target_resource: str, details: dict[str, object]) -> AuditLog:
        return AuditLog(
            id=str(uuid4()),
            event_type=event_type,
            actor="user",
            target_resource=target_resource,
            details_json=json.dumps(details),
            status="SUCCESS",
        )

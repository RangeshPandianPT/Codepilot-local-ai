"""Hardened GitPython wrapper for local and cloned repositories."""

import base64
from datetime import UTC, datetime
from pathlib import Path

from git import GitCommandError, InvalidGitRepositoryError, NoSuchPathError, Repo
from pydantic import BaseModel

from app.core.exceptions import ExternalServiceError, NotFoundError, ValidationError
from app.core.security import redact_secrets


class BranchInfo(BaseModel):
    """Git branch metadata."""

    name: str
    is_current: bool
    commit_sha: str


class CommitInfo(BaseModel):
    """Git commit metadata."""

    sha: str
    short_sha: str
    message: str
    author: str
    authored_at: datetime


class GitOps:
    """Provides safe Git operations using GitPython."""

    @staticmethod
    def open_repo(repo_path: Path) -> Repo:
        """Open and validate an existing Git repository."""
        if not repo_path.exists():
            raise NotFoundError(
                "Repository path does not exist.",
                details={"path": str(repo_path)},
            )
        try:
            return Repo(repo_path)
        except (InvalidGitRepositoryError, NoSuchPathError) as exc:
            raise ValidationError(
                "Target directory is not a valid Git repository.",
                details={"path": str(repo_path)},
            ) from exc

    @staticmethod
    def clone_repo(
        clone_url: str,
        dest_dir: Path,
        *,
        branch: str | None = None,
        token: str | None = None,
        depth: int | None = 1,
    ) -> Repo:
        """Clone a remote Git repository into dest_dir without persisting tokens."""
        if dest_dir.exists() and any(dest_dir.iterdir()):
            raise ValidationError(
                "Destination workspace directory already exists and is not empty.",
                details={"dest_dir": str(dest_dir)},
            )

        dest_dir.parent.mkdir(parents=True, exist_ok=True)
        kwargs: dict[str, object] = {}
        if branch:
            kwargs["branch"] = branch
        if depth is not None and depth > 0:
            kwargs["depth"] = depth
        if token:
            basic = base64.b64encode(f"x-access-token:{token}".encode()).decode("ascii")
            kwargs["c"] = f"http.extraheader=Authorization: Basic {basic}"

        try:
            return Repo.clone_from(clone_url, str(dest_dir), **kwargs)  # type: ignore[arg-type]
        except GitCommandError as exc:
            raise ExternalServiceError(
                "Failed to clone Git repository.",
                details={"reason": redact_secrets(str(exc))},
            ) from exc

    @classmethod
    def get_head_info(cls, repo_path: Path) -> tuple[str, str]:
        """Return (commit_sha, branch_name) for the repository HEAD."""
        repo = cls.open_repo(repo_path)
        try:
            branch_name = (
                "HEAD (detached)" if repo.head.is_detached else repo.active_branch.name
            )
            commit_sha = repo.head.commit.hexsha
            return commit_sha, branch_name
        except ValueError:
            return "0" * 40, "unborn"
        finally:
            repo.close()

    @classmethod
    def list_branches(cls, repo_path: Path) -> list[BranchInfo]:
        """List local branches in the repository."""
        repo = cls.open_repo(repo_path)
        try:
            active_name = None if repo.head.is_detached else repo.active_branch.name
            branches: list[BranchInfo] = []
            for head in repo.heads:
                branches.append(
                    BranchInfo(
                        name=head.name,
                        is_current=head.name == active_name,
                        commit_sha=head.commit.hexsha,
                    )
                )
            return branches
        finally:
            repo.close()

    @classmethod
    def list_commits(cls, repo_path: Path, *, limit: int = 20) -> list[CommitInfo]:
        """List recent commits reachable from HEAD."""
        repo = cls.open_repo(repo_path)
        try:
            commits: list[CommitInfo] = []
            try:
                iterator = repo.iter_commits(max_count=max(1, min(limit, 100)))
                for commit in iterator:
                    authored = datetime.fromtimestamp(commit.authored_date, tz=UTC)
                    commits.append(
                        CommitInfo(
                            sha=commit.hexsha,
                            short_sha=commit.hexsha[:7],
                            message=str(commit.summary),
                            author=str(commit.author.name or "unknown"),
                            authored_at=authored,
                        )
                    )
            except ValueError:
                return []
            return commits
        finally:
            repo.close()

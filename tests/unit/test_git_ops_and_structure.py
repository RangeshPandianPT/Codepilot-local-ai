"""Unit tests for GitOps and StructureAnalyzer using temporary Git repositories."""

from pathlib import Path

import pytest
from app.core.exceptions import NotFoundError, ValidationError
from app.repo_manager.git_ops import GitOps
from app.repo_manager.structure_analyzer import StructureAnalyzer
from git import Repo


def _create_sample_git_repo(root: Path) -> Path:
    repo = Repo.init(root, initial_branch="main")
    (root / ".gitignore").write_text("*.log\nignored_dir/\n", encoding="utf-8")
    (root / "pyproject.toml").write_text(
        '[project]\nname = "sample"\ndependencies = ["fastapi>=0.115", "pytest>=8.0"]\n',
        encoding="utf-8",
    )
    (root / "app").mkdir()
    (root / "app" / "main.py").write_text("print('hello')\n", encoding="utf-8")
    (root / "tests").mkdir()
    (root / "tests" / "test_main.py").write_text(
        "def test_ok():\n    assert True\n", encoding="utf-8"
    )
    (root / "debug.log").write_text("should be ignored\n", encoding="utf-8")
    (root / "ignored_dir").mkdir()
    (root / "ignored_dir" / "secret.py").write_text("x = 1\n", encoding="utf-8")

    with repo.config_writer() as cw:
        cw.set_value("user", "name", "Test User")
        cw.set_value("user", "email", "test@example.com")

    repo.index.add([".gitignore", "pyproject.toml", "app/main.py", "tests/test_main.py"])
    repo.index.commit("Initial commit")
    repo.close()
    return root


def test_git_ops_reads_branches_and_commits(tmp_path: Path) -> None:
    repo_dir = _create_sample_git_repo(tmp_path / "sample_repo")

    sha, branch = GitOps.get_head_info(repo_dir)
    assert len(sha) == 40
    assert branch == "main"

    branches = GitOps.list_branches(repo_dir)
    assert len(branches) == 1
    assert branches[0].name == "main"
    assert branches[0].is_current is True

    commits = GitOps.list_commits(repo_dir, limit=5)
    assert len(commits) == 1
    assert commits[0].message == "Initial commit"
    assert commits[0].author == "Test User"


def test_git_ops_rejects_missing_or_non_git_dir(tmp_path: Path) -> None:
    with pytest.raises(NotFoundError):
        GitOps.open_repo(tmp_path / "does_not_exist")

    plain_dir = tmp_path / "plain"
    plain_dir.mkdir()
    with pytest.raises(ValidationError):
        GitOps.open_repo(plain_dir)


def test_structure_analyzer_detects_languages_frameworks_and_ignores(tmp_path: Path) -> None:
    repo_dir = _create_sample_git_repo(tmp_path / "sample_repo")
    profile = StructureAnalyzer().analyze(repo_dir)

    assert "Python" in profile.languages
    assert "FastAPI" in profile.frameworks
    assert "pytest" in profile.frameworks
    assert "pip/pyproject" in profile.package_managers
    assert "app/main.py" in profile.entry_points
    assert "tests" in profile.test_directories
    assert "pyproject.toml" in profile.config_files
    assert "debug.log" not in profile.files
    assert "ignored_dir/secret.py" not in profile.files

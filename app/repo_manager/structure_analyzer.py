"""Repository structure, language, framework, and entry-point analyzer."""

import json
import tomllib
from collections import Counter
from pathlib import Path
from typing import Any

import pathspec
from pydantic import BaseModel, Field

_DEFAULT_IGNORES = [
    ".git/",
    ".venv/",
    "venv/",
    "node_modules/",
    "__pycache__/",
    ".pytest_cache/",
    ".ruff_cache/",
    ".mypy_cache/",
    "dist/",
    "build/",
    ".eggs/",
    "*.egg-info/",
]

_EXT_TO_LANGUAGE: dict[str, str] = {
    ".py": "Python",
    ".pyi": "Python",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".go": "Go",
    ".rs": "Rust",
    ".java": "Java",
    ".sql": "SQL",
    ".md": "Markdown",
    ".yml": "YAML",
    ".yaml": "YAML",
    ".toml": "TOML",
    ".json": "JSON",
}

_BINARY_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".ico",
    ".pdf",
    ".zip",
    ".tar",
    ".gz",
    ".whl",
    ".exe",
    ".dll",
    ".so",
    ".dylib",
    ".pyc",
    ".db",
    ".sqlite",
}

_PYTHON_FRAMEWORKS: dict[str, str] = {
    "fastapi": "FastAPI",
    "django": "Django",
    "flask": "Flask",
    "pyside6": "PySide6",
    "sqlalchemy": "SQLAlchemy",
    "pydantic": "Pydantic",
    "pytest": "pytest",
}

_JS_FRAMEWORKS: dict[str, str] = {
    "react": "React",
    "next": "Next.js",
    "vue": "Vue",
    "vite": "Vite",
    "tailwindcss": "Tailwind CSS",
    "express": "Express",
}

_ENTRY_POINT_NAMES = {
    "main.py",
    "app.py",
    "cli.py",
    "manage.py",
    "wsgi.py",
    "asgi.py",
    "index.ts",
    "index.js",
    "main.ts",
}

_CONFIG_FILE_NAMES = {
    "pyproject.toml",
    "requirements.txt",
    "setup.py",
    "package.json",
    "tsconfig.json",
    "alembic.ini",
    "dockerfile",
    "docker-compose.yml",
    "docker-compose.yaml",
    ".env.example",
}

_TEST_DIR_NAMES = {"tests", "test", "__tests__"}


class ProjectProfile(BaseModel):
    """Structured profile of a repository's layout and technologies."""

    languages: list[str] = Field(default_factory=list)
    language_counts: dict[str, int] = Field(default_factory=dict)
    frameworks: list[str] = Field(default_factory=list)
    package_managers: list[str] = Field(default_factory=list)
    entry_points: list[str] = Field(default_factory=list)
    test_directories: list[str] = Field(default_factory=list)
    config_files: list[str] = Field(default_factory=list)
    total_files: int = 0
    skipped_files: int = 0
    files: list[str] = Field(default_factory=list)


class StructureAnalyzer:
    """Walks a repository respecting .gitignore and extracts ProjectProfile."""

    def __init__(
        self,
        *,
        max_file_size_bytes: int = 1_048_576,
        max_files: int = 10_000,
    ) -> None:
        self._max_file_size_bytes = max_file_size_bytes
        self._max_files = max_files

    @staticmethod
    def _build_ignore_spec(repo_root: Path) -> pathspec.PathSpec[Any]:
        patterns = list(_DEFAULT_IGNORES)
        gitignore = repo_root / ".gitignore"
        if gitignore.is_file():
            lines = gitignore.read_text(encoding="utf-8", errors="ignore").splitlines()
            patterns.extend(lines)
        return pathspec.PathSpec.from_lines("gitignore", patterns)

    def analyze(self, repo_root: Path) -> ProjectProfile:
        """Analyze repository structure and return a ProjectProfile."""
        root = repo_root.resolve()
        ignore_spec = self._build_ignore_spec(root)

        lang_counts: Counter[str] = Counter()
        discovered_files: list[str] = []
        entry_points: list[str] = []
        config_files: list[str] = []
        test_dirs: set[str] = set()
        skipped = 0

        for path in sorted(root.rglob("*")):
            if path.is_dir():
                rel_dir = path.relative_to(root).as_posix()
                if not ignore_spec.match_file(f"{rel_dir}/") and path.name in _TEST_DIR_NAMES:
                    test_dirs.add(rel_dir)
                continue

            rel_posix = path.relative_to(root).as_posix()
            if ignore_spec.match_file(rel_posix):
                continue

            suffix = path.suffix.lower()
            if suffix in _BINARY_EXTENSIONS or path.stat().st_size > self._max_file_size_bytes:
                skipped += 1
                continue

            if len(discovered_files) >= self._max_files:
                skipped += 1
                continue

            discovered_files.append(rel_posix)

            language = _EXT_TO_LANGUAGE.get(suffix)
            if language:
                lang_counts[language] += 1

            lower_name = path.name.lower()
            if lower_name in _ENTRY_POINT_NAMES:
                entry_points.append(rel_posix)
            if lower_name in _CONFIG_FILE_NAMES:
                config_files.append(rel_posix)

        frameworks, pkg_managers = self._detect_frameworks_and_managers(root)
        languages = [lang for lang, _ in lang_counts.most_common()]

        return ProjectProfile(
            languages=languages,
            language_counts=dict(lang_counts),
            frameworks=sorted(frameworks),
            package_managers=sorted(pkg_managers),
            entry_points=sorted(entry_points),
            test_directories=sorted(test_dirs),
            config_files=sorted(config_files),
            total_files=len(discovered_files),
            skipped_files=skipped,
            files=discovered_files,
        )

    def _detect_frameworks_and_managers(self, root: Path) -> tuple[set[str], set[str]]:
        frameworks: set[str] = set()
        managers: set[str] = set()

        pyproject = root / "pyproject.toml"
        if pyproject.is_file():
            managers.add("pip/pyproject")
            self._inspect_pyproject(pyproject, frameworks)

        if (root / "uv.lock").is_file():
            managers.add("uv")

        req_txt = root / "requirements.txt"
        if req_txt.is_file():
            managers.add("pip")
            content = req_txt.read_text(encoding="utf-8", errors="ignore").lower()
            for pkg, label in _PYTHON_FRAMEWORKS.items():
                if pkg in content:
                    frameworks.add(label)

        pkg_json = root / "package.json"
        if pkg_json.is_file():
            managers.add("npm")
            self._inspect_package_json(pkg_json, frameworks)

        if (root / "pnpm-lock.yaml").is_file():
            managers.add("pnpm")

        return frameworks, managers

    @staticmethod
    def _inspect_pyproject(pyproject: Path, frameworks: set[str]) -> None:
        try:
            data = tomllib.loads(pyproject.read_text(encoding="utf-8", errors="ignore"))
        except tomllib.TOMLDecodeError:
            return
        project = data.get("project", {})
        deps: list[str] = list(project.get("dependencies", []))
        opt_deps = project.get("optional-dependencies", {})
        if isinstance(opt_deps, dict):
            for group in opt_deps.values():
                if isinstance(group, list):
                    deps.extend(group)
        joined = " ".join(str(d).lower() for d in deps)
        for pkg, label in _PYTHON_FRAMEWORKS.items():
            if pkg in joined:
                frameworks.add(label)

    @staticmethod
    def _inspect_package_json(pkg_json: Path, frameworks: set[str]) -> None:
        try:
            data = json.loads(pkg_json.read_text(encoding="utf-8", errors="ignore"))
        except json.JSONDecodeError:
            return
        all_deps: set[str] = set()
        for key in ("dependencies", "devDependencies"):
            section = data.get(key)
            if isinstance(section, dict):
                all_deps.update(str(k).lower() for k in section)
        for pkg, label in _JS_FRAMEWORKS.items():
            if pkg in all_deps:
                frameworks.add(label)

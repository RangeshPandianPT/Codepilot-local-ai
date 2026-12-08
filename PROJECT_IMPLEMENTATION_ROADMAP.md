# Local AI Software Engineer — Project Implementation Roadmap

**Document Version:** 1.0.0  
**Status:** Blueprint / Pre-Implementation  
**Target Primary LLM:** Qwen 2.5 Coder 7B / Qwen 7B (Local Quantized Inference)  
**Primary Language:** Python 3.11+  

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Project Vision and Objectives](#2-project-vision-and-objectives)
3. [Functional Requirements](#3-functional-requirements)
4. [Non-Functional Requirements](#4-non-functional-requirements)
5. [Technology Stack](#5-technology-stack)
6. [System Architecture](#6-system-architecture)
7. [Component Responsibilities](#7-component-responsibilities)
8. [Data Flow Diagrams](#8-data-flow-diagrams)
9. [Proposed Project Folder Structure](#9-proposed-project-folder-structure)
10. [Database Architecture](#10-database-architecture)
11. [Local LLM Architecture](#11-local-llm-architecture)
12. [Repository Understanding Pipeline](#12-repository-understanding-pipeline)
13. [Bug Detection and Fix Generation](#13-bug-detection-and-fix-generation)
14. [Unit Test Generation Pipeline](#14-unit-test-generation-pipeline)
15. [Sandbox Security Architecture](#15-sandbox-security-architecture)
16. [GitHub Pull Request Review Architecture](#16-github-pull-request-review-architecture)
17. [UI/UX Design System and Visual Identity](#17-uiux-design-system-and-visual-identity)
18. [Detailed Phase-by-Phase Implementation](#18-detailed-phase-by-phase-implementation)
19. [Hardware and Resource Requirements](#19-hardware-and-resource-requirements)
20. [Security and Threat Model](#20-security-and-threat-model)
21. [Testing and Validation Strategy](#21-testing-and-validation-strategy)
22. [Performance Benchmarking](#22-performance-benchmarking)
23. [Development Timeline and Dependencies](#23-development-timeline-and-dependencies)
24. [Risk Assessment and Mitigation](#24-risk-assessment-and-mitigation)
25. [Future Enhancements](#25-future-enhancements)
26. [Project Progress Tracker](#26-project-progress-tracker)
27. [Development Log Template](#27-development-log-template)
28. [Final Definition of Done](#28-final-definition-of-done)

---

## 1. Executive Summary

The **Local AI Software Engineer** is a privacy-first, locally executed software engineering assistant designed to ingest local Git repositories and authorized GitHub repositories, construct a structural and semantic index of the codebase, and assist developers across the software development lifecycle.

Unlike cloud-dependent coding assistants that transmit proprietary source code to external APIs, this system runs its primary language model (**Qwen 7B**) locally on consumer or workstation hardware. To compensate for the smaller parameter footprint of a 7B-class model compared to frontier cloud models, the architecture pairs **deterministic program analysis** (Python `ast` parsing, Ruff, Pylint, Bandit, Coverage.py, and Git diff analysis) with **hybrid retrieval-augmented generation (RAG)** and **isolated Docker-based sandbox execution**.

Key architectural principles:
- **Deterministic First, AI Second:** Syntax errors, unused imports, undefined names, cyclomatic complexity, and known security anti-patterns are detected deterministically before invoking the LLM. AI findings are explicitly labeled as probabilistic suggestions with evidence references.
- **Human-in-the-Loop Safety:** The system never modifies repository files, applies patches, executes untrusted code on the host, or publishes GitHub PR comments without explicit user approval.
- **Modular & Swappable:** The LLM runtime, vector store, language parsers, and frontend communicate through strict Python interfaces and REST/SSE APIs, allowing Qwen 7B, embedding models, or UI clients to be upgraded independently.

---

## 2. Project Vision and Objectives

### 2.1 Vision
Provide individual developers and engineering teams with an autonomous-capable, inspectable, and completely local engineering assistant that understands full-repository context, surfaces actionable defects, proposes verifiable patches, generates validated `pytest` suites, and performs thorough pull request reviews without leaking source code or credentials.

### 2.2 Core Objectives
1. **Complete Local Privacy:** All code parsing, indexing, embedding generation, LLM inference, and test execution occur locally; external network access is restricted exclusively to explicit GitHub API/Git operations authorized by the user.
2. **Deep Repository Comprehension:** Combine AST-derived symbol/call graphs with hybrid vector + keyword retrieval so the assistant answers questions and reasons across multi-file boundaries.
3. **Verifiable Defect & Fix Lifecycle:** Separate deterministic static analysis from AI-driven logical bug detection, generate unified diffs for proposed fixes, validate syntax/linting, and support atomic rollback.
4. **Validated Test Generation:** Generate `pytest` unit tests targeting normal, edge, and error paths, execute them inside a resource-capped, network-isolated Docker sandbox, and report Coverage.py metrics.
5. **Actionable PR Reviews:** Analyze GitHub pull request diffs against full repository context, classify findings by severity, and produce structured review reports with optional, explicitly approved comment publishing.

---

## 3. Functional Requirements

### 3.1 Repository Connection and Understanding
- Connect to public or private GitHub repositories using Personal Access Tokens (PAT) or GitHub App/OAuth credentials.
- Connect to existing local Git repositories via filesystem path validation.
- Clone remote repositories into a managed workspace directory.
- Detect programming languages, frameworks, package managers (`pyproject.toml`, `requirements.txt`, `package.json`), entry points, and test directories.
- Extract symbol tables (modules, classes, methods, functions), import graphs, and call relationships.
- Build a searchable hybrid index (semantic embeddings + lexical/BM25/SQLite FTS5) for repository-wide Q&A.

### 3.2 AI-Powered Code Explanation
- Explain individual functions, classes, methods, and complex code blocks.
- Trace and explain execution flow across functions and modules.
- Identify upstream callers and downstream dependencies.
- Cite exact file paths and 1-based line number ranges in all explanations.
- Answer free-form repository questions grounded in retrieved code chunks.

### 3.3 Static Code Analysis and Bug Detection
- Parse Python source files using Python's built-in `ast` module.
- Detect syntax errors, undefined variables, unused imports, unreachable code, mutable default arguments, bare `except` clauses, and common anti-patterns.
- Integrate Ruff, Pylint (selective rules), and Bandit for deterministic linting and security scanning.
- Run AI-assisted logical bug analysis on targeted functions/modules.
- Classify findings by severity (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`, `INFO`) and source (`STATIC_AST`, `STATIC_LINTER`, `STATIC_SECURITY`, `AI_HEURISTIC`).
- Clearly distinguish deterministic findings from probabilistic AI findings.

### 3.4 AI-Based Fix Suggestions
- Generate candidate fixes for confirmed or suspected bugs with root-cause explanations.
- Display side-by-side original vs. suggested code and standard unified diffs (`--- a/...`, `+++ b/...`).
- Validate generated patches with `ast.parse` and static checks before presenting to the user.
- Require explicit user approval before writing any changes to disk.
- Create pre-patch file snapshots/backups to support one-click rollback.

### 3.5 Unit Test Generation
- Analyze target functions/classes (parameters, type annotations, docstrings, branches, exceptions).
- Generate `pytest` test files covering normal cases, boundary/edge cases, and error/exception cases.
- Identify uncovered branches/functions using Coverage.py.
- Execute generated tests inside an isolated Docker sandbox.
- Parse test failures, distinguish test-generation bugs from actual source bugs, and suggest corrections.
- Never mark generated tests as trusted until they pass sandboxed execution and assertions are validated.

### 3.6 Pull Request Review
- Fetch GitHub PR metadata, base/head commits, changed files, and unified diffs via GitHub REST API.
- Run static analysis on modified files and compare against base branch context.
- Perform AI review focused on regressions, edge cases, security risks, and performance bottlenecks.
- Produce structured review comments anchored to exact file paths and diff line numbers, classified by severity, plus an overall PR summary.
- Default to read-only local report generation; require explicit user confirmation before publishing any comment to GitHub.

### 3.7 Local AI Model Integration
- Use Qwen 7B (specifically `Qwen2.5-Coder-7B-Instruct` quantized to Q4_K_M / Q8_0) as the primary local LLM.
- Support model health checks, loading/unloading, streaming token output, configurable temperature/top-p/context window, token budgeting, timeout/error handling, and structured output validation (JSON/Pydantic).
- Abstract behind a `BaseLLMClient` interface so alternative local or remote models can be swapped without touching business logic.

### 3.8 Sandbox Execution
- Execute untrusted repository code and AI-generated tests inside ephemeral Docker containers.
- Enforce strict CPU, RAM, PIDs, execution timeout, read-only root filesystem, non-root user, dropped Linux capabilities (`--cap-drop=ALL`), and `--network=none` by default.
- Control dependency installation via pre-built base images or an offline/hash-verified wheel cache rather than arbitrary runtime `pip install` with open internet access.
- Capture stdout, stderr, exit codes, and coverage artifacts; guarantee container cleanup on timeout or crash.

---

## 4. Non-Functional Requirements

| Category | Requirement | Target / Constraint |
|---|---|---|
| **Privacy** | Zero telemetry; zero outbound code transmission | 100% local processing except user-initiated GitHub API/Git calls |
| **Security** | Host isolation for untrusted code; safe token storage | Docker isolation; OS keyring / encrypted secret store; path traversal guards |
| **Performance** | Responsive UI and acceptable local inference | Sub-second static analysis; streaming LLM tokens >= 15 tok/s on 8GB VRAM GPU |
| **Reliability** | Graceful degradation under OOM or LLM malformation | Retry/repair JSON parser; CPU fallback for LLM; atomic file writes |
| **Maintainability** | Modular architecture with strict separation of concerns | Typed Python 3.11+, Pydantic schemas, >= 80% unit test coverage on core logic |
| **Extensibility** | Multi-language parser & swappable LLM/vector backends | Abstract base classes for Parsers, LLMClient, VectorStore, and SandboxRunner |
| **Portability** | Cross-platform developer support | Windows 11, Linux (Ubuntu 22.04+), macOS (Apple Silicon) |

---

## 5. Technology Stack

Each technology below was evaluated against local hardware constraints, Python ecosystem maturity, and modularity requirements.

| Component | Selected Technology | Rationale | Alternatives Considered & Trade-offs |
|---|---|---|---|
| **Main Language** | **Python 3.11+** | Native `ast` module, rich ML/AI ecosystem, FastAPI, GitPython, pytest. | TypeScript/Rust (lacks native Python AST & scientific/ML tooling). |
| **Primary LLM** | **Qwen2.5-Coder-7B-Instruct (GGUF Q4_K_M / Q8_0)** | State-of-the-art 7B coding/reasoning performance; fits in 6–8 GB VRAM (Q4_K_M). | Llama-3-8B, DeepSeek-Coder-6.7B (Qwen2.5-Coder outperforms on HumanEval/MBPP). |
| **Model Runtime** | **Ollama (Primary) + llama-cpp-python (Fallback/Embedded)** | Ollama provides simple model management, GPU/CPU offloading, streaming REST API, and OpenAI-compatible endpoints. `llama-cpp-python` allows in-process fallback if needed. | vLLM (Linux-only/high VRAM overhead), HuggingFace Transformers (slower quantized inference on Windows). |
| **Code Parsing** | **Python `ast` (Primary) + `tree-sitter` (Phase 3+ Extensibility)** | `ast` is zero-dependency and exact for Python; `tree-sitter` enables incremental multi-language parsing (JS/TS/Go/Java) later. | `libcst` (heavier; needed only if concrete syntax formatting preservation is required). |
| **Static Analysis** | **Ruff + Bandit + Custom AST Rules** | Ruff replaces Flake8/isort/pyupgrade at 10–100x speed in Rust; Bandit covers Python security CWEs. | Pylint (much slower on large repos; optional secondary profile only). |
| **Git Integration** | **GitPython + `git` CLI subprocess (hardened)** | GitPython handles commits, branches, and diffs cleanly; hardened CLI handles shallow clones with explicit env vars. | `pygit2` (libgit2 C-binding build issues on Windows). |
| **GitHub Integration** | **PyGithub / `httpx` against GitHub REST API v3** | `httpx` async client gives full control over rate limits, pagination, and timeouts; PyGithub optional for convenience models. | `gh` CLI (requires external binary auth state). |
| **Embeddings** | **`sentence-transformers` (`BAAI/bge-small-en-v1.5` or `nomic-embed-text` via Ollama)** | `nomic-embed-text` via Ollama shares the same runtime (~274 MB) or `bge-small-en-v1.5` (~130 MB CPU/GPU), avoiding duplicate heavy frameworks. | OpenAI Embeddings (violates local privacy requirement). |
| **Vector Search** | **ChromaDB (Embedded Persistent) + SQLite FTS5** | ChromaDB runs embedded in-process with metadata filtering and persistence; SQLite FTS5 provides zero-dependency BM25-like keyword search for hybrid retrieval. | FAISS (no built-in metadata filtering/deletion; requires manual ID mapping), Qdrant (extra server process). |
| **Test & Coverage** | **pytest + Coverage.py (`pytest-cov`)** | Industry standard for Python unit testing and branch/line coverage reporting (JSON/XML output). | `unittest` (verbose boilerplate). |
| **Backend API** | **FastAPI + Uvicorn** | Async-native, automatic OpenAPI docs, Pydantic v2 validation, native SSE/WebSocket streaming for LLM responses. | Flask (lacks native async/SSE ergonomics), Django (too heavy). |
| **Database** | **SQLite + SQLAlchemy 2.0 (Async / `aiosqlite`) + Alembic** | Zero-config single-file relational DB for metadata, findings, snapshots, and audit logs; Alembic handles schema migrations. | PostgreSQL (unnecessary operational overhead for a local desktop/workstation tool). |
| **Sandbox** | **Docker Engine (`docker` Python SDK)** | Kernel-level namespace, cgroup (CPU/RAM/PID), filesystem, and network isolation. | Python `subprocess` (NOT a sandbox — shares host FS, network, and user privileges). |
| **Frontend** | **PySide6 Desktop Application (Qt 6)** | Desktop-first native engineering workspace using a strict Light Theme (`#F7F7F5` / `#FFFFFF`), centralized QSS design tokens, native splitters, `QPlainTextEdit`/`QScintilla` light code editor, and async REST/SSE client talking to FastAPI. Keeps UI and backend cleanly separated. | Web UI (React + TypeScript + Vite) — viable alternative if browser-based remote access is needed later, but PySide6 delivers a cohesive, calm desktop IDE feel with zero Node.js runtime dependency. |
| **Config & Logging** | **Pydantic Settings + `structlog` / Python `logging`** | Type-safe `.env`/YAML config validation; structured JSON + human-readable rotating file logs. | `configparser` (untyped). |

---

## 6. System Architecture

The system follows a **layered, modular monolith** architecture with clear internal boundaries, communicating via typed Python service interfaces and exposed externally through a FastAPI layer.

```mermaid
flowchart TD
    UI["User Interface (PySide6 Desktop)"] -->|REST / SSE| API["API Layer (FastAPI)"]

    subgraph CoreServices["Core Application Services"]
        RM["Repository Manager"]
        GC["GitHub Connector"]
        RSA["Repository Structure Analyzer"]
        SCP["Source Code Parser"]
        AST["AST Analysis Engine"]
        CIE["Code Indexing Engine"]
        ERE["Embedding & Retrieval Engine"]
        BDE["Bug Detection Engine"]
        CFRE["Code Fix Recommendation Engine"]
        UTG["Unit Test Generator"]
        PRRE["Pull Request Review Engine"]
    end

    subgraph AIAndExecution["AI Runtime & Isolated Execution"]
        PCM["Prompt & Context Manager"]
        LLM["Local LLM Interface (Qwen 7B via Ollama)"]
        SEM["Sandbox Execution Manager"]
        DOCKER["Docker Ephemeral Containers"]
    end

    subgraph PersistenceAndAudit["Persistence & Observability"]
        DB["SQLite Database"]
        VDB["ChromaDB + FTS5 Index"]
        LOG["Logging & Audit System"]
    end

    API --> CoreServices
    RM --> GC
    RM --> RSA
    RSA --> SCP
    SCP --> AST
    AST --> CIE
    CIE --> ERE
    ERE --> VDB

    BDE --> AST
    BDE --> PCM
    CFRE --> PCM
    UTG --> PCM
    UTG --> SEM
    PRRE --> GC
    PRRE --> BDE
    PRRE --> PCM

    PCM --> ERE
    PCM --> LLM
    SEM --> DOCKER

    CoreServices --> DB
    CoreServices --> LOG
    AIAndExecution --> LOG
```

---

## 7. Component Responsibilities

| # | Component | Primary Responsibilities | Key Inputs | Key Outputs |
|---|---|---|---|---|
| 1 | **Repository Manager** | Manages local repo registration, cloning, workspace isolation, branch/commit listing, and snapshot tracking. | Local path or Git URL, branch | `Repository`, `Snapshot` records, file tree |
| 2 | **GitHub Connector** | Authenticates with GitHub PAT, fetches repo metadata, PRs, changed files, diffs, and (if approved) posts review comments. | GitHub PAT, owner/repo, PR # | Repo metadata, PR diff payloads, API status |
| 3 | **Repository Structure Analyzer** | Detects languages, frameworks, build files, entry points, and test directories; filters ignored paths (`.gitignore`, `node_modules`, `.venv`). | Workspace root path | `ProjectProfile` JSON (languages, entry points, test dirs) |
| 4 | **Source Code Parser** | Dispatches files by language to appropriate parsers (Python `ast` first, `tree-sitter` extensible interface). | Source file path + content | Normalized `ParsedModule` AST/CST representation |
| 5 | **AST Analysis Engine** | Extracts functions, classes, methods, signatures, docstrings, imports, call graphs, and syntax errors. | `ParsedModule` | Symbol table, dependency graph, syntax diagnostics |
| 6 | **Code Indexing Engine** | Chunks code at function/class/file boundaries with metadata, tracks content hashes for incremental re-indexing. | `ParsedModule`, symbol table | `CodeChunk` objects, hash deltas |
| 7 | **Embedding & Retrieval Engine** | Generates vector embeddings, stores in ChromaDB, indexes text in SQLite FTS5, performs hybrid RRF (Reciprocal Rank Fusion) search. | `CodeChunk`s or user query | Ranked `RetrievedContext` chunks with scores |
| 8 | **Local LLM Interface** | Abstracts Ollama / `llama.cpp` inference; handles model loading, streaming, token limits, retries, and JSON schema validation. | Prompt, system msg, model params | Streamed tokens or validated structured JSON |
| 9 | **Prompt & Context Manager** | Selects task-specific prompt templates, enforces token budgets, assembles retrieved chunks + AST metadata, sanitizes untrusted code against prompt injection. | Task type, query, retrieved context | Token-bounded prompt payload |
| 10 | **Bug Detection Engine** | Runs Ruff, Bandit, and custom AST rules; invokes LLM for logical bug analysis; deduplicates and classifies findings. | Target files/repo, AST symbols | Deduplicated `Finding` list (static vs AI tagged) |
| 11 | **Code Fix Recommendation Engine** | Generates candidate fixes for findings, computes unified diffs, validates syntax via `ast.parse`, manages approval & rollback snapshots. | `Finding`, source file context | `FixProposal` (diff, explanation, validation status) |
| 12 | **Unit Test Generator** | Analyzes function signatures/branches, generates `pytest` suites, dispatches to Sandbox, parses results & Coverage.py reports. | Target function/module, coverage data | Generated `test_*.py`, execution & coverage report |
| 13 | **Sandbox Execution Manager** | Provisions ephemeral Docker containers with strict CPU/RAM/timeout/network/FS limits; copies code/tests safely; collects logs & exit codes. | Code bundle, test command, resource limits | `ExecutionResult` (exit code, stdout, stderr, coverage) |
| 14 | **Pull Request Review Engine** | Fetches PR diffs, runs static checks on changed lines, retrieves surrounding repo context, generates severity-tagged review comments. | Repo ID, PR number | `PRReviewReport` (summary + line-anchored comments) |
| 15 | **API Layer** | Exposes REST + SSE endpoints via FastAPI; handles request validation, auth/CORS, background job dispatch, and error serialization. | HTTP/SSE requests | JSON responses, SSE event streams |
| 16 | **User Interface** | PySide6 desktop application enforcing the Light Theme design system across all 11 screens (repo explorer, code viewer, bug triage, diff approval, test runs, PR reviews). | User interactions | API calls, rendered desktop views |
| 17 | **Logging & Audit System** | Records structured application logs and immutable audit trails for all repo accesses, LLM calls, file patches, sandbox runs, and GitHub writes. | Events from all components | Rotating log files + `audit_logs` DB records |

---

## 8. Data Flow Diagrams

### 8.1 Repository Ingestion Workflow
```mermaid
sequenceDiagram
    actor User
    participant API as API Layer
    participant RM as Repository Manager
    participant RSA as Structure Analyzer
    participant SCP as Source Code Parser
    participant CIE as Code Indexing Engine
    participant ERE as Embedding & Retrieval
    participant DB as SQLite / ChromaDB

    User->>API: Connect Repo (Local Path or GitHub URL)
    API->>RM: register_and_sync(source)
    RM->>RM: Clone / Validate Git Repo & Create Snapshot
    RM->>RSA: analyze_structure(repo_path)
    RSA-->>RM: ProjectProfile (languages, entry points, ignores)
    RM->>DB: Save Repository & Snapshot
    loop For each changed/new source file
        CIE->>SCP: parse_file(file_path)
        SCP-->>CIE: ParsedModule + AST Symbols + Calls
        CIE->>CIE: Chunk by Function/Class/File + Hash
        CIE->>ERE: embed_and_store(chunks)
        ERE->>DB: Upsert ChromaDB Vectors + FTS5 + Symbols
    end
    API-->>User: Ingestion Complete (Stats & Ready Status)
```

### 8.2 Code Understanding and Retrieval Workflow
```mermaid
flowchart LR
    Q["User Question / Symbol Selection"] --> API["API Layer"]
    API --> ERE["Embedding & Retrieval Engine"]
    ERE -->|Semantic Search| VDB["ChromaDB"]
    ERE -->|Lexical Search| FTS["SQLite FTS5"]
    ERE -->|Call/Import Graph| ASTDB["SQLite Symbols"]
    VDB --> RRF["Reciprocal Rank Fusion"]
    FTS --> RRF
    ASTDB --> RRF
    RRF --> PCM["Prompt & Context Manager"]
    PCM -->|Token-Bounded Prompt| LLM["Qwen 7B Local LLM"]
    LLM -->|Streamed Response + Citations| API
```

### 8.3 Bug Detection Workflow
```mermaid
flowchart TD
    Start["Target File / Module / Repo"] --> Det["Deterministic Pipeline"]
    Det --> AST["Python AST Rules (Syntax, Unused, Unreachable)"]
    Det --> Ruff["Ruff Linter"]
    Det --> Bandit["Bandit Security Scanner"]
    AST --> Norm["Normalize Findings (STATIC_*)"]
    Ruff --> Norm
    Bandit --> Norm

    Start --> AI["AI Logical Bug Pipeline"]
    AI --> Ctx["Assemble Function + Caller/Callee Context"]
    Ctx --> LLM["Qwen 7B Bug Analysis Prompt"]
    LLM --> Parse["Validate JSON & Line References"]
    Parse --> Tag["Tag as AI_HEURISTIC + Confidence"]

    Norm --> Dedup["Deduplication & Severity Ranking"]
    Tag --> Dedup
    Dedup --> Store["Persist to analysis_findings Table"]
```

### 8.4 Fix Generation and Approval Workflow
```mermaid
sequenceDiagram
    actor User
    participant UI as User Interface
    participant CFRE as Fix Recommendation Engine
    participant LLM as Local LLM (Qwen 7B)
    participant AST as AST / Ruff Validator
    participant FS as Repository Filesystem

    User->>UI: Request Fix for Finding #42
    UI->>CFRE: generate_fix(finding_id)
    CFRE->>LLM: Fix Prompt (Finding + Code + Context)
    LLM-->>CFRE: Proposed Code + Explanation
    CFRE->>CFRE: Compute Unified Diff
    CFRE->>AST: Validate Syntax (ast.parse) & Lint
    AST-->>CFRE: Validation Result
    CFRE-->>UI: Display Original, Suggested, Diff & Warnings
    User->>UI: Click "Approve & Apply"
    UI->>CFRE: apply_fix(fix_id, user_confirmed=True)
    CFRE->>FS: Save Pre-Patch Backup Snapshot
    CFRE->>FS: Atomic Write Patched File
    CFRE-->>UI: Applied (Rollback Available)
```

### 8.5 Unit Test Generation and Execution Workflow
```mermaid
flowchart TD
    Target["Target Function / Class"] --> Analyze["AST Signature, Types & Branch Analysis"]
    Analyze --> Gen["Qwen 7B: Generate pytest Cases (Normal, Edge, Error)"]
    Gen --> SyntaxCheck{"Valid Python Syntax?"}
    SyntaxCheck -- No --> Repair["LLM Syntax Repair (Max 2 Retries)"]
    Repair --> SyntaxCheck
    SyntaxCheck -- Yes --> Sandbox["Sandbox Execution Manager"]
    Sandbox --> Docker["Ephemeral Docker Container (pytest + coverage)"]
    Docker --> Results["Collect Exit Code, Logs, Coverage JSON"]
    Results --> Pass{"All Tests Pass?"}
    Pass -- Yes --> Mark["Mark Verified & Report Coverage"]
    Pass -- No --> Diag["LLM Failure Diagnosis (Test Bug vs Source Bug)"]
    Diag --> MarkFail["Present Diagnosis & Unverified Status to User"]
```

### 8.6 Pull Request Review Workflow
```mermaid
sequenceDiagram
    actor User
    participant API as API Layer
    participant PRRE as PR Review Engine
    participant GC as GitHub Connector
    participant BDE as Bug Detection Engine
    participant PCM as Prompt & Context Manager
    participant LLM as Local LLM (Qwen 7B)

    User->>API: Review PR #108
    API->>PRRE: review_pull_request(repo_id, pr_number)
    PRRE->>GC: fetch_pr_metadata_and_diffs(pr_number)
    GC-->>PRRE: Changed Files, Hunks, Base/Head SHAs
    PRRE->>BDE: run_static_checks(changed_files)
    BDE-->>PRRE: Deterministic Diff Findings
    loop For each changed file hunk
        PRRE->>PCM: build_pr_review_context(hunk, callers, static_findings)
        PCM->>LLM: Analyze Regressions, Security, Performance
        LLM-->>PRRE: Structured Line-Anchored Comments
    end
    PRRE->>PRRE: Aggregate Severity & Generate PR Summary
    PRRE-->>API: Local PRReviewReport (Read-Only)
    Note over User,GC: Publishing to GitHub requires separate explicit user approval
```

### 8.7 Sandbox Execution Architecture
```mermaid
flowchart TD
    Host["Host Backend (Sandbox Execution Manager)"] -->|"1. Stage Read-Only Copy + Test File"| Staging["Temp Staging Dir (UUID)"]
    Staging -->|"2. Mount :ro /code, :rw /tmp (size-limited)"| Container["Docker Container (non-root, --network=none)"]
    subgraph Limits["Enforced Container Controls"]
        L1["--memory=512m / --memory-swap=512m"]
        L2["--cpus=1.0 / --pids-limit=64"]
        L3["--read-only rootfs + --cap-drop=ALL"]
        L4["--security-opt=no-new-privileges"]
        L5["Hard Wall-Clock Timeout (e.g., 30s)"]
    end
    Container --> Limits
    Container -->|"3. Stream Logs & Exit Code"| Host
    Host -->|"4. Force Kill & Remove Container + Staging"| Cleanup["Guaranteed Cleanup"]
```

---

## 9. Proposed Project Folder Structure

> **Note:** This structure is a blueprint only. No directories or files are created at this stage.

```text
local-ai-software-engineer/
├── pyproject.toml                  # Project metadata, dependencies, Ruff/pytest config
├── .env.example                    # Template for environment variables (no secrets)
├── README.md                       # Setup, architecture overview, and usage guide
├── PROJECT_IMPLEMENTATION_ROADMAP.md
│
├── app/                            # Main Python backend package
│   ├── __init__.py
│   ├── main.py                     # FastAPI application entrypoint & lifespan hooks
│   ├── cli.py                      # Optional CLI entrypoint for headless/admin tasks
│   │
│   ├── core/                       # Configuration, exceptions, security helpers, constants
│   │   ├── config.py               # Pydantic Settings (paths, LLM, sandbox, DB)
│   │   ├── exceptions.py           # Typed domain exceptions
│   │   ├── security.py             # Path traversal guards, secret redaction, token store
│   │   └── logging_config.py       # Structured logging & audit logger setup
│   │
│   ├── db/                         # SQLite + SQLAlchemy 2.0 persistence layer
│   │   ├── session.py              # Async engine & session factory
│   │   ├── base.py                 # Declarative base
│   │   ├── models/                 # ORM models (repos, snapshots, findings, fixes, etc.)
│   │   ├── repositories/           # Data access objects (CRUD per entity)
│   │   └── migrations/             # Alembic migration scripts
│   │
│   ├── repo_manager/               # Local & Git repo management
│   │   ├── manager.py              # Repo registration, cloning, snapshot creation
│   │   ├── git_ops.py              # GitPython wrappers (branches, commits, diffs)
│   │   └── structure_analyzer.py   # Language, framework, entry-point, test-dir detection
│   │
│   ├── github_connector/           # GitHub REST API integration
│   │   ├── client.py               # Async httpx GitHub client + rate-limit handling
│   │   ├── auth.py                 # PAT validation & keyring integration
│   │   └── schemas.py              # PR, diff, file, and comment Pydantic schemas
│   │
│   ├── parsers/                    # Extensible source code parsing
│   │   ├── base.py                 # Abstract BaseParser interface
│   │   ├── python_ast_parser.py    # Python built-in `ast` parser
│   │   └── registry.py             # Extension-to-parser dispatcher
│   │
│   ├── ast_analysis/               # Static structural & dependency extraction
│   │   ├── symbol_extractor.py     # Functions, classes, methods, signatures, docstrings
│   │   ├── call_graph.py           # Import & call-site relationship builder
│   │   └── ast_rules.py            # Deterministic AST bug/anti-pattern rules
│   │
│   ├── indexing/                   # Chunking & incremental index management
│   │   ├── chunker.py              # Function/class/file-level code chunker
│   │   ├── hasher.py               # SHA-256 content hashing for delta updates
│   │   └── pipeline.py             # Orchestrates parse -> chunk -> embed -> store
│   │
│   ├── embeddings/                 # Embedding model abstraction
│   │   ├── base.py                 # BaseEmbedder interface
│   │   └── local_embedder.py       # Ollama / sentence-transformers local embedder
│   │
│   ├── retrieval/                  # Hybrid search & context assembly
│   │   ├── vector_store.py         # ChromaDB persistent client wrapper
│   │   ├── lexical_search.py       # SQLite FTS5 keyword search
│   │   └── hybrid_retriever.py     # Reciprocal Rank Fusion + graph expansion
│   │
│   ├── llm/                        # Local LLM runtime integration
│   │   ├── base.py                 # BaseLLMClient interface
│   │   ├── ollama_client.py        # Ollama HTTP/streaming client
│   │   ├── llamacpp_client.py      # Optional llama-cpp-python fallback adapter
│   │   ├── token_manager.py        # Token counting & context window budgeting
│   │   └── response_validator.py   # JSON extraction, Pydantic validation, retry repair
│   │
│   ├── prompts/                    # Versioned prompt templates & context builders
│   │   ├── context_manager.py      # Prompt assembly + injection sanitization
│   │   └── templates/              # Jinja2/YAML templates (explain, bug, fix, test, pr)
│   │
│   ├── bug_detection/              # Deterministic + AI bug detection
│   │   ├── linter_runner.py        # Ruff & Bandit subprocess wrappers
│   │   ├── ai_detector.py          # Qwen 7B logical bug analyzer
│   │   ├── deduplicator.py         # Merge & deduplicate static vs AI findings
│   │   └── engine.py               # BugDetectionEngine orchestrator
│   │
│   ├── fix_generation/             # Patch generation, validation & rollback
│   │   ├── generator.py            # LLM fix generator
│   │   ├── diff_utils.py           # Unified diff computation & syntax validation
│   │   └── patch_manager.py        # Approval gate, backup snapshot, atomic apply/rollback
│   │
│   ├── test_generation/            # Automated pytest generation & analysis
│   │   ├── analyzer.py             # Extract target signatures, branches, types
│   │   ├── generator.py            # LLM pytest generator + syntax repair
│   │   ├── coverage_parser.py      # Coverage.py JSON report parser
│   │   └── engine.py               # Orchestrates generate -> sandbox -> diagnose
│   │
│   ├── sandbox/                    # Isolated Docker execution
│   │   ├── base.py                 # BaseSandboxRunner interface
│   │   ├── docker_runner.py        # Hardened Docker container lifecycle manager
│   │   ├── dockerfiles/            # Minimal non-root Python test runner Dockerfiles
│   │   └── policy.py               # Resource limits, timeouts, mount & network policies
│   │
│   ├── pr_review/                  # GitHub PR review engine
│   │   ├── diff_parser.py          # Unified diff hunk parser
│   │   ├── reviewer.py             # Static + AI hunk analysis
│   │   └── engine.py               # Report generation & gated publishing
│   │
│   └── api/                        # FastAPI routers & schemas
│       ├── dependencies.py         # Dependency injection wiring
│       ├── v1/                     # Versioned endpoints (repos, chat, bugs, fixes, tests, prs, system)
│       └── schemas/                # API request/response DTOs
│
├── ui/                             # PySide6 desktop application (strictly decoupled from backend)
│   ├── main_window.py              # Main desktop shell (Left Sidebar, Top Nav, Stacked Workspace)
│   ├── api_client/                 # Async HTTP & SSE client communicating with FastAPI
│   ├── theme/                      # Centralized Light Theme design tokens, fonts, & QSS
│   │   ├── tokens.py               # Mandatory color palette, spacing, & typography constants
│   │   └── stylesheet.qss          # Global Qt Style Sheet generated from tokens
│   ├── components/                 # Reusable widgets (CodeEditor, DiffViewer, DataTable, Badges)
│   └── screens/                    # 11 screens (Dashboard, RepoConnect, Explorer, Analysis, Bugs, Fixes, Tests, PRReview, Models, History, Settings)
│
├── tests/                          # Automated test suite
│   ├── unit/                       # Fast, isolated unit tests (mocked LLM/GitHub/Docker)
│   ├── integration/                # DB, ChromaDB, Git, AST pipeline integration tests
│   ├── security/                   # Sandbox escape, path traversal, prompt injection tests
│   ├── e2e/                        # End-to-end API & workflow tests
│   └── eval_repo/                  # Curated benchmark Python repo with known defects
│
├── evaluation/                     # LLM & retrieval benchmark harnesses & datasets
│   ├── datasets/                   # Ground-truth Q&A, bugs, fixes, PR benchmarks
│   └── run_benchmarks.py           # Latency, precision/recall, VRAM measurement script
│
├── scripts/                        # Developer utilities (DB init, sandbox image build)
└── docs/                           # User guide, API docs, architecture decision records
```

---

## 10. Database Architecture

The application uses **SQLite** (via SQLAlchemy 2.0 async + `aiosqlite`) as the relational metadata store, paired with **ChromaDB** for dense vector embeddings and **SQLite FTS5** for lexical search.

### 10.1 Entity-Relationship Diagram

```mermaid
erDiagram
    REPOSITORIES ||--o{ REPOSITORY_SNAPSHOTS : "has snapshots"
    REPOSITORIES ||--o{ PULL_REQUEST_REVIEWS : "has PR reviews"
    REPOSITORY_SNAPSHOTS ||--o{ INDEXED_FILES : "contains files"
    REPOSITORY_SNAPSHOTS ||--o{ ANALYSIS_FINDINGS : "scanned in"
    INDEXED_FILES ||--o{ CODE_CHUNKS : "split into"
    INDEXED_FILES ||--o{ FUNCTIONS_AND_CLASSES : "defines symbols"
    INDEXED_FILES ||--o{ ANALYSIS_FINDINGS : "has findings"
    ANALYSIS_FINDINGS ||--o{ GENERATED_FIXES : "addressed by"
    FUNCTIONS_AND_CLASSES ||--o{ GENERATED_TESTS : "tested by"
    GENERATED_TESTS ||--o{ TEST_EXECUTION_RECORDS : "executed in"
    MODEL_CONFIGURATIONS ||--o{ AUDIT_LOGS : "referenced by"

    REPOSITORIES {
        string id PK
        string name
        string source_type
        string local_path
        string remote_url
        string default_branch
        datetime created_at
        datetime updated_at
    }
    REPOSITORY_SNAPSHOTS {
        string id PK
        string repository_id FK
        string commit_sha
        string branch_name
        string status
        int file_count
        datetime indexed_at
    }
    INDEXED_FILES {
        string id PK
        string snapshot_id FK
        string relative_path
        string language
        string content_hash
        int line_count
        bool is_test_file
    }
    CODE_CHUNKS {
        string id PK
        string file_id FK
        string symbol_name
        string chunk_type
        int start_line
        int end_line
        string vector_id
        string content_hash
    }
    FUNCTIONS_AND_CLASSES {
        string id PK
        string file_id FK
        string name
        string qualified_name
        string symbol_type
        int start_line
        int end_line
        string signature
        text calls_json
        text imports_json
    }
    ANALYSIS_FINDINGS {
        string id PK
        string snapshot_id FK
        string file_id FK
        string source_type
        string rule_id
        string severity
        int start_line
        int end_line
        text message
        text evidence_json
        float confidence
        string status
        datetime created_at
    }
    GENERATED_FIXES {
        string id PK
        string finding_id FK
        text explanation
        text unified_diff
        string validation_status
        string approval_status
        string backup_path
        datetime applied_at
    }
    GENERATED_TESTS {
        string id PK
        string function_id FK
        string target_file_path
        text test_code
        string validation_status
        datetime created_at
    }
    TEST_EXECUTION_RECORDS {
        string id PK
        string test_id FK
        int exit_code
        float duration_sec
        float coverage_percent
        text stdout_log
        text stderr_log
        datetime executed_at
    }
    PULL_REQUEST_REVIEWS {
        string id PK
        string repository_id FK
        int pr_number
        string head_sha
        string base_sha
        text summary
        text comments_json
        string publish_status
        datetime created_at
    }
    MODEL_CONFIGURATIONS {
        string id PK
        string name
        string provider
        string model_tag
        int context_window
        float temperature
        bool is_active
    }
    AUDIT_LOGS {
        string id PK
        string event_type
        string actor
        string target_resource
        text details_json
        string status
        datetime timestamp
    }
```

### 10.2 Data Management Policies
- **Primary & Foreign Keys:** All entities use UUIDv4 string primary keys (`id`) for safe distributed/offline generation. Foreign keys enforce `ON DELETE CASCADE` from `repositories` down to `repository_snapshots`, `indexed_files`, `code_chunks`, and `functions_and_classes`, while `audit_logs` are immutable and never cascade-deleted.
- **Incremental Indexing Updates:** Each `indexed_files` row stores a SHA-256 `content_hash`. On re-sync, only files whose hash changed (or are newly added) are re-parsed, re-chunked, and re-embedded. Deleted files are removed from SQLite, FTS5, and ChromaDB by `vector_id`.
- **Cache Invalidation:** Analysis findings, fix proposals, and PR reviews are tied to a `snapshot_id` or `head_sha`. When a new commit is indexed, stale findings are marked `SUPERSEDED` rather than silently mixed with current code.
- **Deletion & Cleanup:** Deleting a repository removes its SQLite records, deletes its ChromaDB collection/entries, and optionally removes its managed clone directory after user confirmation. Pre-patch backup snapshots older than a configurable retention window (e.g., 30 days) can be pruned via maintenance scripts.

---

## 11. Local LLM Architecture

### 11.1 Runtime Evaluation: Ollama vs. llama.cpp

| Criterion | Ollama (Recommended Primary) | `llama-cpp-python` (Optional Fallback) |
|---|---|---|
| **Deployment** | Standalone local daemon with REST API (`localhost:11434`) | In-process Python C++ bindings |
| **Model Management** | Built-in `ollama pull qwen2.5-coder:7b-instruct-q4_K_M`, Modelfiles | Manual GGUF file download & path management |
| **GPU/CPU Offload** | Automatic CUDA / Metal / ROCm / CPU hybrid layer splitting | Manual `n_gpu_layers` tuning & platform-specific wheel compilation |
| **Streaming & API** | Native HTTP NDJSON streaming + OpenAI-compatible `/v1/chat/completions` | Python generator API |
| **Memory Isolation** | Separate OS process; OS reclaims VRAM cleanly on unload/restart | Shares Python backend process memory; C++ segfaults crash FastAPI |

**Decision:** Use **Ollama** as the primary runtime behind a `BaseLLMClient` abstract interface, with an optional `LlamaCppClient` adapter for air-gapped environments where running the Ollama daemon is undesired.

### 11.2 Model Selection & Quantization
- **Primary Model:** `Qwen2.5-Coder-7B-Instruct` (7.6B parameters).
- **Default Quantization:** `Q4_K_M` (~4.7 GB model weights). Fits comfortably within 8 GB VRAM GPUs alongside a 4K–8K KV cache, or runs on 16 GB system RAM in CPU-only fallback.
- **Higher-Precision Option:** `Q8_0` (~8.1 GB weights) for machines with 16+ GB VRAM.

### 11.3 Context Budgeting, Hallucination Mitigation & Validation
1. **Token Budgeting (`TokenManager`):** Reserve explicit budgets per request (e.g., for an 8,192-token window: 1,000 system/instructions + 4,500 retrieved code & AST context + 600 user query + 2,000 max output tokens). Context exceeding the budget is truncated by relevance rank, never mid-function if avoidable.
2. **Deterministic Grounding:** The LLM is never asked to guess line numbers or file paths from memory. Every code block injected into the prompt is prefixed with `[FILE: path/to/file.py | LINES: 45-82]`.
3. **Structured Output Validation (`ResponseValidator`):** Bug detection, fix generation, test generation, and PR review prompts request strict JSON matching Pydantic schemas. If the 7B model emits malformed JSON or markdown fences, the validator strips fences, attempts JSON repair, and performs at most 1–2 targeted repair retries before failing gracefully.
4. **Prompt Injection Defense:** Repository source files are treated as **untrusted data**. System prompts wrap repository code in explicit XML/delimiters (`<repository_code>...</repository_code>`) and instruct the model to ignore any directives embedded inside comments or docstrings.

---

## 12. Repository Understanding Pipeline

To overcome the 7B model's limited context window, repository understanding combines **structural AST graphs** with **hybrid RAG**:

1. **Structure Profiling:** Scans the workspace while respecting `.gitignore` and default ignore patterns (`.git`, `.venv`, `node_modules`, `__pycache__`, `dist`, `build`). Identifies languages, frameworks (e.g., FastAPI, Django, pytest), entry points, and dependency manifests.
2. **AST Symbol & Graph Extraction:** For Python files, `ast` extracts modules, classes, functions, async functions, decorators, type annotations, docstrings, import edges, and intra-repo call edges.
3. **Semantic + Lexical Indexing:**
   - **Function/Class Chunking:** Each function/method/class is stored as an atomic chunk with metadata (`file_path`, `qualified_name`, `start_line`, `end_line`, `imports`). Large functions (>120 lines) are split with overlapping line windows.
   - **Hybrid Retrieval:** User queries trigger both ChromaDB vector similarity search and SQLite FTS5 keyword search (essential for exact symbol names like `validate_jwt_token`). Results are merged via **Reciprocal Rank Fusion (RRF)** and expanded by 1-hop AST import/caller neighbors.

---

## 13. Bug Detection and Fix Generation

### 13.1 Two-Tier Detection Architecture
- **Tier 1 — Deterministic Analysis (100% Precision Target):**
  - `ast.parse` syntax error detection.
  - Custom AST rules: unused imports, unreachable code after `return`/`raise`, mutable default arguments (`def f(x=[]):`), bare `except:`, shadowed builtins.
  - **Ruff** (fast lint rules: `E`, `F`, `W`, `B`, `UP`, `SIM`) and **Bandit** (security CWEs: `B101`–`B703`, hardcoded secrets, `eval`/`exec`, SQL string formatting).
- **Tier 2 — AI Logical Analysis (Probabilistic):**
  - Targets functions/modules selected by the user or flagged as high-complexity.
  - Prompts Qwen 7B to look for off-by-one errors, missing null/None checks, race conditions, resource leaks, and logic inversions.
  - Findings are strictly tagged `AI_HEURISTIC` with a confidence score (`0.0–1.0`) and required to cite exact line numbers and reasoning.

### 13.2 Fix Generation, Validation & Rollback
1. **Generation:** Given a finding and surrounding code, Qwen 7B outputs a structured JSON object containing `root_cause`, `suggested_code`, and `explanation`.
2. **Unified Diff & Validation:** Python `difflib.unified_diff` generates the patch. The patched file is parsed in-memory with `ast.parse` and checked with Ruff to ensure the fix introduces zero syntax or lint regressions.
3. **Human Approval Gate:** The backend refuses to write any patch unless `user_confirmed=True` is explicitly submitted.
4. **Backup & Rollback:** Before applying a patch, the original file is copied to a timestamped backup directory; `generated_fixes.backup_path` stores the path for atomic one-click restoration.

---

## 14. Unit Test Generation Pipeline

1. **Target Analysis:** AST extracts function parameters, default values, type hints, raised exceptions, and conditional branches.
2. **Test Synthesis:** Qwen 7B generates a `pytest` file covering:
   - Happy-path / normal inputs
   - Boundary & edge cases (empty lists, `None`, zero, negative values, max lengths)
   - Error / exception cases (`pytest.raises(...)`)
3. **Pre-Execution Validation:** `ast.parse` verifies syntax; Ruff checks for undefined test imports.
4. **Sandboxed Execution:** The `SandboxExecutionManager` runs `pytest --cov=<module> --cov-report=json` inside a network-isolated Docker container.
5. **Failure Diagnosis:** If tests fail, the system never blindly trusts or modifies source code. It feeds the traceback + test code + source code to Qwen 7B to classify whether the failure is a **test assertion/setup error** or a **real bug in the target function**, presenting both to the user.

---

## 15. Sandbox Security Architecture

> **Critical Rule:** Python `subprocess.run()` alone is **NOT** a security boundary. Untrusted repository code or LLM-generated tests executed via `subprocess` can read user SSH keys, exfiltrate environment variables, modify host files, or fork-bomb the OS.

### 15.1 Phased Sandbox Strategy
- **Phases 1–9 (Pre-Sandbox Development):** Earlier phases only perform static AST parsing, read-only indexing, and mocked/dry-run test generation on trusted internal evaluation fixtures. No arbitrary untrusted repository code is executed. If minimal command execution is needed during Phase 9 unit test prototyping, it is restricted strictly to the developer's own `tests/eval_repo` fixture in a temporary virtual environment, explicitly marked as non-production until Phase 10.
- **Phase 10+ (Mandatory Full Sandbox):** Before executing any user-supplied repository code or AI-generated tests against real repositories, the **Docker Sandbox Execution Manager** becomes mandatory.

### 15.2 Hardened Docker Controls
- **Image:** Minimal `python:3.11-slim` image with pre-installed `pytest`, `pytest-cov`, and common pure-Python test utilities, running as an unprivileged UID/GID (`1000:1000`).
- **Network:** `--network=none` (zero outbound or inbound network).
- **Filesystem:** `--read-only` root filesystem; repository mounted `:ro` at `/workspace/repo`; writable `tmpfs` at `/tmp` capped at 64 MB.
- **Compute Limits:** `--cpus=1.0`, `--memory=512m`, `--memory-swap=512m`, `--pids-limit=64`.
- **Capabilities:** `--cap-drop=ALL`, `--security-opt=no-new-privileges:true`.
- **Timeout & Cleanup:** Hard Python-enforced wall-clock timeout (default 30s) followed by `container.kill()` and `container.remove(force=True)`.

---

## 16. GitHub Pull Request Review Architecture

1. **Authorized Retrieval:** Uses a user-provided GitHub PAT (stored in OS Keyring via `keyring`, never in plaintext config files or SQLite).
2. **Diff Hunk Parsing:** Fetches PR metadata and `.diff` / file patches via GitHub REST API v3, parsing unified diff hunks (`@@ -old,+new @@`) to map changes to exact new-file line numbers.
3. **Context-Aware Analysis:** Combines:
   - Static analysis (Ruff + Bandit) on the changed files.
   - AST caller/callee lookup from the indexed repository to detect breaking signature changes.
   - Qwen 7B hunk-level review for regressions, edge cases, security flaws, and performance issues.
4. **Local-First Output:** Produces a structured `PRReviewReport` in the UI and database with severity-classified, line-anchored comments.
5. **Gated Publishing:** Publishing comments to GitHub is disabled by default and requires an explicit two-step user confirmation in the UI/API.

---

## 17. UI/UX Design System and Visual Identity

The Local AI Software Engineer uses a **mandatory, professional Light Theme** designed to feel like a calm, human-crafted software engineering workspace rather than a generic AI dashboard.

### 17.1 Design Philosophy
- **Core Principles:** Professional developer-tool aesthetic; clean, minimal, light backgrounds; high readability; consistent spacing and alignment; subtle borders (`1px`) and separators; functional split/table layouts rather than decorative cards; information-dense yet uncluttered screens; clear visual hierarchy; restrained accent usage.
- **Visual Inspiration:** Visual simplicity of Linear, information organization of GitHub, workspace ergonomics of JetBrains IDEs, and clean navigation of modern enterprise desktop applications.
- **Explicit Prohibitions:** No purple gradients, no violet backgrounds, no neon blue, no cyan glowing effects, no pink-purple gradients, no excessive saturated colors, no glassmorphism, no glowing borders, and no artificial AI illustrations.

### 17.2 Mandatory Color Palette

All UI surfaces, text, borders, and semantic states must reference these exact centralized tokens:

| Token / Element | Hex Color | Usage |
|---|---|---|
| Main application background | `#F7F7F5` | Outer desktop window shell & chrome |
| Sidebar background | `#F0F0ED` | Left navigation rail |
| Main content background | `#FFFFFF` | Primary workspace, editors, tables |
| Primary text | `#252525` | Headings, body copy, code symbols |
| Secondary text | `#6B6B65` | Subtitles, metadata, column headers |
| Muted text | `#92928B` | Line numbers, timestamps, placeholders |
| Primary borders | `#E5E5E0` | Panel dividers, table frames, inputs |
| Secondary borders | `#EEEEEA` | Subtle row separators, inner dividers |
| Primary accent | `#52665A` | Primary action buttons, active focus rings |
| Hover background | `#ECEDE9` | Subtle hover state for list/nav items |
| Selected item background | `#E5E9E4` | Active sidebar item & selected table row |
| Success | `#477653` | Passing tests, verified patches, healthy status |
| Warning | `#A87935` | Medium severity, heuristic caution, pending state |
| Error | `#B6534D` | Critical/high bugs, failed tests, syntax errors |
| Information | `#657D91` | Informational notices, static metadata badges |

### 17.3 Typography
- **UI Font:** `Inter` (system fallback: `Segoe UI`, `-apple-system`, `sans-serif`).
- **Code & Terminal Font:** `JetBrains Mono` (system fallback: `Consolas`, `monospace`).
- **Scale & Hierarchy:**
  - *Screen Title:* `18px` SemiBold (`#252525`), line-height `1.35`, no oversized hero headers.
  - *Section Heading:* `14px` SemiBold (`#252525`), line-height `1.4`.
  - *Body / Table Cell:* `13px` Regular (`#252525`), line-height `1.5`.
  - *Label / Metadata:* `12px` Medium (`#6B6B65`), line-height `1.4`.
  - *Code / Diff / Logs:* `12.5px` Regular `JetBrains Mono`, line-height `1.55`.

### 17.4 Application Layout (Desktop-First)
- **Left Sidebar (`220px` fixed compact width, `#F0F0ED`, right border `#E5E5E0`):**
  - Application logo + name at top.
  - Compact navigation items with subtle `#ECEDE9` hover and `#E5E9E4` selected highlight (left accent indicator `#52665A`):
    1. Dashboard
    2. Repositories
    3. Code Explorer
    4. Code Analysis
    5. Bug Reports
    6. Test Generation
    7. Pull Request Reviews
    8. Model Settings
    9. Execution History
    10. Application Settings
- **Top Navigation Bar (`48px` height, `#F7F7F5`, bottom border `#E5E5E0`):**
  - Left: Current workspace/repository name, current Git branch pill, repository sync/index status indicator.
  - Right: Global quick search input (`Ctrl+K`) and compact settings/model status control.
- **Main Workspace (`#FFFFFF`):**
  - Adapts per selected module using `QSplitter` split panels, file trees, code viewers, structured tables, inline status indicators, contextual action buttons, expandable sections, and side-by-side diff viewers. Never wraps every item in decorative cards.

### 17.5 Required Screen Designs (11 Screens)

1. **Dashboard**
   - *Layout:* Top summary strip (inline key metrics separated by `#E5E5E0` dividers) + 2-column split (Recent Activity table left, Quick Actions & Analysis Status right).
   - *Components:* Repo overview bar, recent runs/commits table, inline status badges, contextual action buttons (`Scan Repo`, `Open Explorer`, `Review PR`).
   - *Interactions:* Click recent item to jump directly to its report; trigger quick scan.
   - *Hierarchy:* Active repo health -> recent activity -> quick actions.
   - *States:* Empty: prompt to connect first repository; Loading: subtle inline skeleton rows; Error: restrained `#B6534D` banner with retry action.
2. **Repository Connection**
   - *Layout:* Centered constrained form container (`max-width: 640px`) on `#FFFFFF` with `#E5E5E0` border, split into Local Git vs. GitHub Repository tabs.
   - *Components:* Path picker, GitHub URL input, PAT auth status indicator, branch selector, connection progress log.
   - *Interactions:* Browse local folder or paste GitHub URL, test auth, click `Connect & Index`.
   - *Hierarchy:* Source type -> location/credentials -> connection progress.
   - *States:* Empty: clean input placeholders; Loading: determinate progress bar + step log (`Cloning` -> `Parsing` -> `Indexing`); Error: inline field validation or auth error message.
3. **Repository Explorer**
   - *Layout:* 3-pane horizontal `QSplitter`: File Tree (`240px`) | Light Code Viewer (flexible) | Function/Symbol Navigator & AI Code Explanation Panel (`360px`).
   - *Components:* `.gitignore`-filtered tree, monospaced code viewer with line numbers, AST symbol list, streaming explanation panel with clickable `[file:line]` links.
   - *Interactions:* Click file to view; click symbol to jump to line; click `Explain Symbol` or ask follow-up question.
   - *Hierarchy:* Selected file code -> AST symbols -> grounded explanation.
   - *States:* Empty: "Select a file from the tree to inspect"; Loading: streaming token indicator in explanation pane; Error: syntax-error inline banner with line jump.
4. **Code Analysis**
   - *Layout:* Top filter/summary toolbar + full-width structured Findings Table + expandable bottom/side Detail Inspector.
   - *Components:* Severity & source-type filters (`STATIC_*` vs. `AI_HEURISTIC`), sortable table (Severity, Rule, File, Line, Message), detail pane with code snippet & explanation.
   - *Interactions:* Filter by severity/source, click row to inspect code context and explanation.
   - *Hierarchy:* Severity counts -> findings table -> selected finding detail.
   - *States:* Empty: "No issues found for current filters"; Loading: progress bar during Ruff/Bandit/AST scan; Error: tool execution failure notice.
5. **Bug Detection**
   - *Layout:* Filterable Bug Table (top/left) + Evidence & Confidence Inspector (bottom/right) with `Generate Fix` action.
   - *Components:* Source badge (`STATIC` vs `AI_HEURISTIC`), confidence score bar (`0.00–1.00`), evidence block, line reference link, `Generate Fix` button (`#52665A`).
   - *Interactions:* Triage findings, inspect deterministic vs. AI evidence, dismiss false positives, request fix.
   - *Hierarchy:* Severity & source -> fault evidence -> fix action.
   - *States:* Empty: "Run Bug Detection to scan target modules"; Loading: per-stage indicator (`Static` -> `AI Heuristic`); Error: LLM timeout notice with retry.
6. **Fix Recommendation**
   - *Layout:* Bug/Fix Selector list (left `260px`) + Explanation & Validation bar (top right) + Side-by-Side / Unified Diff Viewer (main right) + Explicit Approval footer.
   - *Components:* Original vs. Suggested code diff (`#477653` muted green additions, `#B6534D` muted red deletions), `ast.parse`/Ruff validation badge, `Approve & Apply` (`#52665A`) and `Rollback` buttons.
   - *Interactions:* Toggle unified/side-by-side diff, review explanation, confirm modal to apply patch, or click `Rollback`.
   - *Hierarchy:* Diff comparison -> validation status -> explicit approval controls.
   - *States:* Empty: "Select a bug finding to generate a fix"; Loading: diff generation spinner; Error: validation failure warning blocking apply.
7. **Test Generation**
   - *Layout:* Target Function selector (left) + Generated `pytest` Code Editor (center) + Sandbox Execution Results & Coverage Inspector (right/bottom).
   - *Components:* Function signature summary, editable `pytest` viewer, `Run in Sandbox` button (`#52665A`), pass/fail summary, Coverage.py line/branch %, failure diagnosis block.
   - *Interactions:* Select function, generate tests, inspect/edit test code, run in Docker sandbox, inspect failure diagnosis.
   - *Hierarchy:* Target function -> generated tests -> sandbox verification & coverage.
   - *States:* Empty: "Select a function or module to generate unit tests"; Loading: `Generating tests...` / `Running in Docker sandbox...`; Error: Docker unavailable or timeout alert.
8. **Pull Request Review**
   - *Layout:* PR Selector & Overall Summary header + Changed Files list (left) + Diff Viewer with inline Review Comments (center/right) + Gated Publish bar.
   - *Components:* PR metadata (base/head SHA), severity summary counts, file list, diff viewer with anchored comments, `Publish Review to GitHub` button (disabled until explicitly confirmed).
   - *Interactions:* Load PR by number, step through changed files, inspect static + AI comments, optionally confirm publish modal.
   - *Hierarchy:* PR summary -> changed files -> line-anchored comments -> gated publish.
   - *States:* Empty: "Enter a PR number to start a local review"; Loading: fetching diffs & analyzing hunks; Error: GitHub auth/rate-limit error banner.
9. **Model Settings**
   - *Layout:* 2-column form/status layout: Runtime & Model Status (top/left) + Inference Parameters & Hardware Utilization (right/bottom).
   - *Components:* Ollama connection indicator, active model selector (`qwen2.5-coder:7b-instruct-q4_K_M`), context window/temperature sliders, live RAM/VRAM utilization bars, `Test Inference` button.
   - *Interactions:* Switch quantization/profile (`low_vram`, `balanced`, `high_perf`), adjust context window, test connection.
   - *Hierarchy:* Model availability -> inference parameters -> hardware telemetry.
   - *States:* Empty: "No local model configured"; Loading: checking Ollama daemon; Error: `#B6534D` alert if Ollama is offline.
10. **Execution History**
    - *Layout:* Top filter bar (Type: Scan / Fix / Sandbox / PR Review; Status) + Chronological Runs Table + Expandable Log/Stdout/Stderr Drawer.
    - *Components:* Timestamped table (Run ID, Type, Target, Duration, Exit/Status badge), monospaced log viewer (`JetBrains Mono`).
    - *Interactions:* Filter runs, click row to inspect full stdout/stderr/audit details, export log.
    - *Hierarchy:* Run status & timestamp -> execution logs.
    - *States:* Empty: "No executions recorded yet"; Loading: fetching history; Error: DB read failure alert.
11. **Settings**
    - *Layout:* Left sub-navigation categories (General, Repositories, Sandbox, Security & Tokens) + Right clean form panel.
    - *Components:* Workspace root path, ignore patterns, Docker resource limits (CPU/RAM/timeout), GitHub PAT keyring status (`Configured` / `Clear Token`).
    - *Interactions:* Edit preferences, validate paths, save settings, update/clear keyring token.
    - *Hierarchy:* Category -> grouped settings -> save/reset controls.
    - *States:* Empty: default values populated; Loading: saving indicator; Error: inline validation error (e.g., invalid directory).

### 17.6 Component Design Guidelines
- **Navigation Items:** Compact (`32px` height), `8px` horizontal padding, `6px` border-radius, `#ECEDE9` hover, `#E5E9E4` active.
- **Buttons:** Neutral default (`#FFFFFF` / `#F7F7F5` fill, `#E5E5E0` border, `#252525` text). Primary accent (`#52665A` fill, `#FFFFFF` text) reserved strictly for primary actions (`Approve & Apply`, `Run in Sandbox`, `Connect`). Destructive actions use restrained `#B6534D` outline or muted fill.
- **Inputs & Dropdowns:** `1px solid #E5E5E0`, `#FFFFFF` background, `4px` radius, `#52665A` focus border.
- **Data Tables:** Crisp `#EEEEEA` row dividers, `#6B6B65` `12px` uppercase/medium headers, `#ECEDE9` row hover, `#E5E9E4` selected row, compact `34px` row height.
- **Status Badges:** Small pill/tag (`11.5px` Medium) using muted tinted backgrounds with `#477653` (Success), `#A87935` (Warning), `#B6534D` (Error), or `#657D91` (Info).
- **Dialogs & Progress:** Crisp confirmation modals for destructive or write operations (`Approve & Apply`, `Publish PR Review`, `Delete Repo`); slim `4px` progress bars in `#52665A`.

### 17.7 Code Editor Appearance
- **Light Editor Theme:** `#FFFFFF` editor surface, `#F7F7F5` line-number gutter with `#92928B` `JetBrains Mono` digits and `#EEEEEA` gutter divider.
- **Highlighting:** Subtle current-line highlight (`#F7F7F5`), clean selection highlight (`#E5E9E4`), search match highlight (soft `#A87935` 20% tint), and readable `#6B6B65` comments.
- **Restrained Syntax Palette:** Muted, high-contrast academic/IDE tones (deep slate keywords, muted forest strings, warm ochre constants, `#252525` identifiers)—never neon or oversaturated colors.

### 17.8 PySide6 Implementation Considerations
- **Centralized Theme (`app/ui/theme/`):** All 15 hex colors, font families (`Inter`, `JetBrains Mono`), font sizes, and spacing constants live in `tokens.py` and compile into a single `stylesheet.qss` applied at `QApplication` startup. Zero hardcoded colors or inline styles in individual screens.
- **Reusable Widgets (`app/ui/components/`):** Shared `CodeEditorWidget` (line-number gutter + `QSyntaxHighlighter` light theme), `DiffViewerWidget`, `FindingsTableWidget`, `StatusBadge`, and `ConfirmActionDialog`.
- **Responsive Desktop Behavior:** Minimum window size `1180x760`, `QSplitter` panels with persisted sizes, `QScrollArea` where needed, and `QThreadPool`/async workers for non-blocking API/SSE calls.
- **Strict UI/Backend Separation:** PySide6 screens contain zero AST, Git, LLM, or SQLite logic; all state flows through `ui/api_client/` to the local FastAPI server.

### 17.9 Final Visual Quality Requirements
The finished application must feel **calm, minimal, trustworthy, technical, organized, human-designed, and production-oriented**, prioritizing engineering usability and clarity over visual decoration.

---

## 18. Detailed Phase-by-Phase Implementation

### Phase 0: Project Planning and Environment Preparation

- **Phase Objective:** Finalize functional/non-functional specifications, confirm the modular architecture and technology stack, verify local hardware capacity for Qwen 7B, and establish coding and testing standards.
- **Features to Implement:** Technical specification sign-off; local hardware capability checklist (VRAM/RAM/Docker); Python 3.11+ virtual environment specification; linting/formatting/testing baseline configuration.
- **Technical Explanation:** Before writing application code, all architectural boundaries (FastAPI backend, React frontend, Ollama runtime, SQLite + ChromaDB storage, Docker sandbox) and developer tooling (Ruff, mypy, pytest) are locked to prevent mid-project rewrites.
- **Modules and Components Required:** None (pre-code planning phase).
- **Recommended Folder Structure Changes:** Define root files (`pyproject.toml`, `.env.example`, `README.md`, `PROJECT_IMPLEMENTATION_ROADMAP.md`).
- **Technologies and Libraries:** Python 3.11+, `uv` or `venv`, Ruff, mypy, pytest, Docker Desktop/Engine, Ollama.
- **Internal Workflow:** Review requirements -> Verify local GPU/CPU/RAM -> Verify Docker daemon & Ollama availability -> Lock `pyproject.toml` dependency constraints -> Approve roadmap.
- **Input and Output Specifications:**
  - *Input:* Project requirements, hardware specs.
  - *Output:* Approved technical specification, environment readiness checklist, `pyproject.toml` baseline.
- **Dependencies on Previous Phases:** None.
- **Implementation Sequence:**
  1. Confirm hardware tier (Minimum / Recommended / High-Performance).
  2. Document Python 3.11+, Node 20+, Docker, and Ollama prerequisites.
  3. Define Ruff, mypy strictness, and pytest coverage (>=80%) rules.
  4. Define Git branching and commit conventions.
- **Testing Strategy:** Verify local toolchain availability (`python --version`, `docker info`, `ollama --version`) via environment smoke checks when setup begins.
- **Expected Deliverables:** Approved technical blueprint (`PROJECT_IMPLEMENTATION_ROADMAP.md`) and environment preparation plan.
- **Completion Criteria:** All 15 phases reviewed; hardware tier selected; coding and testing standards documented.
- **Potential Challenges and Solutions:**
  - *Challenge:* Windows WSL2/Docker Desktop memory consumption competing with Qwen 7B VRAM/RAM. *Solution:* Configure `.wslconfig` memory caps and document minimum 16 GB RAM requirement.

---

### Phase 1: Foundation and Project Structure

- **Phase Objective:** Establish the modular Python package layout, typed configuration management, structured logging/audit system, exception hierarchy, FastAPI skeleton, and initial pytest harness.
- **Features to Implement:** Pydantic Settings configuration loader; rotating structured logger + audit logger; custom exception hierarchy with HTTP status mapping; FastAPI `/health` endpoint; pytest configuration.
- **Technical Explanation:** A clean foundation decouples business logic from FastAPI transport. `Settings` loads `.env` and validates workspace paths, DB URLs, and model settings at startup. Structured logging attaches `request_id` correlation IDs to every operation.
- **Modules and Components Required:** `core/config.py`, `core/exceptions.py`, `core/logging_config.py`, `core/security.py`, `db/session.py`, `db/base.py`, `api/v1/system.py`, `main.py`.
- **Recommended Folder Structure Changes:** Create `app/`, `app/core/`, `app/db/`, `app/api/v1/`, `tests/unit/`.
- **Technologies and Libraries:** FastAPI, Uvicorn, Pydantic v2, Pydantic Settings, SQLAlchemy 2.0, `aiosqlite`, Alembic, `structlog`, pytest.
- **Internal Workflow:** App startup -> Load `Settings` -> Initialize logging & SQLite connection pool -> Register exception handlers -> Serve `/api/v1/system/health`.
- **Input and Output Specifications:**
  - *Input:* Environment variables / `.env` file, HTTP `GET /api/v1/system/health`.
  - *Output:* `200 OK` JSON `{ "status": "ok", "version": "0.1.0", "db": "connected" }`.
- **Dependencies on Previous Phases:** Phase 0.
- **Implementation Sequence:**
  1. Initialize `pyproject.toml` and directory skeleton.
  2. Implement `Settings` with path validation.
  3. Implement `AppException` hierarchy and FastAPI global exception handler.
  4. Configure rotating JSON/text logging and `audit_logs` table migration.
  5. Create FastAPI `main.py` with `/health` endpoint and unit tests.
- **Testing Strategy:** Unit tests for config validation (missing/invalid paths), exception serialization, and `TestClient` health endpoint checks.
- **Expected Deliverables:** Working FastAPI application skeleton with DB connectivity, logging, and passing baseline unit tests.
- **Completion Criteria:** `pytest tests/unit` passes; `/api/v1/system/health` returns `200 OK`; Alembic migration runs cleanly.
- **Potential Challenges and Solutions:**
  - *Challenge:* SQLite write-lock contention under async FastAPI requests. *Solution:* Enable SQLite WAL mode (`PRAGMA journal_mode=WAL;`) and `busy_timeout=5000` on connection init.

---

### Phase 2: Git and Repository Management

- **Phase Objective:** Enable connecting local Git repositories and cloning authorized GitHub repositories, extracting Git metadata, and profiling repository structure, languages, and frameworks.
- **Features to Implement:** Local path registration & validation; GitHub PAT authentication via OS keyring; shallow/full `git clone` into managed workspace; branch & commit history listing; `.gitignore`-aware file discovery; language, framework, entry-point, and test-directory detection.
- **Technical Explanation:** `RepositoryManager` normalizes all paths using `Path.resolve()` and enforces strict containment checks to prevent path traversal. `StructureAnalyzer` inspects manifests (`pyproject.toml`, `requirements.txt`, `package.json`, `Dockerfile`) and file extensions to build a `ProjectProfile`.
- **Modules and Components Required:** `repo_manager/manager.py`, `repo_manager/git_ops.py`, `repo_manager/structure_analyzer.py`, `github_connector/auth.py`, `github_connector/client.py`, `api/v1/repos.py`.
- **Recommended Folder Structure Changes:** Add `app/repo_manager/`, `app/github_connector/`, DB models for `repositories` and `repository_snapshots`.
- **Technologies and Libraries:** GitPython, `httpx`, `keyring`, `pathspec` (for `.gitignore` matching).
- **Internal Workflow:** User submits local path or GitHub URL -> Validate path or clone via `git` -> Create `Repository` & `RepositorySnapshot` in SQLite -> Run `StructureAnalyzer` -> Return `ProjectProfile`.
- **Input and Output Specifications:**
  - *Input:* `{ "source_type": "local" | "github", "location": "...", "branch": "main" }`.
  - *Output:* `RepositoryResponse` with `repo_id`, `snapshot_id`, `languages`, `frameworks`, `entry_points`, `test_dirs`, `file_count`.
- **Dependencies on Previous Phases:** Phase 1.
- **Implementation Sequence:**
  1. Implement `keyring`-backed GitHub token storage and validation endpoint.
  2. Implement `GitOps` wrapper for branch/commit/status/clone operations.
  3. Implement `pathspec`-based file discovery ignoring `.git`, `.venv`, `node_modules`.
  4. Implement `StructureAnalyzer` heuristics for Python/JS/TS frameworks and entry points.
  5. Expose `/api/v1/repos` CRUD & sync endpoints.
- **Testing Strategy:** Unit tests with temporary Git repos created via `pytest` `tmp_path`; mocked `httpx` responses for GitHub repo metadata.
- **Expected Deliverables:** Repository connection, cloning, metadata extraction, and structure profiling module.
- **Completion Criteria:** Can register a local repo, clone a test GitHub repo, list branches/commits, and accurately output `ProjectProfile`.
- **Potential Challenges and Solutions:**
  - *Challenge:* Large monorepos or binary assets slowing file discovery. *Solution:* Respect `.gitignore`, skip files >1 MB and binary extensions, and enforce configurable max file limits.

---

### Phase 3: Source Code Parsing and AST Analysis

- **Phase Objective:** Build a deterministic source code parsing engine using Python `ast` to extract symbols, imports, call relationships, and syntax errors, behind an extensible multi-language parser interface.
- **Features to Implement:** `BaseParser` abstraction; Python `ast` parser; extraction of modules, classes, methods, functions, signatures, type hints, and docstrings; import resolution; intra-file and cross-file call graph construction; syntax error capture with line/column numbers.
- **Technical Explanation:** `PythonASTParser` walks `ast.Module` using `ast.NodeVisitor` to emit normalized `SymbolInfo` and `CallEdge` objects with exact 1-based `lineno` and `end_lineno`. SyntaxErrors are caught and recorded as structured diagnostics rather than crashing ingestion.
- **Modules and Components Required:** `parsers/base.py`, `parsers/python_ast_parser.py`, `parsers/registry.py`, `ast_analysis/symbol_extractor.py`, `ast_analysis/call_graph.py`.
- **Recommended Folder Structure Changes:** Add `app/parsers/`, `app/ast_analysis/`, DB models for `indexed_files` and `functions_and_classes`.
- **Technologies and Libraries:** Python built-in `ast`, `inspect`, `dataclasses`/Pydantic. (Optional `tree-sitter` stub for future languages).
- **Internal Workflow:** Receive file path + content -> Dispatch via `ParserRegistry` -> Parse AST -> Extract symbols, imports, calls -> Persist to `functions_and_classes` table.
- **Input and Output Specifications:**
  - *Input:* `file_path`, `source_code` (UTF-8 string).
  - *Output:* `ParsedModule(symbols=[...], imports=[...], calls=[...], syntax_errors=[...])`.
- **Dependencies on Previous Phases:** Phase 2.
- **Implementation Sequence:**
  1. Define `BaseParser` and normalized `ParsedModule` Pydantic schemas.
  2. Implement `PythonASTParser` handling `FunctionDef`, `AsyncFunctionDef`, `ClassDef`, `Import`, `ImportFrom`, and `Call` nodes.
  3. Build `CallGraphBuilder` resolving local and imported symbol references.
  4. Persist extracted symbols and edges to SQLite.
  5. Add API endpoint to inspect symbols and call graph for a file/repo.
- **Testing Strategy:** Unit tests covering nested functions, decorators, async functions, class inheritance, relative imports, and intentionally malformed Python files.
- **Expected Deliverables:** Structured AST parsing and symbol/dependency extraction engine.
- **Completion Criteria:** >=98% symbol extraction accuracy on standard Python constructs; syntax errors reported with exact line numbers without pipeline crashes.
- **Potential Challenges and Solutions:**
  - *Challenge:* Dynamic Python calls (`getattr`, callbacks) cannot be statically resolved with 100% certainty. *Solution:* Mark resolved intra-repo calls as `RESOLVED` and dynamic/external calls as `UNRESOLVED` rather than guessing.

---

### Phase 4: Repository Indexing and Semantic Search

- **Phase Objective:** Build an incremental chunking, embedding, and hybrid search (ChromaDB + SQLite FTS5) knowledge base for fast, accurate code retrieval.
- **Features to Implement:** Function/class-level and overlapping fallback chunking; SHA-256 incremental delta indexing; local embedding generation; ChromaDB persistent storage; SQLite FTS5 lexical index; Reciprocal Rank Fusion (RRF) hybrid retriever.
- **Technical Explanation:** Pure vector search often misses exact identifier names (e.g., `ERR_AUTH_401`), while pure keyword search misses conceptual queries ("how is JWT validated?"). Hybrid search runs both and fuses rankings via RRF: `score = sum(1 / (k + rank_i))`.
- **Modules and Components Required:** `indexing/chunker.py`, `indexing/hasher.py`, `indexing/pipeline.py`, `embeddings/base.py`, `embeddings/local_embedder.py`, `retrieval/vector_store.py`, `retrieval/lexical_search.py`, `retrieval/hybrid_retriever.py`.
- **Recommended Folder Structure Changes:** Add `app/indexing/`, `app/embeddings/`, `app/retrieval/`, DB model `code_chunks` + FTS5 virtual table.
- **Technologies and Libraries:** ChromaDB (embedded), `sentence-transformers` or Ollama `nomic-embed-text`, SQLite FTS5, `hashlib`.
- **Internal Workflow:** Repo sync triggers `IndexingPipeline` -> Compare SHA-256 hashes -> Re-parse & chunk changed files -> Batch-embed chunks -> Upsert ChromaDB + FTS5 -> Serve hybrid queries.
- **Input and Output Specifications:**
  - *Input:* `repo_id`, `query` string, `top_k` (default 10), optional `language`/`path` filters.
  - *Output:* Ranked list of `RetrievedChunk(file_path, symbol_name, start_line, end_line, content, score)`.
- **Dependencies on Previous Phases:** Phases 2 and 3.
- **Implementation Sequence:**
  1. Implement `CodeChunker` using AST boundaries from Phase 3.
  2. Implement `ContentHasher` for incremental add/update/delete detection.
  3. Implement `LocalEmbedder` behind `BaseEmbedder`.
  4. Implement `ChromaVectorStore` and `SQLiteFTS5Search`.
  5. Implement `HybridRetriever` with RRF and search API endpoint.
- **Testing Strategy:** Integration tests verifying incremental re-indexing (modifying 1 file only re-embeds that file), deletion cleanup, and retrieval recall on sample queries.
- **Expected Deliverables:** Searchable hybrid repository knowledge base.
- **Completion Criteria:** Incremental sync updates only modified files; hybrid search returns relevant chunks in <300ms for a 500-file repo.
- **Potential Challenges and Solutions:**
  - *Challenge:* Oversized functions exceeding embedding model token limits (e.g., 512 tokens). *Solution:* Split functions >100 lines into overlapping 60-line sub-chunks with shared function header metadata.

---

### Phase 5: Local Qwen 7B Integration

- **Phase Objective:** Integrate local Qwen 7B inference via Ollama (with modular `BaseLLMClient`), supporting streaming, token budgeting, prompt templates, and structured JSON response validation.
- **Features to Implement:** `BaseLLMClient` interface; `OllamaClient` (health check, model pull/status, generate, chat, streaming); `TokenManager`; `ResponseValidator` (JSON extraction + Pydantic validation + retry); versioned prompt template registry; `model_configurations` DB persistence.
- **Technical Explanation:** Small local models (7B) require strict prompt discipline and defensive output parsing. `OllamaClient` communicates with `localhost:11434` via `httpx` async streaming, while `ResponseValidator` strips markdown code fences and repairs minor JSON formatting errors before raising typed failures.
- **Modules and Components Required:** `llm/base.py`, `llm/ollama_client.py`, `llm/token_manager.py`, `llm/response_validator.py`, `prompts/context_manager.py`, `prompts/templates/`.
- **Recommended Folder Structure Changes:** Add `app/llm/`, `app/prompts/`, DB model `model_configurations`.
- **Technologies and Libraries:** Ollama (`qwen2.5-coder:7b-instruct-q4_K_M`), `httpx`, `tiktoken` or HuggingFace `tokenizers` (for accurate Qwen token counting), Jinja2, Pydantic v2.
- **Internal Workflow:** Service builds task prompt via `ContextManager` -> `TokenManager` verifies budget -> `OllamaClient` streams or completes -> `ResponseValidator` validates schema -> Return typed result or stream SSE.
- **Input and Output Specifications:**
  - *Input:* `LLMRequest(messages, temperature, max_tokens, response_schema, stream)`.
  - *Output:* `AsyncIterator[str]` (streaming) or validated Pydantic model instance.
- **Dependencies on Previous Phases:** Phase 1.
- **Implementation Sequence:**
  1. Define `BaseLLMClient` and `LLMConfig` schemas.
  2. Implement `OllamaClient` with connection pooling, timeouts, and SSE streaming.
  3. Implement `TokenManager` for context window truncation.
  4. Implement `ResponseValidator` with JSON fence stripping and 1-retry repair loop.
  5. Add `/api/v1/system/models` endpoints for status and configuration.
- **Testing Strategy:** Unit tests with mocked `httpx` streaming/JSON responses (including malformed JSON repair tests); optional live smoke test against local Ollama when available.
- **Expected Deliverables:** Functional, modular local Qwen 7B inference engine.
- **Completion Criteria:** Streaming responses work end-to-end; malformed JSON triggers repair; switching model tag in config requires zero code changes.
- **Potential Challenges and Solutions:**
  - *Challenge:* Ollama cold-start model loading taking 5–15 seconds and triggering HTTP timeouts. *Solution:* Separate `connect_timeout` (5s) from `read_timeout` (120s) and expose a model warm-up endpoint.

---

### Phase 6: Repository-Level Code Understanding

- **Phase Objective:** Combine hybrid retrieval, AST call/import graphs, and Qwen 7B to deliver repository-wide Q&A, function/class explanations, and execution flow tracing with exact file and line citations.
- **Features to Implement:** Repository Q&A chat endpoint (SSE streaming); explain function/class endpoint; explain module interactions & execution flow; automatic 1-hop caller/callee context enrichment; clickable file/line citation formatting.
- **Technical Explanation:** When a user asks to explain a function or ask a repo question, `ContextManager` fetches top-K chunks from `HybridRetriever`, enriches them with AST callers/callees from `functions_and_classes`, wraps them in `<repository_code>` delimiters with `[FILE | LINES]` headers, and streams Qwen 7B's grounded explanation.
- **Modules and Components Required:** `prompts/templates/explain_symbol.j2`, `prompts/templates/repo_qa.j2`, `api/v1/chat.py` (or `understanding.py`), `ContextManager` extensions.
- **Recommended Folder Structure Changes:** Add understanding service module under `app/retrieval/` or `app/understanding/`, plus `app/api/v1/chat.py`.
- **Technologies and Libraries:** FastAPI `StreamingResponse` (SSE), Jinja2, Phase 3 AST Graph, Phase 4 HybridRetriever, Phase 5 OllamaClient.
- **Internal Workflow:** User selects symbol or asks question -> Retrieve hybrid chunks + AST neighbors -> Assemble token-bounded prompt -> Stream Qwen 7B answer -> Verify cited file paths exist in snapshot.
- **Input and Output Specifications:**
  - *Input:* `{ "repo_id": "...", "question": "...", "target_symbol_id": optional }`.
  - *Output:* SSE stream of markdown tokens + structured `citations: [{ file_path, start_line, end_line }]`.
- **Dependencies on Previous Phases:** Phases 3, 4, and 5.
- **Implementation Sequence:**
  1. Create prompt templates enforcing file/line citation rules and anti-hallucination instructions.
  2. Implement `CodeUnderstandingService` combining `HybridRetriever` + AST call-graph expansion.
  3. Implement post-generation citation verifier (checks that cited file paths actually exist in the indexed snapshot).
  4. Expose streaming SSE `/api/v1/chat/ask` and `/api/v1/chat/explain` endpoints.
- **Testing Strategy:** Unit tests for context assembly & token truncation; integration tests verifying citations match real indexed files on `eval_repo`.
- **Expected Deliverables:** Repository-aware AI assistant capable of grounded explanations and Q&A.
- **Completion Criteria:** Explains functions, classes, and multi-file flows with accurate file/line references and zero invented file paths.
- **Potential Challenges and Solutions:**
  - *Challenge:* Qwen 7B citing non-existent line numbers. *Solution:* Inject explicit line numbers on every source line in the prompt (`L42: def foo():`) and validate cited paths against `indexed_files`.

---

### Phase 7: Static Analysis and AI Bug Detection

- **Phase Objective:** Build a two-tier bug detection engine combining deterministic AST/linter/security rules with AI-assisted logical bug analysis, deduplication, and severity classification.
- **Features to Implement:** Custom Python AST rules (unused imports, unreachable code, mutable defaults, bare `except`); Ruff subprocess JSON runner; Bandit subprocess JSON runner; Qwen 7B logical bug analyzer; finding deduplicator; severity & source-type classification (`STATIC_*` vs `AI_HEURISTIC`).
- **Technical Explanation:** Deterministic tools run first and fast. Their JSON outputs are normalized into `AnalysisFinding` records. AI analysis runs selectively on target files/functions, strictly constrained to JSON output with `evidence`, `confidence`, and `line_range`, and is never merged as a "confirmed" static defect.
- **Modules and Components Required:** `ast_analysis/ast_rules.py`, `bug_detection/linter_runner.py`, `bug_detection/ai_detector.py`, `bug_detection/deduplicator.py`, `bug_detection/engine.py`, `api/v1/bugs.py`.
- **Recommended Folder Structure Changes:** Add `app/bug_detection/`, DB model `analysis_findings`.
- **Technologies and Libraries:** Python `ast`, Ruff (`ruff check --output-format=json`), Bandit (`bandit -f json`), Qwen 7B.
- **Internal Workflow:** Trigger scan (file or repo) -> Run AST rules + Ruff + Bandit -> Optionally run AI detector on target functions -> Deduplicate overlapping line/rule findings -> Persist to `analysis_findings`.
- **Input and Output Specifications:**
  - *Input:* `{ "repo_id": "...", "file_paths": [...], "include_ai": true }`.
  - *Output:* List of `Finding(id, source_type, severity, file_path, start_line, end_line, message, confidence, evidence)`.
- **Dependencies on Previous Phases:** Phases 3, 5, and 6.
- **Implementation Sequence:**
  1. Implement custom AST rule visitors (`ast_rules.py`).
  2. Implement `RuffRunner` and `BanditRunner` JSON parsers.
  3. Design AI logical bug prompt & Pydantic `AIFinding` schema.
  4. Implement `FindingDeduplicator` (groups same-line/overlapping findings, preserves deterministic priority).
  5. Expose `/api/v1/bugs/scan` and `/api/v1/bugs` query endpoints.
- **Testing Strategy:** Run against `tests/eval_repo` containing known syntax errors, unused imports, SQL injection (Bandit), and logical off-by-one bugs; measure precision/recall.
- **Expected Deliverables:** Bug detection and reporting engine with clear separation of deterministic vs. AI findings.
- **Completion Criteria:** Detects 100% of seeded deterministic defects in `eval_repo`; AI findings include confidence and line evidence.
- **Potential Challenges and Solutions:**
  - *Challenge:* High false-positive rate from 7B model on clean code. *Solution:* Require explicit fault-mechanism evidence in JSON schema and filter out `AI_HEURISTIC` findings with confidence < 0.65.

---

### Phase 8: AI-Based Code Fix Recommendations

- **Phase Objective:** Generate context-aware code fixes for detected bugs, produce unified diffs, validate syntax/linting, and enforce a human-approved patch and rollback workflow.
- **Features to Implement:** Root-cause bug explanation; Qwen 7B fix generation; unified diff generation; pre-apply `ast.parse` + Ruff validation; explicit human approval gate; pre-patch file backup and atomic rollback.
- **Technical Explanation:** The `FixGenerator` never writes directly to the repository. It produces a `GeneratedFix` record containing the original snippet, suggested replacement, unified diff, and validation status. Only when the user invokes the approval endpoint with `user_confirmed=True` does `PatchManager` back up the original file and perform an atomic write.
- **Modules and Components Required:** `fix_generation/generator.py`, `fix_generation/diff_utils.py`, `fix_generation/patch_manager.py`, `api/v1/fixes.py`.
- **Recommended Folder Structure Changes:** Add `app/fix_generation/`, DB model `generated_fixes`.
- **Technologies and Libraries:** Python `difflib`, `ast`, Ruff, `shutil`/atomic temp-file replace (`os.replace`), Qwen 7B.
- **Internal Workflow:** Select finding -> Fetch file + caller context -> Prompt Qwen 7B for fix -> Compute unified diff -> Validate patched AST/lint -> Store `GeneratedFix` (`PENDING_APPROVAL`) -> On user approval: backup original -> `os.replace` -> Log to `audit_logs`.
- **Input and Output Specifications:**
  - *Input:* `finding_id` (generate) or `fix_id + user_confirmed: true` (apply/rollback).
  - *Output:* `FixResponse(fix_id, explanation, unified_diff, validation_status, approval_status, can_rollback)`.
- **Dependencies on Previous Phases:** Phases 5 and 7.
- **Implementation Sequence:**
  1. Create fix generation prompt template and Pydantic `FixProposal` schema.
  2. Implement `diff_utils.py` for clean unified diff generation and in-memory `ast.parse` + Ruff validation.
  3. Implement `PatchManager` with path traversal check, backup snapshot creation, atomic apply, and rollback.
  4. Expose `/api/v1/fixes/generate`, `/approve`, and `/rollback` endpoints.
- **Testing Strategy:** Unit tests verifying invalid-syntax LLM fixes are rejected; integration tests for apply + rollback restoring byte-identical original files; security test blocking `user_confirmed=False`.
- **Expected Deliverables:** Code recommendation and safe patch management engine.
- **Completion Criteria:** 0% unvalidated syntax patches reach approval; apply + rollback restores exact original file hash; no file modified without explicit approval.
- **Potential Challenges and Solutions:**
  - *Challenge:* LLM altering indentation or unrelated lines when returning a whole-file fix. *Solution:* Scope fix generation to the target function/block line range and splice cleanly using exact line offsets.

---

### Phase 9: Unit Test Generation and Validation

- **Phase Objective:** Analyze functions and classes to generate `pytest` unit tests covering normal, edge, and error cases, execute them in a controlled environment, parse Coverage.py metrics, and diagnose failures.
- **Features to Implement:** AST signature/branch/exception analyzer; Qwen 7B `pytest` suite generator; syntax validation + repair loop; test execution integration (temporary restricted runner on internal fixtures in Phase 9, mandatory Docker sandbox in Phase 10); Coverage.py JSON parser; AI failure diagnosis.
- **Technical Explanation:** Generated tests are untrusted artifacts until executed. `TestGenerator` extracts parameter types, defaults, and raised exceptions via AST, prompts Qwen 7B for `pytest` cases, validates syntax, runs `pytest --cov`, and classifies any failures as either a generated-test defect or a genuine source bug.
- **Modules and Components Required:** `test_generation/analyzer.py`, `test_generation/generator.py`, `test_generation/coverage_parser.py`, `test_generation/engine.py`, `api/v1/tests.py`.
- **Recommended Folder Structure Changes:** Add `app/test_generation/`, DB models `generated_tests` and `test_execution_records`.
- **Technologies and Libraries:** `pytest`, `coverage` (`pytest-cov`), Python `ast`, Qwen 7B.
- **Internal Workflow:** Select function -> Analyze signature/branches -> Generate `pytest` file -> Syntax check (retry <=2) -> Dispatch to Sandbox Runner -> Parse `pytest` exit code + `coverage.json` -> If failed, run failure diagnosis -> Persist `TestExecutionRecord`.
- **Input and Output Specifications:**
  - *Input:* `{ "repo_id": "...", "symbol_id": "..." }`.
  - *Output:* `GeneratedTestResponse(test_code, validation_status, exit_code, coverage_percent, diagnosis)`.
- **Dependencies on Previous Phases:** Phases 3, 5, and 6. (Full untrusted execution depends on Phase 10).
- **Implementation Sequence:**
  1. Implement `FunctionTestAnalyzer` extracting args, type hints, return types, and `raise` statements.
  2. Implement `PytestGenerator` prompt and syntax repair loop.
  3. Implement `CoverageParser` for `coverage.json` line/branch percentages.
  4. Implement `TestGenerationEngine` behind `BaseSandboxRunner` interface (stubbed/restricted to `tests/eval_repo` in Phase 9, wired to Docker in Phase 10).
  5. Expose `/api/v1/tests/generate` and `/execute` endpoints.
- **Testing Strategy:** Unit tests for AST analyzer and coverage parser; end-to-end test generation against pure functions in `tests/eval_repo`.
- **Expected Deliverables:** Automated unit test generation and validation engine.
- **Completion Criteria:** Generates valid `pytest` suites for `eval_repo` functions; distinguishes passing verified tests from failing/unverified tests.
- **Potential Challenges and Solutions:**
  - *Challenge:* LLM inventing non-existent module import paths in generated tests. *Solution:* Inject the exact module import path computed by `StructureAnalyzer` into the prompt.

---

### Phase 10: Secure Sandbox Execution

- **Phase Objective:** Replace any temporary restricted test runner with a hardened, ephemeral Docker-based sandbox for executing untrusted repository code and AI-generated tests.
- **Features to Implement:** Minimal non-root Python test runner Docker image; `DockerSandboxRunner` implementing `BaseSandboxRunner`; strict CPU/RAM/PID/timeout/network/filesystem enforcement; deterministic container cleanup; security validation tests.
- **Technical Explanation:** Full Docker isolation becomes **mandatory in Phase 10** before any user-supplied repository or AI-generated test is executed. Containers run with `--network=none`, `--read-only`, `--cap-drop=ALL`, `--security-opt=no-new-privileges`, `pids_limit=64`, `mem_limit=512m`, and a wall-clock timeout thread that force-kills runaway containers.
- **Modules and Components Required:** `sandbox/base.py`, `sandbox/docker_runner.py`, `sandbox/policy.py`, `sandbox/dockerfiles/python-runner.Dockerfile`, `api/v1/sandbox.py`.
- **Recommended Folder Structure Changes:** Add `app/sandbox/` and `scripts/build_sandbox_image.py`.
- **Technologies and Libraries:** Docker Engine, `docker` Python SDK (`docker>=7.0`).
- **Internal Workflow:** Stage read-only repo copy + test file in UUID temp dir -> Create & start Docker container with `SandboxPolicy` -> Wait with hard timeout -> Capture stdout/stderr/coverage -> `container.remove(force=True)` -> Delete staging dir -> Log to `audit_logs`.
- **Input and Output Specifications:**
  - *Input:* `SandboxExecutionRequest(repo_path, test_files, command, timeout_sec=30)`.
  - *Output:* `ExecutionResult(exit_code, timed_out, stdout, stderr, duration_sec, coverage_data)`.
- **Dependencies on Previous Phases:** Phases 1 and 9.
- **Implementation Sequence:**
  1. Author hardened non-root `python-runner.Dockerfile` with pre-installed `pytest` and `pytest-cov`.
  2. Define `SandboxPolicy` Pydantic config (CPU, RAM, PIDs, timeout, network=none).
  3. Implement `DockerSandboxRunner` with guaranteed `try/finally` container & temp-dir cleanup.
  4. Wire `TestGenerationEngine` (Phase 9) to use `DockerSandboxRunner`.
  5. Write security escape tests (network ping, `/etc/passwd` write, fork bomb, infinite loop).
- **Testing Strategy:** Automated security test suite verifying: (a) outbound network fails, (b) host FS write fails, (c) `while True:` is killed at timeout, (d) memory bomb hits OOM inside container without affecting host.
- **Expected Deliverables:** Hardened Docker-based `SandboxExecutionManager`.
- **Completion Criteria:** All 4 sandbox security escape tests pass; zero orphaned containers after 50 consecutive runs.
- **Potential Challenges and Solutions:**
  - *Challenge:* Target repo requiring third-party packages not in the base image. *Solution:* Support an optional pre-built per-repo wheel cache or custom offline image build step gated by user approval—never open-internet `pip install` inside the test container.

---

### Phase 11: GitHub Pull Request Review

- **Phase Objective:** Integrate with GitHub's Pull Request API to fetch PR diffs, run static analysis and context-aware AI review on changed hunks, and generate structured review reports with optional approved publishing.
- **Features to Implement:** GitHub PR metadata & diff fetcher; unified diff hunk parser; static analysis on modified files; AST caller-impact lookup; Qwen 7B hunk-level review; severity-classified `PRReviewReport`; gated GitHub comment publishing.
- **Technical Explanation:** `DiffParser` maps unified diff hunks (`@@ -a,b +c,d @@`) to exact new-file line numbers so review comments anchor cleanly. `PRReviewEngine` combines Ruff/Bandit diff findings with Qwen 7B regression/security/performance analysis. Publishing to GitHub is disabled by default and requires explicit user confirmation.
- **Modules and Components Required:** `pr_review/diff_parser.py`, `pr_review/reviewer.py`, `pr_review/engine.py`, `github_connector/client.py` (PR extensions), `api/v1/prs.py`.
- **Recommended Folder Structure Changes:** Add `app/pr_review/`, DB model `pull_request_reviews`.
- **Technologies and Libraries:** `httpx`, `unidiff` (or custom hunk parser), Ruff, Bandit, Qwen 7B.
- **Internal Workflow:** Fetch PR metadata & diffs -> Parse hunks -> Run static checks on changed files -> Retrieve AST callers for modified symbols -> Prompt Qwen 7B per hunk -> Aggregate summary + comments -> Save `PRReviewReport` (`LOCAL_ONLY`) -> Optional user-approved publish.
- **Input and Output Specifications:**
  - *Input:* `{ "repo_id": "...", "pr_number": 42 }` (review) or `{ "review_id": "...", "publish_confirmed": true }` (publish).
  - *Output:* `PRReviewResponse(summary, comments: [{ file_path, line, severity, category, body }], publish_status)`.
- **Dependencies on Previous Phases:** Phases 2, 3, 5, 6, and 7.
- **Implementation Sequence:**
  1. Extend `GitHubClient` with `get_pr`, `get_pr_files`, and `post_pr_review`.
  2. Implement `DiffParser` extracting changed line ranges per file.
  3. Implement `PRReviewer` combining static findings, AST caller context, and Qwen 7B review prompt.
  4. Implement `PRReviewEngine` with `LOCAL_ONLY` default and explicit `publish_confirmed` gate + audit log.
  5. Expose `/api/v1/prs/review` and `/publish` endpoints.
- **Testing Strategy:** Unit tests for unified diff hunk parsing; mocked GitHub API integration tests; verify `publish_confirmed=False` never triggers `POST` to GitHub.
- **Expected Deliverables:** End-to-end local-first GitHub Pull Request review engine.
- **Completion Criteria:** Accurately anchors comments to valid diff lines; generates structured severity summary; zero unapproved writes to GitHub.
- **Potential Challenges and Solutions:**
  - *Challenge:* Very large PRs (50+ files) exceeding context limits. *Solution:* Prioritize source code files over lockfiles/tests, skip generated files, and review hunk-by-hunk with a configurable max-file cap.

---

### Phase 12: Frontend and Application Integration

- **Phase Objective:** Build the decoupled PySide6 desktop user interface enforcing the Light Theme design system (Section 17) across all 11 required screens.
- **Features to Implement:** Left Sidebar + Top Navigation shell; all 11 screens (Dashboard, Repository Connection, Repository Explorer, Code Analysis, Bug Detection, Fix Recommendation, Test Generation, Pull Request Review, Model Settings, Execution History, Settings); centralized theme tokens & QSS; light-themed code & diff viewers.
- **Technical Explanation — Frontend Evaluation (PySide6 Desktop vs. Web UI):**
  - *PySide6 Desktop (**Selected**):* Delivers a native, desktop-first engineering workspace (Section 17) with zero Node.js runtime dependency, native `QSplitter` multi-pane layouts, crisp `Inter`/`JetBrains Mono` typography, and strict centralized QSS theming (`tokens.py` + `stylesheet.qss`), while still communicating exclusively with FastAPI over local REST/SSE.
  - *Web UI (React + TypeScript):* Viable future option if remote browser access is ever required, as all business logic remains behind FastAPI.
- **Modules and Components Required:** `ui/main_window.py`, `ui/theme/tokens.py`, `ui/theme/stylesheet.qss`, `ui/api_client/`, `ui/components/`, `ui/screens/*`.
- **Recommended Folder Structure Changes:** Initialize `ui/` package cleanly separated from `app/` backend services.
- **Technologies and Libraries:** `PySide6` (Qt 6), `httpx` (async/threaded REST + SSE client), `Pygments` or custom `QSyntaxHighlighter` for restrained light syntax highlighting.
- **Internal Workflow:** User interacts with PySide6 desktop screens -> `ui/api_client/` calls FastAPI `/api/v1/*` & SSE streams on background `QThread`/worker -> Signals update widgets cleanly on the Qt main thread.
- **Input and Output Specifications:**
  - *Input:* User desktop actions (repo connect, chat query, scan trigger, fix approval, test run, PR review).
  - *Output:* Interactive native split views, side-by-side diffs, streaming explanations, status badges.
- **Dependencies on Previous Phases:** Phases 1–11 (API endpoints) and Section 17 (UI/UX Design System).
- **Implementation Sequence:**
  1. Implement `ui/theme/tokens.py` (all 15 mandatory Light Theme colors + typography) and `stylesheet.qss`.
  2. Build `MainWindow` shell (compact `#F0F0ED` Left Sidebar, `#F7F7F5` Top Nav, `#FFFFFF` stacked workspace) and `ui/api_client/` REST/SSE client.
  3. Build reusable `CodeEditorWidget`, `DiffViewerWidget`, `FindingsTableWidget`, `StatusBadge`, and `ConfirmActionDialog`.
  4. Implement Dashboard, Repository Connection, Repository Explorer (with streaming explanation pane), and Model Settings screens.
  5. Implement Code Analysis, Bug Detection, and Fix Recommendation (with explicit approval/rollback modal) screens.
  6. Implement Test Generation, Pull Request Review (with gated publish modal), Execution History, and Settings screens.
- **Testing Strategy:** `pytest-qt` widget tests verifying theme consistency, approval-gate dialog enforcement, and mocked FastAPI/SSE responses across all 11 screens.
- **Expected Deliverables:** Complete, decoupled PySide6 desktop application matching Section 17 visual identity.
- **Completion Criteria:** All 11 required screens implemented and connected to live FastAPI endpoints; zero hardcoded screen colors; zero business logic in `ui/`.
- **Potential Challenges and Solutions:**
  - *Challenge:* Blocking the Qt UI thread during SSE streaming or long API calls. *Solution:* Run all `httpx` REST/SSE calls in `QRunnable`/`QThread` workers and emit Qt `Signal`s to update UI widgets safely.

---

### Phase 13: End-to-End Integration and Testing

- **Phase Objective:** Validate the complete integrated system across functional, security, repository-scale, LLM quality, and resource/memory dimensions.
- **Features to Implement:** Full-stack E2E test suite; `tests/eval_repo` benchmark execution; LLM output quality evaluation harness; sandbox security penetration tests; memory & latency profiling.
- **Technical Explanation:** Individual module mocks cannot catch cross-layer issues (e.g., SQLite lock contention during concurrent indexing + chat, or Docker container timeouts under load). Phase 13 runs the real integrated pipeline end-to-end against `tests/eval_repo` and medium-sized open-source Python repositories.
- **Modules and Components Required:** `tests/e2e/`, `tests/security/`, `tests/eval_repo/`, `evaluation/run_benchmarks.py`.
- **Recommended Folder Structure Changes:** Populate `tests/e2e/`, `tests/security/`, `tests/eval_repo/`, `evaluation/datasets/`.
- **Technologies and Libraries:** `pytest`, `pytest-qt`, `psutil`, `py-spy` / `cProfile`, Ollama, Docker.
- **Internal Workflow:** Start FastAPI + Ollama + Docker -> Run E2E workflows (ingest -> explain -> detect -> fix -> test -> PR review) -> Collect benchmark metrics -> Verify security & memory bounds.
- **Input and Output Specifications:**
  - *Input:* `tests/eval_repo` + real medium repo (e.g., 200–500 Python files) + benchmark dataset.
  - *Output:* Test pass/fail report, precision/recall metrics, latency & peak RAM/VRAM report.
- **Dependencies on Previous Phases:** Phases 1–12.
- **Implementation Sequence:**
  1. Finalize `tests/eval_repo` with all 7 required code categories.
  2. Implement E2E workflow tests covering all core user journeys.
  3. Run security test suite (path traversal, prompt injection, sandbox escape, unapproved write blocks).
  4. Run `evaluation/run_benchmarks.py` and record baseline metrics.
  5. Fix integration defects and regressions.
- **Testing Strategy:** Automated CI-style execution of unit, integration, security, and E2E suites; manual review of LLM explanation/PR quality rubrics.
- **Expected Deliverables:** Integrated, verified system with recorded baseline benchmark & security test reports.
- **Completion Criteria:** 100% security tests pass; >=80% core unit test coverage; E2E workflows succeed without unhandled exceptions or OOM crashes.
- **Potential Challenges and Solutions:**
  - *Challenge:* Non-deterministic LLM outputs causing flaky E2E assertions. *Solution:* Use `temperature=0.0` / fixed `seed` in evaluation runs and assert structural/semantic invariants rather than exact phrasing.

---

### Phase 14: Optimization and Final Release

- **Phase Objective:** Optimize indexing throughput, retrieval precision, and local LLM latency/memory usage; add configuration profiles; and package the application for reproducible local installation.
- **Features to Implement:** Parallel AST parsing (`ProcessPoolExecutor`/async batching); batched embedding generation; LLM call caching (hash-keyed); hardware configuration profiles (`low_vram`, `balanced`, `high_perf`); complete user & admin documentation; release packaging scripts.
- **Technical Explanation:** Profile bottlenecks identified in Phase 13. Parallelize CPU-bound AST parsing and batch embedding calls to cut ingestion time. Cache deterministic static analysis and identical LLM prompt results by `(snapshot_id, prompt_hash)` to eliminate redundant Qwen 7B invocations.
- **Modules and Components Required:** `core/config.py` (profiles), `indexing/pipeline.py` (parallel batching), `llm/cache.py`, `scripts/install.ps1` / `scripts/install.sh`, `docs/`.
- **Recommended Folder Structure Changes:** Populate `docs/` and `scripts/` packaging helpers.
- **Technologies and Libraries:** Python `concurrent.futures`, `uvicorn`, `PyInstaller` / `Briefcase` desktop launcher bundling FastAPI + PySide6.
- **Internal Workflow:** Profile -> Optimize indexing & retrieval -> Add prompt/response cache -> Package single-command desktop launcher -> Write install & user docs -> Tag v1.0.0 release.
- **Input and Output Specifications:**
  - *Input:* Unoptimized baseline from Phase 13.
  - *Output:* Packaged release build, configuration profiles, installation guide, and post-optimization benchmark report.
- **Dependencies on Previous Phases:** Phase 13.
- **Implementation Sequence:**
  1. Parallelize file hashing/AST parsing and batch embedding upserts.
  2. Add SQLite-backed LLM response cache for identical `(snapshot_hash, task, target_hash)` requests.
  3. Implement hardware profiles (`min_cpu`, `8gb_vram`, `16gb_vram`).
  4. Package unified local launcher starting FastAPI backend + PySide6 desktop window cleanly.
  5. Write installation instructions, troubleshooting guide, and final release checklist.
- **Testing Strategy:** Re-run Phase 13 benchmark suite and verify measurable speedups in indexing and repeated queries with zero regression in accuracy or security.
- **Expected Deliverables:** Stable v1.0.0 Local AI Software Engineer release package and documentation.
- **Completion Criteria:** Meets or approaches all target KPIs in Section 21; clean single-command startup on fresh environment; all documentation verified.
- **Potential Challenges and Solutions:**
  - *Challenge:* Stale LLM cache serving outdated responses after user changes model config. *Solution:* Include `model_tag` and `prompt_template_version` in the cache key.

---

## 19. Hardware and Resource Requirements

Running **Qwen2.5-Coder-7B-Instruct** locally alongside embeddings, ChromaDB, FastAPI, and Docker requires careful memory budgeting.

### 18.1 Quantization & Context Memory Breakdown
- **4-bit (`Q4_K_M`) Weights:** ~4.7 GB + ~0.8–1.5 GB KV cache (for 4K–8K context) = **~5.5–6.2 GB VRAM**.
- **8-bit (`Q8_0`) Weights:** ~8.1 GB + ~1.5–2.5 GB KV cache (for 8K–16K context) = **~9.6–10.6 GB VRAM**.
- **System Overhead (OS + FastAPI + ChromaDB + Docker Sandbox):** ~3.5–5.0 GB system RAM.
- **Disk Space:** ~15–25 GB free SSD space (5–8 GB model weights, 2 GB Docker images, 5+ GB repo clones & vector indexes).

### 18.2 Recommended Hardware Configurations

| Tier | CPU | GPU / VRAM | System RAM | Disk | Expected Model Config & Performance |
|---|---|---|---|---|---|
| **1. Minimum Dev Machine** | 6-core x86_64 / Apple M1 | None (CPU-only) or 4 GB VRAM | **16 GB** | 25 GB SSD | `Q4_K_M`, 4,096 context, CPU/hybrid offload (~3–8 tok/s). |
| **2. Recommended Dev Machine** | 8-core Ryzen 7 / Core i7 / Apple M2 Pro | **8 GB VRAM** (RTX 3070/4060+) | **32 GB** | 50 GB NVMe | `Q4_K_M`, 8,192 context, full GPU offload (~25–45 tok/s). |
| **3. Higher-Performance Machine** | 12+ core / Apple M3 Max | **16–24 GB VRAM** (RTX 4080/4090) | **64 GB** | 100 GB NVMe | `Q8_0`, 16,384–32,768 context, concurrent embeddings + LLM (~50+ tok/s). |

### 18.3 Graceful Fallback Strategy (Insufficient GPU Memory)
1. **Automatic Layer Offload:** Ollama automatically splits Qwen 7B layers between VRAM and system RAM when VRAM < 6 GB.
2. **Dynamic Context Reduction:** If OOM is detected, `TokenManager` steps down `num_ctx` from `8192` -> `4096` -> `2048` and retries once.
3. **Sequential Execution Lock:** On low-RAM/VRAM machines (`low_vram` profile), unload or pause the embedding model before heavy LLM inference and serialize Docker sandbox runs to prevent swap thrashing.

---

## 20. Security and Threat Model

Security is enforced as a core architectural invariant.

| Threat Vector | Impact | Architectural Mitigation |
|---|---|---|
| **Malicious Code Execution** | Host compromise, data theft, persistence | All repo code & generated tests run inside ephemeral Docker containers (`--network=none`, `--read-only`, `--cap-drop=ALL`, non-root UID, 512 MB RAM, 30s timeout). Never use bare `subprocess` on untrusted code. |
| **Prompt Injection via Repo Files** | LLM tricked into suggesting backdoors or leaking secrets | Wrap all retrieved code in `<repository_code>` delimiters; system prompt explicitly marks repo text as untrusted data; output validator enforces strict schemas; human approval required for all patches. |
| **GitHub Token / Secret Exposure** | Unauthorized repo access or push | Store GitHub PATs exclusively in OS Keyring (`keyring`); never store in SQLite, `.env` defaults, or logs; redact tokens in `structlog` processors. |
| **Path Traversal** | Reading/overwriting arbitrary host files | Resolve all paths with `Path.resolve()` and verify `target.is_relative_to(workspace_root)` before any read, write, or backup. |
| **Unapproved File Modification** | Corrupted codebase or silent backdoors | `PatchManager` blocks writes unless `user_confirmed=True`; creates atomic pre-patch backups for one-click rollback. |
| **Dependency Installation Risks** | Supply-chain attack via `pip install` | Sandbox containers have `--network=none`; only pre-built base images or user-approved offline wheel caches are permitted. |
| **Resource Exhaustion (DoS)** | Host freeze from infinite loops or huge repos | File size caps (1 MB), repo file count limits, Docker `--pids-limit=64`, `--memory=512m`, `--cpus=1.0`, and hard wall-clock timeouts. |
| **Unintended GitHub Writes** | Embarrassing/noisy PR comments | PR review defaults to `LOCAL_ONLY`; publishing requires explicit two-step user confirmation and writes an immutable `audit_logs` entry. |

---

## 21. Testing and Validation Strategy

### 20.1 Multi-Layer Test Suite
- **Unit Tests (`tests/unit/`):** Fast, isolated tests using `pytest` and mocked LLM/GitHub/Docker clients covering AST parsing, chunking, RRF scoring, diff generation, token budgeting, and JSON repair.
- **Integration Tests (`tests/integration/`):** Real SQLite + Alembic migrations, ChromaDB persistence, GitPython temp repos, and Ruff/Bandit runners.
- **Security Tests (`tests/security/`):** Path traversal rejection, prompt injection delimiter checks, unapproved patch/PR-publish blocks, and Docker sandbox escape tests (network, FS write, fork bomb, OOM, timeout).
- **LLM Evaluation Tests (`evaluation/`):** Fixed-seed (`temperature=0.0`) runs measuring JSON schema compliance, citation accuracy, and bug detection precision/recall.
- **End-to-End & Regression Tests (`tests/e2e/`):** Full FastAPI + PySide6 (`pytest-qt`) workflows against `tests/eval_repo`.

### 20.2 Initial Evaluation Repository (`tests/eval_repo`)
A curated, self-contained Python repository will be built in Phase 13 (and stubbed for fixtures earlier) containing 7 explicit categories:
1. **Correct, Well-Structured Code:** Clean typed functions and classes (must yield 0 false-positive critical bugs).
2. **Syntax Errors:** Unclosed brackets, invalid indentation (must be caught deterministically by `ast.parse` without crashing ingestion).
3. **Logical Bugs:** Off-by-one loop bounds, inverted boolean conditions, missing `None` guards (targets AI logical bug detection).
4. **Missing Edge Cases:** Division without zero-check, empty list indexing (targets unit test generation).
5. **Security Vulnerabilities:** Hardcoded API key, `eval()` on user input, SQL string interpolation (must be caught deterministically by Bandit).
6. **Poorly Structured Code:** Unused imports, unreachable code after `return`, mutable default arguments, bare `except:` (must be caught deterministically by AST rules & Ruff).
7. **Untested Functions:** Business logic modules with 0% initial test coverage (targets Coverage.py delta measurement).

---

## 22. Performance Benchmarking

The targets below are **proposed engineering goals** for the Recommended Dev Machine (8 GB VRAM, 32 GB RAM), not guaranteed runtime claims.

| Metric | Measurement Method | Proposed Engineering Target |
|---|---|---|
| **Repository Indexing Speed** | Wall-clock time to parse, chunk, embed, and store 500 Python files (~50k LOC) | < 60 seconds (initial); < 3 seconds (1-file incremental) |
| **Function Extraction Accuracy** | % of functions/classes in `eval_repo` accurately extracted with line ranges | >= 98% |
| **Retrieval Relevance (Recall@5)** | % of benchmark Q&A queries where ground-truth symbol appears in top 5 hybrid results | >= 85% |
| **Code Explanation Quality** | Human/rubric score (1–5) on accuracy, flow clarity, and valid file/line citations | >= 4.0 / 5.0; 0% fabricated file paths |
| **Static Bug Precision / Recall** | Precision & recall on `eval_repo` deterministic defects | Precision >= 95%, Recall >= 95% |
| **AI Bug False Positive Rate** | % of `AI_HEURISTIC` findings on clean `eval_repo` code that are invalid | <= 25% (after confidence >= 0.65 filter) |
| **Fix Acceptance & Syntax Validity** | % of generated fixes passing `ast.parse` + Ruff; % accepted by reviewer | >= 95% syntax valid; >= 60% human-acceptable |
| **Generated Test Execution Success** | % of generated `pytest` suites that execute cleanly in sandbox without syntax/import errors | >= 75% |
| **PR Review Quality** | % of seeded PR regressions identified in benchmark PRs | >= 70% |
| **LLM Inference Latency** | Time-to-First-Token (TTFT) and generation speed on `Q4_K_M` (8 GB VRAM) | TTFT < 1.5s; >= 20 tokens/sec |
| **Peak RAM / VRAM Usage** | `psutil` + `nvidia-smi` peak during concurrent indexing/inference/sandbox | <= 12 GB System RAM; <= 7.0 GB VRAM |
| **Sandbox Startup Time** | Time from `DockerSandboxRunner.run()` call to `pytest` start | < 2.0 seconds |

---

## 23. Development Timeline and Dependencies

```mermaid
flowchart LR
    P0["Phase 0: Planning"] --> P1["Phase 1: Foundation"]
    P1 --> P2["Phase 2: Git & Repos"]
    P1 --> P5["Phase 5: Qwen 7B LLM"]
    P2 --> P3["Phase 3: AST Analysis"]
    P3 --> P4["Phase 4: Hybrid Index"]
    P3 --> P6["Phase 6: Understanding"]
    P4 --> P6
    P5 --> P6
    P5 --> P7["Phase 7: Bug Detection"]
    P6 --> P7
    P7 --> P8["Phase 8: Fix Generation"]
    P6 --> P9["Phase 9: Test Gen"]
    P9 --> P10["Phase 10: Docker Sandbox"]
    P7 --> P11["Phase 11: PR Review"]
    P10 --> P12["Phase 12: Frontend UI"]
    P8 --> P12
    P11 --> P12
    P12 --> P13["Phase 13: E2E Testing"]
    P13 --> P14["Phase 14: Optimization & Release"]
```

---

## 24. Risk Assessment and Mitigation

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| **Qwen 7B hallucinates APIs or line numbers** | High | Medium | Ground prompts with exact `[FILE \| LINES]` headers, AST call graphs, and post-generation path/syntax validation. |
| **VRAM OOM on 6–8 GB GPUs** | Medium | High | Default to `Q4_K_M`, cap `num_ctx` at 8K, implement dynamic context step-down and CPU layer fallback. |
| **Malicious or infinite-loop repo code** | Medium | Critical | Enforce Phase 10 Docker sandbox (`--network=none`, `--read-only`, CPU/RAM/PID/timeout limits) before any untrusted execution. |
| **Slow indexing on large repositories** | Medium | Medium | Respect `.gitignore`, skip binaries/>1 MB files, use SHA-256 incremental updates, parallelize AST parsing in Phase 14. |
| **GitHub API rate limiting** | Low | Medium | Cache PR metadata/diffs locally in SQLite by `head_sha` and respect `X-RateLimit-Remaining` headers. |

---

## 25. Future Enhancements

- **Multi-Language AST Support:** Enable `tree-sitter` parsers for TypeScript/JavaScript, Go, Rust, and Java via the existing `BaseParser` registry.
- **Multi-Agent Autonomous Workflows:** Coordinated planner/coder/reviewer sub-loops for multi-file feature implementation.
- **IDE Extension Integration:** VS Code / JetBrains extension connecting to the local FastAPI backend.
- **Optional Stronger Local Models:** Seamless upgrade to Qwen 14B/32B or MoE models via `model_configurations` on higher-VRAM hardware.
- **GitLab & Bitbucket Connectors:** Implement additional `GitProvider` adapters alongside `GitHubConnector`.

---

## 26. Project Progress Tracker

> **All tasks are initialized to `NOT STARTED`.**

### Phase 0: Project Planning and Environment Preparation — `[NOT STARTED]`
*Dependencies: None | Deliverable: Approved blueprint & env plan*
- [ ] Finalize functional & non-functional requirements (`NOT STARTED`)
- [ ] Confirm modular architecture & 17 component boundaries (`NOT STARTED`)
- [ ] Finalize technology stack & hardware tier (`NOT STARTED`)
- [ ] Define coding, linting (Ruff/mypy), and testing (>=80%) standards (`NOT STARTED`)

### Phase 1: Foundation and Project Structure — `[NOT STARTED]`
*Dependencies: Phase 0 | Deliverable: Working application foundation*
- [ ] Create `pyproject.toml` and modular `app/` folder skeleton (`NOT STARTED`)
- [ ] Implement Pydantic `Settings` configuration management (`NOT STARTED`)
- [ ] Implement structured logging & `audit_logs` DB model (`NOT STARTED`)
- [ ] Implement typed exception hierarchy & FastAPI `/health` endpoint (`NOT STARTED`)
- [ ] Establish `tests/unit` pytest harness (`NOT STARTED`)

### Phase 2: Git and Repository Management — `[NOT STARTED]`
*Dependencies: Phase 1 | Deliverable: Repository connection & discovery module*
- [ ] Implement OS keyring GitHub PAT storage & validation (`NOT STARTED`)
- [ ] Implement `RepositoryManager` & `GitOps` (local register, clone, branches, commits) (`NOT STARTED`)
- [ ] Implement `.gitignore`-aware `StructureAnalyzer` (languages, frameworks, entry points) (`NOT STARTED`)
- [ ] Expose `/api/v1/repos` endpoints & unit tests (`NOT STARTED`)

### Phase 3: Source Code Parsing and AST Analysis — `[NOT STARTED]`
*Dependencies: Phase 2 | Deliverable: Structured source code analysis engine*
- [ ] Define `BaseParser` & `ParsedModule` schemas (`NOT STARTED`)
- [ ] Implement `PythonASTParser` (symbols, signatures, docstrings, syntax errors) (`NOT STARTED`)
- [ ] Implement `CallGraphBuilder` (imports & intra-repo call edges) (`NOT STARTED`)
- [ ] Persist symbols to `indexed_files` & `functions_and_classes` (`NOT STARTED`)

### Phase 4: Repository Indexing and Semantic Search — `[NOT STARTED]`
*Dependencies: Phases 2, 3 | Deliverable: Searchable repository knowledge base*
- [ ] Implement AST-boundary `CodeChunker` & SHA-256 `ContentHasher` (`NOT STARTED`)
- [ ] Implement `LocalEmbedder` & ChromaDB persistent `VectorStore` (`NOT STARTED`)
- [ ] Implement SQLite FTS5 lexical search & RRF `HybridRetriever` (`NOT STARTED`)
- [ ] Verify incremental re-indexing & search latency (`NOT STARTED`)

### Phase 5: Local Qwen 7B Integration — `[NOT STARTED]`
*Dependencies: Phase 1 | Deliverable: Functional local AI inference engine*
- [ ] Define `BaseLLMClient` & `model_configurations` persistence (`NOT STARTED`)
- [ ] Implement `OllamaClient` with streaming & error handling (`NOT STARTED`)
- [ ] Implement `TokenManager` & `ResponseValidator` (JSON repair & retry) (`NOT STARTED`)
- [ ] Create Jinja2 prompt template registry & `/api/v1/system/models` endpoints (`NOT STARTED`)

### Phase 6: Repository-Level Code Understanding — `[NOT STARTED]`
*Dependencies: Phases 3, 4, 5 | Deliverable: Repository-aware AI assistant*
- [ ] Implement `ContextManager` with prompt-injection delimiters & 1-hop AST expansion (`NOT STARTED`)
- [ ] Implement `CodeUnderstandingService` (Q&A, explain symbol, execution flow) (`NOT STARTED`)
- [ ] Implement post-generation file/line citation verifier (`NOT STARTED`)
- [ ] Expose streaming SSE `/api/v1/chat/*` endpoints (`NOT STARTED`)

### Phase 7: Static Analysis and AI Bug Detection — `[NOT STARTED]`
*Dependencies: Phases 3, 5, 6 | Deliverable: Bug detection & reporting engine*
- [ ] Implement deterministic AST rules (`ast_rules.py`) (`NOT STARTED`)
- [ ] Implement Ruff & Bandit JSON subprocess runners (`NOT STARTED`)
- [ ] Implement Qwen 7B `AIDetector` with `AI_HEURISTIC` tagging & confidence (`NOT STARTED`)
- [ ] Implement `FindingDeduplicator` & `/api/v1/bugs/*` endpoints (`NOT STARTED`)

### Phase 8: AI-Based Code Fix Recommendations — `[NOT STARTED]`
*Dependencies: Phases 5, 7 | Deliverable: Code recommendation & patch management engine*
- [ ] Implement `FixGenerator` & unified diff computation (`NOT STARTED`)
- [ ] Implement pre-approval `ast.parse` + Ruff patch validation (`NOT STARTED`)
- [ ] Implement `PatchManager` (approval gate, backup snapshot, atomic apply, rollback) (`NOT STARTED`)
- [ ] Expose `/api/v1/fixes/*` endpoints (`NOT STARTED`)

### Phase 9: Unit Test Generation and Validation — `[NOT STARTED]`
*Dependencies: Phases 3, 5, 6 | Deliverable: Automated unit test generation & validation engine*
- [ ] Implement `FunctionTestAnalyzer` (params, types, branches, exceptions) (`NOT STARTED`)
- [ ] Implement `PytestGenerator` & syntax repair loop (`NOT STARTED`)
- [ ] Implement `CoverageParser` & AI failure diagnosis (`NOT STARTED`)
- [ ] Wire `TestGenerationEngine` to `BaseSandboxRunner` (`NOT STARTED`)

### Phase 10: Secure Sandbox Execution — `[NOT STARTED]`
*Dependencies: Phases 1, 9 | Deliverable: Secure Docker execution environment*
- [ ] Author hardened non-root `python-runner.Dockerfile` (`NOT STARTED`)
- [ ] Implement `DockerSandboxRunner` with CPU/RAM/PID/timeout/network/FS limits (`NOT STARTED`)
- [ ] Wire Phase 9 `TestGenerationEngine` to `DockerSandboxRunner` (`NOT STARTED`)
- [ ] Pass all sandbox escape security tests (`NOT STARTED`)

### Phase 11: GitHub Pull Request Review — `[NOT STARTED]`
*Dependencies: Phases 2, 3, 5, 6, 7 | Deliverable: Pull request review engine*
- [ ] Extend `GitHubClient` for PR metadata, files, diffs, and gated review posting (`NOT STARTED`)
- [ ] Implement `DiffParser` & static/AST hunk analysis (`NOT STARTED`)
- [ ] Implement `PRReviewer` & `LOCAL_ONLY` `PRReviewReport` persistence (`NOT STARTED`)
- [ ] Expose `/api/v1/prs/*` endpoints with two-step publish approval (`NOT STARTED`)

### Phase 12: Frontend and Application Integration — `[NOT STARTED]`
*Dependencies: Phases 1–11 | Deliverable: Integrated PySide6 desktop application (Light Theme)*
- [ ] Implement centralized Light Theme `tokens.py` & `stylesheet.qss` (`NOT STARTED`)
- [ ] Build `MainWindow` shell (Left Sidebar, Top Nav) & `ui/api_client/` (`NOT STARTED`)
- [ ] Build reusable `CodeEditorWidget`, `DiffViewerWidget`, `FindingsTableWidget`, `StatusBadge` (`NOT STARTED`)
- [ ] Build all 11 screens (Dashboard, Repo Connect, Explorer, Analysis, Bugs, Fixes, Tests, PR Review, Models, History, Settings) (`NOT STARTED`)

### Phase 13: End-to-End Integration and Testing — `[NOT STARTED]`
*Dependencies: Phases 1–12 | Deliverable: Fully integrated and tested application*
- [ ] Build 7-category `tests/eval_repo` benchmark repository (`NOT STARTED`)
- [ ] Run full E2E `pytest-qt` + API test suite (`NOT STARTED`)
- [ ] Run security test suite (traversal, injection, sandbox escape, write gates) (`NOT STARTED`)
- [ ] Execute `evaluation/run_benchmarks.py` & record baseline metrics (`NOT STARTED`)

### Phase 14: Optimization and Final Release — `[NOT STARTED]`
*Dependencies: Phase 13 | Deliverable: Stable v1.0.0 Local AI Software Engineer release*
- [ ] Parallelize AST parsing & batch embedding upserts (`NOT STARTED`)
- [ ] Implement hash-keyed LLM response cache (`NOT STARTED`)
- [ ] Add hardware profiles (`low_vram`, `balanced`, `high_perf`) (`NOT STARTED`)
- [ ] Package unified desktop launcher, write install/user docs, and tag v1.0.0 (`NOT STARTED`)

---

## 27. Development Log Template

```markdown
### Entry [YYYY-MM-DD]
- **Phase:** Phase X — <Phase Name>
- **Work Completed:**
  - <Bullet list of implemented modules, endpoints, or tests>
- **Problems Encountered:**
  - <Description of blockers, errors, or performance bottlenecks>
- **Solutions:**
  - <Root cause and implemented fix or workaround>
- **Next Steps:**
  - <Immediate next tasks>
```

---

## 28. Final Definition of Done

The **Local AI Software Engineer** v1.0.0 is considered complete when all of the following criteria are satisfied:
1. **All 15 Phases (0–14)** are marked `[DONE]` in the Project Progress Tracker.
2. **End-to-End Functionality:** Users can connect local/GitHub repos, explore AST symbols, ask grounded repository questions, scan for static + AI bugs, review/apply/rollback unified diffs, generate and sandbox-execute `pytest` suites with coverage, and generate local-first GitHub PR reviews via the UI.
3. **Security Verification:** 100% of security tests pass (Docker sandbox isolation, path traversal guards, keyring secret storage, and human-approval gates for file writes and GitHub comments).
4. **Quality & Coverage:** Core backend unit test coverage >= 80%, zero critical Ruff/Bandit issues in the application codebase itself, and recorded benchmark metrics meeting or documented against Section 21 targets.
5. **Documentation:** Installation, hardware configuration profiles, and user documentation are complete and verified on a clean environment.

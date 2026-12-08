# Local AI Software Engineer

A privacy-first, locally executed software engineering assistant powered by **Qwen 2.5 Coder 7B**, deterministic Python AST/static analysis, hybrid RAG, and Docker-isolated sandbox execution.

See [PROJECT_IMPLEMENTATION_ROADMAP.md](PROJECT_IMPLEMENTATION_ROADMAP.md) for the full architecture, UI/UX design system, and phase-by-phase blueprint.

## Quick Start (Phase 1 Foundation)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Verify health endpoint:
```powershell
curl http://127.0.0.1:8000/api/v1/system/health
```

Run tests:
```powershell
pytest tests/unit
```

"""System health and diagnostics endpoints."""

from fastapi import APIRouter
from pydantic import BaseModel

from app.core.config import get_settings
from app.db.session import check_db_health

router = APIRouter(prefix="/system", tags=["system"])


class HealthResponse(BaseModel):
    """Health check response payload."""

    status: str
    version: str
    environment: str
    db: str


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Return service and database health status."""
    settings = get_settings()
    db_ok = await check_db_health()
    return HealthResponse(
        status="ok" if db_ok else "degraded",
        version=settings.app_version,
        environment=settings.app_env,
        db="connected" if db_ok else "disconnected",
    )

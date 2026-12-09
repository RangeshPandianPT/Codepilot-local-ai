"""FastAPI application entry point and lifespan configuration."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from uuid import uuid4

import structlog
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.v1.repos import router as repos_router
from app.api.v1.system import router as system_router
from app.core.config import get_settings
from app.core.exceptions import AppException
from app.core.logging_config import configure_logging, get_logger
from app.db.session import dispose_engine, get_engine


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Initialize runtime directories, logging, and database engine."""
    settings = get_settings()
    settings.ensure_directories()
    configure_logging(
        log_dir=settings.log_dir,
        log_level=settings.log_level,
        log_json=settings.log_json,
    )
    logger = get_logger("app.lifespan")
    get_engine()
    logger.info("application_started", version=settings.app_version, env=settings.app_env)
    try:
        yield
    finally:
        await dispose_engine()
        logger.info("application_stopped")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
    )

    @application.middleware("http")
    async def request_context_middleware(request: Request, call_next):  # type: ignore[no-untyped-def]
        request_id = request.headers.get("X-Request-ID") or str(uuid4())
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(request_id=request_id)
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response

    @application.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
        request_id = request.headers.get("X-Request-ID")
        return JSONResponse(
            status_code=exc.status_code,
            content=exc.to_dict(request_id=request_id),
        )

    application.include_router(system_router, prefix="/api/v1")
    application.include_router(repos_router, prefix="/api/v1")
    return application


app = create_app()

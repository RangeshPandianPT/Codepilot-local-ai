"""Unit tests for FastAPI app, health endpoint, and error handling."""

from app.core.exceptions import NotFoundError
from app.main import create_app
from fastapi import APIRouter
from fastapi.testclient import TestClient


def test_health_endpoint_returns_ok() -> None:
    app = create_app()
    with TestClient(app) as client:
        response = client.get("/api/v1/system/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["version"] == "0.1.0"
    assert body["db"] == "connected"
    assert "X-Request-ID" in response.headers


def test_app_exception_handler_serializes_domain_error() -> None:
    app = create_app()
    test_router = APIRouter()

    @test_router.get("/boom")
    async def boom() -> None:
        raise NotFoundError("Missing item", details={"id": "abc"})

    app.include_router(test_router)

    with TestClient(app) as client:
        response = client.get("/boom", headers={"X-Request-ID": "req-test-42"})

    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "NOT_FOUND"
    assert body["error"]["request_id"] == "req-test-42"

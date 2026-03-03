"""Integration tests for the FastAPI app."""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch

from app.main import app

client = TestClient(app)
VALID_KEY = "test-key"


@pytest.fixture(autouse=True)
def patch_api_keys(monkeypatch):
    """Override API keys for testing."""
    from app.config import settings
    monkeypatch.setattr(settings, "api_keys", VALID_KEY)


def test_health_no_auth():
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "provider" in data
    assert "model" in data


def test_analyze_missing_api_key():
    resp = client.post("/api/v1/analyze", files={"file": ("test.pdf", b"data", "application/pdf")})
    assert resp.status_code == 403


def test_analyze_invalid_api_key():
    resp = client.post(
        "/api/v1/analyze",
        headers={"X-API-Key": "wrong-key"},
        files={"file": ("test.pdf", b"data", "application/pdf")},
    )
    assert resp.status_code == 403


def test_analyze_unsupported_format():
    resp = client.post(
        "/api/v1/analyze",
        headers={"X-API-Key": VALID_KEY},
        files={"file": ("test.txt", b"hello", "text/plain")},
    )
    assert resp.status_code == 422


def test_export_not_found():
    resp = client.get(
        "/api/v1/export/non-existent-id",
        headers={"X-API-Key": VALID_KEY},
    )
    assert resp.status_code == 404


def test_export_invalid_format():
    resp = client.get(
        "/api/v1/export/some-id?format=pdf",
        headers={"X-API-Key": VALID_KEY},
    )
    assert resp.status_code == 422

"""Tests for the API endpoints."""

from fastapi.testclient import TestClient

from src.api.main import app


client = TestClient(app)


def test_root():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_chat():
    """Test chat endpoint."""
    response = client.post(
        "/api/v1/chat",
        json={
            "user_id": "test-user",
            "message": "你好",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ["success", "error"]

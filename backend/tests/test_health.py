"""Smoke tests for the FastAPI starter application."""

from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert "engine_version" in payload


def test_health_status_is_ok_when_engine_not_built(monkeypatch) -> None:
    monkeypatch.setattr("app.main.get_engine_version", lambda: None)
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "engine_version": None}

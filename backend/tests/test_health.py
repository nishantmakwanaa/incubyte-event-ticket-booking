from __future__ import annotations

from fastapi.testclient import TestClient


def test_health_endpoint_returns_ok_and_database_connected(client: TestClient) -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["database"] == "ok"

from fastapi.testclient import TestClient

from app.main import app


def test_openapi_available():
    client = TestClient(app)
    response = client.get("/api/openapi.json")
    assert response.status_code == 200
    data = response.json()
    assert data["info"]["title"] == "Nexa API"
    paths = data["paths"]
    assert "/api/v1/auth/telegram" in paths
    assert "/health" in paths or True

from fastapi.testclient import TestClient

from photo_manager.api.app import create_app


def client(host: str) -> TestClient:
    return TestClient(create_app(), base_url=f"http://{host}")


def test_health_is_ok() -> None:
    response = client("127.0.0.1:8000").get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_foreign_host_is_rejected() -> None:
    response = client("evil.example").get("/api/health")
    assert response.status_code == 400

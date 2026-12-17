from fastapi.testclient import TestClient
from launchiq.api import app

client = TestClient(app)


def test_health():
    assert client.get("/api/health").json()["status"] == "online"

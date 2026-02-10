from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "environment" in data


def test_chat_contract():
    """
    Basic contract test: /chat accepts a payload and returns a structured response.
    """

    payload = {"session_id": "test-session", "message": "Buy airtime 50 bob"}
    resp = client.post("/api/chat", json=payload)
    assert resp.status_code == 200
    data = resp.json()

    assert data["session_id"] == "test-session"
    assert isinstance(data["reply"], str)
    assert "slots" in data


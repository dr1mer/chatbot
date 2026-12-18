from fastapi.testclient import TestClient
from admin_service import app

client = TestClient(app)

def test_create_request_returns_message():
    payload = {"request_id": "r1", "name": "Anna", "car_number": "ABC123", "period": "10-12"}
    response = client.post("/request", json=payload)
    assert response.status_code == 200
    assert "Anna" in response.json()["message"]

def test_unknown_request_returns_error():
    response = client.post("/decision", json={"request_id": "missing", "reply": "yes"})
    assert response.json()["error"] == "request not found"

def test_decision_can_be_used_only_once():
    payload = {"request_id": "once", "name": "Anna", "car_number": "ABC123", "period": "10-12"}
    client.post("/request", json=payload)
    first = client.post("/decision", json={"request_id": "once", "reply": "yes"}).json()
    second = client.post("/decision", json={"request_id": "once", "reply": "yes"}).json()
    assert first["approved"] is True
    assert second["error"] == "request not found"

from fastapi.testclient import TestClient
from mcp_server import api
from recorder import SHARED_TOKEN

client = TestClient(api)

def test_mcp_endpoint_rejects_missing_token():
    assert client.post("/mcp/").status_code == 401

def test_mcp_endpoint_rejects_wrong_token():
    response = client.post("/mcp/", headers={"Authorization": "Bearer wrong"})
    assert response.status_code == 401

def test_status_endpoint_is_open():
    assert client.get("/api/status").json() == {"status": "ok"}

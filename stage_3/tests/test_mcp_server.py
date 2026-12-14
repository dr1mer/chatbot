from mcp_server import record_reservation_tool
from recorder import SHARED_TOKEN

def test_tool_calls_recorder(monkeypatch):
    monkeypatch.setattr("mcp_server.record_reservation", lambda *a: "ok")
    result = record_reservation_tool("Anna", "ABC123", "10-12", SHARED_TOKEN)
    assert result == "ok"
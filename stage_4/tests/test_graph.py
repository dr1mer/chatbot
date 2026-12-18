from unittest.mock import patch
from graph import chat_node, route, record_node

@patch("graph.answer", return_value="Opening hours are 8-20.")
def test_chat_node_returns_answer(mock_answer):
    result = chat_node({"user_message": "hours?"})
    assert "8-20" in result["final_answer"]

def test_route_goes_to_admin_when_reservation_pending():
    state = {"reservation": {"name": "A"}, "admin_approved": False}
    assert route(state) == "admin"

def test_route_goes_to_record_when_approved():
    state = {"reservation": {"name": "A"}, "admin_approved": True}
    assert route(state) == "record"

# ---------- record node (MCP) ----------

RESERVATION = {"name": "Anna Nowak", "car_number": "ABC123", "period": "2030-01-01 10:00-12:00"}

def test_record_node_success_clears_state(monkeypatch):
    monkeypatch.setattr("graph._record_via_mcp", lambda res: "Recorded: Anna Nowak | ...")
    result = record_node({"reservation": RESERVATION})
    assert "recorded successfully" in result["final_answer"]
    assert result["reservation"] is None and result["admin_approved"] is False

def test_record_node_when_server_is_down(monkeypatch):
    def boom(res):
        raise ConnectionError("server down")
    monkeypatch.setattr("graph._record_via_mcp", boom)
    result = record_node({"reservation": RESERVATION})
    assert "could not be recorded" in result["final_answer"]
    assert result["reservation"] is None

def test_record_node_when_token_is_refused(monkeypatch):
    monkeypatch.setattr("graph._record_via_mcp", lambda res: "Unauthorized")
    result = record_node({"reservation": RESERVATION})
    assert "could not be recorded" in result["final_answer"]


# ---------- booking keywords and cancel ----------

@patch("graph.answer", return_value="There are 50 standard spots.")
def test_spot_question_is_not_a_booking(mock_answer):
    result = chat_node({"user_message": "How many parking spots are there?"})
    assert "50 standard spots" in result["final_answer"]

def test_booking_word_asks_for_details():
    result = chat_node({"user_message": "I want to book a place"})
    assert result["awaiting_details"] is True

def test_cancel_leaves_booking_mode():
    result = chat_node({"user_message": "I dont want to continue", "awaiting_details": True})
    assert result["awaiting_details"] is False

from unittest.mock import patch
from graph import chat_node, route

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
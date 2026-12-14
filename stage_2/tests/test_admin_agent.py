from admin_agent import build_admin_request, interpret_admin_reply

def test_build_admin_request_contains_fields():
    res = {"name": "Anna", "car_number": "ABC123", "period": "10-12"}
    msg = build_admin_request(res)
    assert "Anna" in msg and "ABC123" in msg and "YES" in msg

def test_yes_is_approved():
    assert interpret_admin_reply("YES") is True
    assert interpret_admin_reply("no") is False
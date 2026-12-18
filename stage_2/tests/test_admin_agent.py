from admin_agent import build_admin_request, interpret_admin_reply

def test_build_admin_request_contains_fields():
    res = {"name": "Anna", "car_number": "ABC123", "period": "10-12"}
    msg = build_admin_request(res)
    assert "Anna" in msg and "ABC123" in msg and "YES" in msg

def test_yes_is_approved():
    assert interpret_admin_reply("YES") is True
    assert interpret_admin_reply("no") is False

def test_admin_request_has_one_field_per_line():
    res = {"name": "Anna", "car_number": "ABC123", "period": "10-12"}
    lines = build_admin_request(res).split("\n")
    assert lines[1] == "Name: Anna"
    assert lines[2] == "Car number: ABC123"

def test_other_replies_are_not_approval():
    for reply in ["", "maybe", "yes please", "nope"]:
        assert interpret_admin_reply(reply) is False

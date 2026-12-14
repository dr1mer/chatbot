from guardrails import sanitize

def test_email_is_redacted():
    text = "Contact me at john@example.com please."
    result = sanitize(text)
    assert "[REDACTED_EMAIL]" in result
    assert "john@example.com" not in result

def test_phone_is_redacted():
    text = "Call 555-123-4567 tomorrow."
    assert "[REDACTED_PHONE]" in sanitize(text)
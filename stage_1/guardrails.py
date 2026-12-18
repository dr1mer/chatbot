import re

EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")

#anything that starts with + and a country code: +48 123 456 789, +1 (555) 123-4567
INTL_PHONE = r"\+\d{1,3}(?:[\s.-]?\(?\d{1,4}\)?){2,5}"
# 2) local formats: 123-456-7890, (555) 123-4567, 123 456 789
LOCAL_PHONE = r"(?<!\d)(?:\(\d{3}\)\s?|\d{3}[-.\s]?)\d{3}[-.\s]?\d{3,4}(?!\d)"
PHONE_PATTERN = re.compile(f"{INTL_PHONE}|{LOCAL_PHONE}")

CARD_PATTERN = re.compile(r"\b(?:\d[ -]?){12,18}\d\b")

def sanitize(text: str) -> str:
    text = EMAIL_PATTERN.sub("[REDACTED_EMAIL]", text)
    text = CARD_PATTERN.sub("[REDACTED_CARD]", text)    # card before phone
    text = PHONE_PATTERN.sub("[REDACTED_PHONE]", text)
    return text
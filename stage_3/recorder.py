import os
from pathlib import Path
from datetime import datetime

SHARED_TOKEN = os.getenv("MCP_SHARED_TOKEN", "change-me")
RESERVATION_FILE = Path("confirmed_reservations.txt")
LOCK_FILE = Path("confirmed_reservations.lock")

def _sanitize(value: str) -> str:
    return value.replace("|", "-").replace("\n", " ").strip()

def record_reservation(name: str, car_number: str, period: str, token: str) -> str:
    if token != SHARED_TOKEN:
        return "Unauthorized"

    line = " | ".join([
        _sanitize(name),
        _sanitize(car_number),
        _sanitize(period),
        datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
    ])

    with open(LOCK_FILE, "w"):
        with open(RESERVATION_FILE, "a") as f:
            f.write(line + "\n")
    return f"Recorded: {line}"
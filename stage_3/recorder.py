import os
from pathlib import Path
from datetime import datetime, timezone


SHARED_TOKEN = os.getenv("MCP_SHARED_TOKEN", "change-me")
RESERVATION_FILE = Path("confirmed_reservations.txt")
LOCK_FILE = Path("confirmed_reservations.lock")
#It is a placeholder; a database would fix it.
HEADER = "Name | Car Number | Reservation Period | Approval Time\n"

def _sanitize(value: str) -> str:
    return value.replace("|", "-").replace("\n", " ").strip()

def record_reservation(name: str, car_number: str, period: str, token: str) -> str:
    if token != SHARED_TOKEN:
        return "Unauthorized"

    line = " | ".join([
        _sanitize(name),
        _sanitize(car_number),
        _sanitize(period),
        datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
    ])

    with open(LOCK_FILE, "w"):
        file_exists = RESERVATION_FILE.exists() and RESERVATION_FILE.stat().st_size > 0
        with open(RESERVATION_FILE, "a", encoding="utf-8") as f:
            if not file_exists:
                f.write(HEADER)
            f.write(line + "\n")
    return f"Recorded: {line}"
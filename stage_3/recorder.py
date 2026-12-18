import os
from pathlib import Path
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

SHARED_TOKEN = os.getenv("MCP_SHARED_TOKEN", "change-me")
_HERE = Path(__file__).resolve().parent
RESERVATION_FILE = _HERE / "confirmed_reservations.txt"
LOCK_FILE = _HERE / "confirmed_reservations.lock"
#It is a placeholder; a database would fix it.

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
        with open(RESERVATION_FILE, "a") as f:
            f.write(line + "\n")
    return f"Recorded: {line}"
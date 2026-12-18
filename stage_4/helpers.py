from datetime import datetime

OPEN_HOUR = 6
CLOSE_HOUR = 23


def parse_period(period: str) -> tuple[datetime, datetime] | None:
    """Parse 'YYYY-MM-DD HH:MM-HH:MM' into start/end datetimes."""
    try:
        date_part, time_range = period.strip().split(" ", 1)
        start_str, end_str = time_range.split("-")
        start = datetime.strptime(f"{date_part} {start_str.strip()}", "%Y-%m-%d %H:%M")
        end = datetime.strptime(f"{date_part} {end_str.strip()}", "%Y-%m-%d %H:%M")
        return start, end
    except (ValueError, AttributeError):
        return None


def within_working_hours(period: str) -> tuple[bool, str]:
    """Return (ok, reason)."""
    parsed = parse_period(period)
    if parsed is None:
        return False, "The reservation period format is invalid."

    start, end = parsed
    if start < datetime.now():
        return False, "The reservation must be in the future."
    if start >= end:
        return False, "The end time must be after the start time."
    if start.hour < OPEN_HOUR or end.hour > CLOSE_HOUR or (
        end.hour == CLOSE_HOUR and end.minute > 0
    ):
        return (
            False,
            f"The parking is open from {OPEN_HOUR:02d}:00 to {CLOSE_HOUR:02d}:00. "
            "Please choose a period within working hours.",
        )
    return True, ""
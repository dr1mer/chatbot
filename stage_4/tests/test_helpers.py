from datetime import datetime, timedelta
from helpers import within_working_hours

def _tomorrow():
    return (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")

def test_valid_period_is_accepted():
    assert within_working_hours(f"{_tomorrow()} 10:00-12:00") == (True, "")

def test_before_opening_is_refused():
    ok, _ = within_working_hours(f"{_tomorrow()} 03:00-05:00")
    assert not ok

def test_after_closing_is_refused():
    ok, _ = within_working_hours(f"{_tomorrow()} 22:00-23:30")
    assert not ok

def test_end_before_start_is_refused():
    ok, reason = within_working_hours(f"{_tomorrow()} 12:00-10:00")
    assert not ok and "after the start" in reason

def test_past_date_is_refused():
    ok, reason = within_working_hours("2020-01-01 10:00-12:00")
    assert not ok and "future" in reason

def test_bad_format_is_refused():
    ok, _ = within_working_hours("tomorrow afternoon")
    assert not ok

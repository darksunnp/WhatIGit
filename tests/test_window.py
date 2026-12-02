"""Tests for window.py: turning "now" into a (start, end) pair."""

from datetime import UTC, datetime, timedelta, timezone

import pytest

from gitweek.window import last_7_days

PLUS_0530 = timezone(timedelta(hours=5, minutes=30))
MINUS_0700 = timezone(timedelta(hours=-7))

# Thursday 26 Nov 2026, 15:30:45.123456, in a +05:30 time zone.
NOW = datetime(2026, 11, 26, 15, 30, 45, 123456, tzinfo=PLUS_0530)


def test_end_is_now() -> None:
    _, end = last_7_days(NOW)
    assert end == NOW


def test_start_is_midnight_six_days_ago() -> None:
    # Today plus the 6 days before it = 7 calendar days, so the chart has 7 bars.
    start, _ = last_7_days(NOW)
    assert start == datetime(2026, 11, 20, 0, 0, 0, 0, tzinfo=PLUS_0530)


def test_window_covers_exactly_seven_calendar_days() -> None:
    start, end = last_7_days(NOW)
    assert (end.date() - start.date()).days == 6


@pytest.mark.parametrize("tz", [UTC, PLUS_0530, MINUS_0700])
def test_start_keeps_the_time_zone_of_now(tz: timezone) -> None:
    start, _ = last_7_days(NOW.replace(tzinfo=tz))
    assert start.utcoffset() == tz.utcoffset(None)


def test_just_after_midnight() -> None:
    now = datetime(2026, 11, 26, 0, 5, tzinfo=PLUS_0530)
    start, _ = last_7_days(now)
    assert start == datetime(2026, 11, 20, tzinfo=PLUS_0530)


def test_crosses_month_and_year() -> None:
    now = datetime(2027, 1, 3, 9, 0, tzinfo=UTC)
    start, _ = last_7_days(now)
    assert start == datetime(2026, 12, 28, tzinfo=UTC)


def test_now_without_time_zone_is_rejected() -> None:
    # A naive datetime would crash later when compared with commit dates.
    with pytest.raises(ValueError, match="time zone"):
        last_7_days(datetime(2026, 11, 26, 15, 30))

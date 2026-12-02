from datetime import datetime, timedelta


def last_7_days(now: datetime) -> tuple[datetime, datetime]:
    if now.tzinfo is None:
        raise ValueError("now must have a time zone value")
    start = now - timedelta(days=6)
    start = start.replace(hour=0, minute=0, second=0, microsecond=0)
    return start, now


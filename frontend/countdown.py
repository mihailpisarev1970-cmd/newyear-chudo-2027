from datetime import datetime, timezone
from math import ceil
from zoneinfo import ZoneInfo


def countdown(target: datetime, now: datetime | None = None) -> tuple[int, int, int, int] | None:
    """Return the remaining whole seconds, or None once the target is reached."""
    if target.tzinfo is None or target.utcoffset() is None:
        raise ValueError('Target must be timezone-aware')
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError('Current time must be timezone-aware')
    seconds = max(0, ceil((target.astimezone(timezone.utc) - now.astimezone(timezone.utc)).total_seconds()))
    if seconds == 0:
        return None
    days, seconds = divmod(seconds, 86400)
    hours, seconds = divmod(seconds, 3600)
    minutes, seconds = divmod(seconds, 60)
    return days, hours, minutes, seconds


def new_year_target(timezone_name: str) -> datetime:
    return datetime(2027, 1, 1, tzinfo=ZoneInfo(timezone_name))
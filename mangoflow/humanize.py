"""Wrapper exposing Django's humanize filters as Python functions.

Usage:
    from mangoflow.humanize import naturaltime, intcomma, naturalday
"""

from __future__ import annotations

from typing import Any


def intcomma(value: Any) -> str:
    """Format a number with thousand separators."""
    try:
        return f"{int(value):,}"
    except (ValueError, TypeError):
        return str(value)


def naturaltime(value: Any) -> str:
    """Render a datetime as relative time (3 hours ago, just now, etc.)."""
    if value is None:
        return ""

    from datetime import datetime, timezone

    if not hasattr(value, "year"):
        return str(value)

    now = datetime.now(timezone.utc) if value.tzinfo else datetime.now()
    delta = now - value
    seconds = delta.total_seconds()

    if seconds < 0:
        return "in the future"
    if seconds < 60:
        return "just now"
    if seconds < 3600:
        m = int(seconds // 60)
        return f"{m} minute{'s' if m > 1 else ''} ago"
    if seconds < 86400:
        h = int(seconds // 3600)
        return f"{h} hour{'s' if h > 1 else ''} ago"
    if seconds < 2592000:
        d = int(seconds // 86400)
        return f"{d} day{'s' if d > 1 else ''} ago"
    if seconds < 31536000:
        m = int(seconds // 2592000)
        return f"{m} month{'s' if m > 1 else ''} ago"
    y = int(seconds // 31536000)
    return f"{y} year{'s' if y > 1 else ''} ago"


def naturalday(value: Any) -> str:
    """Render a date as 'today', 'yesterday', or formatted date."""
    if value is None:
        return ""

    from datetime import date, datetime, timedelta

    if isinstance(value, datetime):
        d = value.date()
    elif isinstance(value, date):
        d = value
    else:
        return str(value)

    today = date.today()
    if d == today:
        return "today"
    if d == today - timedelta(days=1):
        return "yesterday"
    if d == today + timedelta(days=1):
        return "tomorrow"
    return d.strftime("%B %d, %Y")


def ordinal(value: Any) -> str:
    """Render a number as an ordinal (1st, 2nd, 3rd, ...)."""
    try:
        n = int(value)
    except (ValueError, TypeError):
        return str(value)

    if 10 <= n % 100 <= 20:
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")

    return f"{n}{suffix}"

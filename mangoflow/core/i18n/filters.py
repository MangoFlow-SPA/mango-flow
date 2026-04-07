"""Localized template filters: currency, date, intcomma, naturaltime."""

from __future__ import annotations

from typing import Any

from django import template
from django.utils.html import escape

register = template.Library()


@register.filter(name="currency")
def currency_filter(value: Any, currency_code: str = "USD") -> str:
    """Format a number as currency.

    Usage: {{ price|currency:'XOF' }}  -> "1 500 FCFA"
            {{ price|currency:'EUR' }}  -> "1,500.00 €"
    """
    try:
        amount = float(value)
    except (ValueError, TypeError):
        return str(value)

    # Currency-specific formatting
    if currency_code == "XOF" or currency_code == "XAF":
        formatted = f"{int(amount):,}".replace(",", " ")
        return f"{formatted} FCFA"
    elif currency_code == "EUR":
        formatted = f"{amount:,.2f}".replace(",", " ").replace(".", ",")
        return f"{formatted} €"
    elif currency_code == "USD":
        return f"${amount:,.2f}"
    elif currency_code == "GBP":
        return f"£{amount:,.2f}"
    elif currency_code == "JPY":
        return f"¥{int(amount):,}"
    else:
        return f"{amount:,.2f} {currency_code}"


@register.filter(name="intcomma_safe")
def intcomma_filter(value: Any) -> str:
    """Format a number with thousand separators.

    Usage: {{ count|intcomma_safe }}  -> "1,000,000"
    """
    try:
        return f"{int(value):,}"
    except (ValueError, TypeError):
        return str(value)


@register.filter(name="filesize")
def filesize_filter(value: Any) -> str:
    """Format a byte count as a human-readable file size.

    Usage: {{ bytes|filesize }}  -> "1.5 MB"
    """
    try:
        size = float(value)
    except (ValueError, TypeError):
        return str(value)

    units = ["B", "KB", "MB", "GB", "TB"]
    idx = 0
    while size >= 1024 and idx < len(units) - 1:
        size /= 1024
        idx += 1

    if idx == 0:
        return f"{int(size)} {units[idx]}"
    return f"{size:.1f} {units[idx]}"


@register.filter(name="timeago")
def timeago_filter(value: Any) -> str:
    """Render a datetime as relative time (e.g., '3 hours ago')."""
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
        return f"{int(seconds // 60)} minutes ago"
    if seconds < 86400:
        return f"{int(seconds // 3600)} hours ago"
    if seconds < 2592000:
        return f"{int(seconds // 86400)} days ago"
    if seconds < 31536000:
        return f"{int(seconds // 2592000)} months ago"
    return f"{int(seconds // 31536000)} years ago"

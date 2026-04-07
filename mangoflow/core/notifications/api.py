"""Persistent notifications API.

In-memory implementation. Production should use a Django model
(MangoNotification) or a Redis backend.
"""

from __future__ import annotations

import time
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4


@dataclass
class Notification:
    id: str
    user_id: int | str
    message: str
    type: str = "info"  # info | success | warning | error
    link: str = ""
    data: dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)
    read: bool = False


# In-memory store: user_id -> list of notifications
_store: dict[Any, list[Notification]] = defaultdict(list)


def notify(
    user: Any,
    message: str,
    type: str = "info",
    link: str = "",
    **data: Any,
) -> Notification:
    """Send a persistent notification to a user.

    Usage:
        from mangoflow import notify
        notify(user, 'New comment on your post', type='info', link='/blog/hello')
    """
    user_id = getattr(user, "pk", None) or getattr(user, "id", None) or str(user)

    notification = Notification(
        id=str(uuid4())[:8],
        user_id=user_id,
        message=message,
        type=type,
        link=link,
        data=data,
    )

    _store[user_id].append(notification)
    return notification


def get_unread(user: Any) -> list[Notification]:
    """Get unread notifications for a user."""
    user_id = getattr(user, "pk", None) or getattr(user, "id", None) or str(user)
    return [n for n in _store.get(user_id, []) if not n.read]


def get_all(user: Any, limit: int = 50) -> list[Notification]:
    """Get all notifications for a user (most recent first)."""
    user_id = getattr(user, "pk", None) or getattr(user, "id", None) or str(user)
    notifs = sorted(_store.get(user_id, []), key=lambda n: n.created_at, reverse=True)
    return notifs[:limit]


def mark_read(user: Any, notification_id: str) -> bool:
    """Mark a notification as read."""
    user_id = getattr(user, "pk", None) or getattr(user, "id", None) or str(user)
    for n in _store.get(user_id, []):
        if n.id == notification_id:
            n.read = True
            return True
    return False


def mark_all_read(user: Any) -> int:
    """Mark all notifications as read. Returns the count."""
    user_id = getattr(user, "pk", None) or getattr(user, "id", None) or str(user)
    count = 0
    for n in _store.get(user_id, []):
        if not n.read:
            n.read = True
            count += 1
    return count


def clear_all() -> None:
    """Clear all notifications (for testing)."""
    _store.clear()

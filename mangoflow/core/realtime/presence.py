"""Live presence — track online users per channel.

In-memory implementation. For production, use Redis with TTL.
"""

from __future__ import annotations

import time
from threading import Lock
from typing import Any


_lock = Lock()
_presence: dict[str, dict[Any, dict]] = {}  # channel -> {user_id: meta}

# Presence entries expire after this many seconds without a heartbeat
PRESENCE_TTL = 60


def join_presence(channel: str, user_id: Any, metadata: dict | None = None) -> None:
    """Mark a user as present in a channel."""
    with _lock:
        if channel not in _presence:
            _presence[channel] = {}
        _presence[channel][user_id] = {
            "user_id": user_id,
            "joined_at": time.time(),
            "last_seen": time.time(),
            **(metadata or {}),
        }


def leave_presence(channel: str, user_id: Any) -> None:
    """Remove a user from a channel."""
    with _lock:
        if channel in _presence:
            _presence[channel].pop(user_id, None)


def heartbeat(channel: str, user_id: Any) -> None:
    """Update a user's last_seen timestamp."""
    with _lock:
        if channel in _presence and user_id in _presence[channel]:
            _presence[channel][user_id]["last_seen"] = time.time()


def get_presence(channel: str) -> list[dict]:
    """Get the list of online users for a channel (auto-prunes expired)."""
    with _lock:
        if channel not in _presence:
            return []

        now = time.time()
        users = []
        expired = []

        for user_id, meta in _presence[channel].items():
            if now - meta["last_seen"] > PRESENCE_TTL:
                expired.append(user_id)
            else:
                users.append(meta)

        # Prune expired
        for uid in expired:
            del _presence[channel][uid]

        return users


def clear_all() -> None:
    """Clear all presence data (for testing)."""
    with _lock:
        _presence.clear()

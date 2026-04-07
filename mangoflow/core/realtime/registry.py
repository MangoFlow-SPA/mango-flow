"""Live query subscription registry.

Tracks active subscriptions and dispatches change events to subscribers.
In-memory implementation; for production multi-process, use Redis Pub/Sub.
"""

from __future__ import annotations

import queue
import threading
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4


@dataclass
class LiveQuery:
    """A live query subscription."""
    id: str
    model_label: str  # 'app.Model'
    filter_expr: str
    client_id: str
    queue: queue.Queue = field(default_factory=lambda: queue.Queue(maxsize=100))
    user_id: int | str | None = None


# Global state — protected by lock
_lock = threading.Lock()
_subscriptions: dict[str, LiveQuery] = {}
_by_model: dict[str, set[str]] = defaultdict(set)


def register_subscription(
    model_label: str,
    filter_expr: str = "",
    client_id: str = "",
    user_id: Any = None,
) -> LiveQuery:
    """Register a new live query subscription."""
    sub = LiveQuery(
        id=str(uuid4())[:8],
        model_label=model_label,
        filter_expr=filter_expr,
        client_id=client_id or str(uuid4())[:8],
        user_id=user_id,
    )

    with _lock:
        _subscriptions[sub.id] = sub
        _by_model[model_label].add(sub.id)

    return sub


def unregister_subscription(subscription_id: str) -> None:
    """Remove a subscription."""
    with _lock:
        sub = _subscriptions.pop(subscription_id, None)
        if sub:
            _by_model[sub.model_label].discard(subscription_id)


def get_subscriptions_for_model(model_label: str) -> list[LiveQuery]:
    """Get all active subscriptions for a model."""
    with _lock:
        ids = list(_by_model.get(model_label, set()))
        return [_subscriptions[i] for i in ids if i in _subscriptions]


def broadcast_change(model_label: str, instance_data: dict[str, Any], action: str = "update") -> int:
    """Push a change notification to all subscribers of a model.

    Returns the number of subscribers notified.
    """
    notified = 0
    subscriptions = get_subscriptions_for_model(model_label)

    for sub in subscriptions:
        try:
            sub.queue.put_nowait({
                "type": action,
                "model": model_label,
                "data": instance_data,
            })
            notified += 1
        except queue.Full:
            # Drop the slowest subscriber
            pass

    return notified


def stats() -> dict[str, int]:
    """Return registry statistics."""
    with _lock:
        return {
            "subscriptions": len(_subscriptions),
            "models_observed": len(_by_model),
        }


def clear_all() -> None:
    """Clear all subscriptions (for testing)."""
    with _lock:
        _subscriptions.clear()
        _by_model.clear()

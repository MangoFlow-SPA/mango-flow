"""MangoFlow realtime system using Server-Sent Events.

Provides {% live_query %} and {% live_presence %} for real-time updates
without requiring Django Channels.
"""

from mangoflow.core.realtime.registry import (
    LiveQuery, register_subscription, unregister_subscription,
    get_subscriptions_for_model, broadcast_change,
)

__all__ = [
    "LiveQuery", "register_subscription", "unregister_subscription",
    "get_subscriptions_for_model", "broadcast_change",
]

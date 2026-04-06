"""Feature flag evaluation engine.

Strategies:
  - True/False: boolean toggle
  - 'percentage:N': enabled for N% of users (deterministic hash)
  - 'users:1,5,42': enabled for specific user IDs
  - 'groups:beta,staff': enabled for Django groups
"""

from __future__ import annotations

import hashlib
from typing import Any


def feature_enabled(flag_name: str, request: Any = None) -> bool:
    """Check if a feature flag is enabled.

    Reads from Config.Features.flags dict via Django settings.
    """
    from django.conf import settings

    config = getattr(settings, "MANGOFLOW_CONFIG", None)
    if config is None:
        return False

    features = getattr(config, "features", None)
    if features is None:
        return False

    flags = getattr(features, "flags", {})
    value = flags.get(flag_name)

    if value is None:
        return False

    return _evaluate_strategy(value, flag_name, request)


def _evaluate_strategy(value: Any, flag_name: str, request: Any) -> bool:
    """Evaluate a flag value/strategy."""
    # Boolean
    if isinstance(value, bool):
        return value

    if not isinstance(value, str):
        return bool(value)

    # String strategies
    if value.startswith("percentage:"):
        try:
            pct = int(value.split(":")[1])
        except (ValueError, IndexError):
            return False
        return _percentage_check(flag_name, request, pct)

    elif value.startswith("users:"):
        user_ids = value.split(":")[1].split(",")
        if request and hasattr(request, "user") and request.user.is_authenticated:
            return str(request.user.pk) in user_ids
        return False

    elif value.startswith("groups:"):
        group_names = [g.strip() for g in value.split(":")[1].split(",")]
        if request and hasattr(request, "user") and request.user.is_authenticated:
            user_groups = set(request.user.groups.values_list("name", flat=True))
            return bool(user_groups & set(group_names))
        return False

    # Unknown strategy — treat as truthy string
    return bool(value)


def _percentage_check(flag_name: str, request: Any, percentage: int) -> bool:
    """Deterministic percentage check using hash of flag + user."""
    if request and hasattr(request, "user") and request.user.is_authenticated:
        key = f"{flag_name}:{request.user.pk}"
    elif request:
        # Use session key for anonymous users
        session_key = getattr(getattr(request, "session", None), "session_key", "") or ""
        key = f"{flag_name}:{session_key}"
    else:
        key = flag_name

    hash_val = int(hashlib.md5(key.encode()).hexdigest(), 16) % 100
    return hash_val < percentage

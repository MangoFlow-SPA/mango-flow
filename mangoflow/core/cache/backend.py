"""Cache backend wrapper — thin layer over Django's cache framework.

Provides key generation, get/set/delete, and logging for MangoFlow caches.
"""

from __future__ import annotations

import hashlib
import logging
from typing import Any

from django.core.cache import cache as django_cache

logger = logging.getLogger("mangoflow.cache")

_KEY_PREFIX = "mango:"

# Track model -> cache keys for invalidation
_model_dependencies: dict[str, set[str]] = {}


def cache_key(prefix: str, *parts: Any) -> str:
    """Generate a consistent cache key."""
    key_parts = [_KEY_PREFIX, prefix] + [str(p) for p in parts if p]
    raw = ":".join(key_parts)
    # Ensure key length is within Django's limit (250 chars)
    if len(raw) > 200:
        suffix = hashlib.md5(raw.encode()).hexdigest()[:12]
        raw = raw[:187] + ":" + suffix
    return raw


def cache_get(key: str) -> Any:
    """Get a value from cache. Returns None on miss."""
    value = django_cache.get(key)
    if value is not None:
        logger.debug("HIT  %s", key)
    else:
        logger.debug("MISS %s", key)
    return value


def cache_set(key: str, value: Any, timeout: int | None = None, model_label: str = "") -> None:
    """Set a value in cache with optional timeout and model dependency tracking."""
    django_cache.set(key, value, timeout)
    logger.debug("SET  %s (TTL: %s)", key, timeout)

    # Track model dependency for invalidation
    if model_label:
        _model_dependencies.setdefault(model_label, set()).add(key)


def cache_delete(key: str) -> None:
    """Delete a cache entry."""
    django_cache.delete(key)
    logger.debug("DELETE %s", key)


def invalidate_query_cache(model_label: str) -> None:
    """Invalidate all cache entries dependent on a model.

    Called by signal handlers when a model is saved/deleted.

    Args:
        model_label: 'app_label.ModelName' (e.g., 'blog.Post')
    """
    keys = _model_dependencies.pop(model_label, set())
    if keys:
        for key in keys:
            django_cache.delete(key)
        logger.debug("INVALIDATE %s (%d keys)", model_label, len(keys))


def get_cache_stats() -> dict[str, Any]:
    """Get cache statistics (basic info — backend-dependent)."""
    backend_name = type(django_cache).__name__
    return {
        "backend": backend_name,
        "key_prefix": _KEY_PREFIX,
        "tracked_models": len(_model_dependencies),
        "tracked_keys": sum(len(v) for v in _model_dependencies.values()),
    }

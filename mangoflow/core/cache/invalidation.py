"""Signal-based cache invalidation.

Connects post_save and post_delete signals to invalidate cache entries
that depend on the modified model.
"""

from __future__ import annotations

import logging

from django.db.models.signals import post_save, post_delete

logger = logging.getLogger("mangoflow.cache")

_signals_connected = False


def setup_cache_signals() -> None:
    """Connect signals for all models to invalidate caches on changes.

    Called from AppConfig.ready().
    """
    global _signals_connected
    if _signals_connected:
        return
    _signals_connected = True

    post_save.connect(_on_model_change)
    post_delete.connect(_on_model_change)

    logger.debug("Cache invalidation signals connected")


def _on_model_change(sender: type, instance: object, **kwargs: object) -> None:
    """Signal handler — invalidate cache entries for the changed model."""
    from mangoflow.core.cache.backend import invalidate_query_cache

    model_label = f"{sender._meta.app_label}.{sender._meta.object_name}"
    invalidate_query_cache(model_label)

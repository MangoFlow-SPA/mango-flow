"""Feature flag backends — memory (default) and database.

The database backend lets you toggle flags at runtime without redeploying:

    from mangoflow.core.features.backend import DBFlagBackend
    backend = DBFlagBackend()
    backend.set("new_checkout", True)
    backend.get("new_checkout")  # True
"""

from __future__ import annotations

from typing import Any


class MemoryFlagBackend:
    """Simple in-memory backend (default)."""

    def __init__(self):
        self._flags: dict[str, Any] = {}

    def get(self, name: str) -> Any:
        return self._flags.get(name)

    def set(self, name: str, value: Any) -> None:
        self._flags[name] = value

    def delete(self, name: str) -> bool:
        return self._flags.pop(name, None) is not None

    def all(self) -> dict[str, Any]:
        return dict(self._flags)


class DBFlagBackend:
    """Database-backed feature flag store using Django cache as persistence layer.

    Production deployments should use a real model — see `mangoflow.core.features.models.FeatureFlag`
    if you need audit trails or admin UI integration.
    """

    CACHE_PREFIX = "mangoflow:feature:"
    CACHE_TIMEOUT = None  # never expire

    def get(self, name: str) -> Any:
        from django.core.cache import cache
        return cache.get(self.CACHE_PREFIX + name)

    def set(self, name: str, value: Any) -> None:
        from django.core.cache import cache
        cache.set(self.CACHE_PREFIX + name, value, timeout=self.CACHE_TIMEOUT)

    def delete(self, name: str) -> bool:
        from django.core.cache import cache
        key = self.CACHE_PREFIX + name
        existed = cache.get(key) is not None
        cache.delete(key)
        return existed

    def all(self) -> dict[str, Any]:
        # Cache backends generally don't support enumeration; return empty.
        # Use a model-backed implementation for full enumeration.
        return {}


_default: MemoryFlagBackend | DBFlagBackend = MemoryFlagBackend()


def get_backend():
    return _default


def set_backend(backend) -> None:
    global _default
    _default = backend

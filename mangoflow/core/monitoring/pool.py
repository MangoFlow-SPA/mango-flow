"""Database connection pooling configuration helpers.

Django 5.1+ supports connection pooling natively for psycopg3 via
DATABASES['default']['OPTIONS']['pool'] = {...}. This module builds
that config from a simple high-level spec.
"""

from __future__ import annotations

from typing import Any


def build_pool_options(
    min_size: int = 4,
    max_size: int = 20,
    max_idle: float = 600.0,
    max_lifetime: float = 3600.0,
    timeout: float = 30.0,
) -> dict[str, Any]:
    """Build OPTIONS['pool'] dict for Django postgres connection pooling."""
    return {
        "pool": {
            "min_size": min_size,
            "max_size": max_size,
            "max_idle": max_idle,
            "max_lifetime": max_lifetime,
            "timeout": timeout,
        }
    }


def apply_pool_to_databases(databases: dict[str, Any], **pool_kwargs: Any) -> None:
    """Mutate Django DATABASES dict to enable pooling on postgres engines."""
    options = build_pool_options(**pool_kwargs)
    for alias, config in databases.items():
        engine = config.get("ENGINE", "")
        if "postgresql" in engine:
            existing = config.setdefault("OPTIONS", {})
            existing.update(options)

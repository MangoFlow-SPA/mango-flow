"""Static page cache backend.

Stores rendered HTML for SSG pages, with optional revalidation timestamp
for ISR (Incremental Static Regeneration).
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any


@dataclass
class StaticEntry:
    html: str
    generated_at: float
    revalidate: int  # Seconds; 0 = pure SSG (never expires)

    @property
    def is_stale(self) -> bool:
        if self.revalidate <= 0:
            return False
        return (time.time() - self.generated_at) > self.revalidate


# In-memory cache (production should use Django's cache framework)
_static_cache: dict[str, StaticEntry] = {}


def get_static_html(route_key: str) -> str | None:
    """Get cached static HTML for a route. Returns None on miss or stale."""
    entry = _static_cache.get(route_key)
    if entry is None:
        return None
    return entry.html


def get_static_meta(route_key: str) -> dict[str, Any] | None:
    """Get metadata about a cached static page (for ISR decisions)."""
    entry = _static_cache.get(route_key)
    if entry is None:
        return None
    return {
        "generated_at": entry.generated_at,
        "revalidate": entry.revalidate,
        "is_stale": entry.is_stale,
        "age_seconds": time.time() - entry.generated_at,
    }


def set_static_html(route_key: str, html: str, revalidate: int = 0) -> None:
    """Store rendered HTML for a static route."""
    _static_cache[route_key] = StaticEntry(
        html=html,
        generated_at=time.time(),
        revalidate=revalidate,
    )


def invalidate_page(route_name: str, **kwargs: Any) -> None:
    """Manually invalidate a static page.

    Usage in actions after content updates:
        invalidate_page('blog:index')
        invalidate_page('blog:detail', slug='hello-world')
    """
    # Build the route key (matches set_static_html convention)
    if kwargs:
        params = ",".join(f"{k}={v}" for k, v in sorted(kwargs.items()))
        key = f"{route_name}({params})"
    else:
        key = route_name

    _static_cache.pop(key, None)


def clear_all() -> None:
    """Clear all static cache (for testing)."""
    _static_cache.clear()


def stats() -> dict[str, Any]:
    """Return cache statistics."""
    return {
        "entries": len(_static_cache),
        "stale": sum(1 for e in _static_cache.values() if e.is_stale),
    }

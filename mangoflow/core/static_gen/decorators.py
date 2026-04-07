"""@static_paths decorator for dynamic SSG routes."""

from __future__ import annotations

from typing import Callable


def static_paths(fn: Callable) -> Callable:
    """Mark a function as the static paths provider for a dynamic route.

    Usage in pages/blog/[slug].py:
        @static_paths
        def get_paths():
            return [{'slug': p.slug} for p in Post.objects.filter(published=True)]
    """
    fn._is_static_paths = True
    return fn

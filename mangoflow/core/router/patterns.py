"""Generate Django URL patterns from RouteNode objects.

Converts the scanned route tree into a list of django.urls.path() entries
using the full view factory (layouts, guards, middleware, SPA support).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from django.urls import path, URLPattern

from mangoflow.core.router.scanner import RouteNode, scan_pages
from mangoflow.core.router.naming import assign_names, get_full_name
from mangoflow.core.router.conflicts import detect_conflicts, sort_by_priority
from mangoflow.core.views import make_view


def generate_urlpatterns(
    pages_dir: Path,
    extra_urlpatterns: list[Any] | None = None,
) -> list[URLPattern | Any]:
    """Generate Django URL patterns from the pages/ directory.

    Returns a list ready to be used as urlpatterns in a URLconf module.
    """
    routes = scan_pages(pages_dir)

    if not routes:
        return list(extra_urlpatterns or [])

    # Assign names
    assign_names(routes)

    # Check for conflicts
    conflicts = detect_conflicts(routes)
    if conflicts:
        messages = "\n\n".join(c.message for c in conflicts)
        raise RuntimeError(f"Route conflicts detected:\n\n{messages}")

    # Sort by priority (static first, catch-all last)
    routes = sort_by_priority(routes)

    # Build URL patterns with real views
    patterns: list[URLPattern | Any] = []

    for route in routes:
        view = make_view(route, pages_dir)
        name = get_full_name(route)
        patterns.append(path(route.url_pattern, view, name=name))

    # Append extra patterns
    if extra_urlpatterns:
        patterns.extend(extra_urlpatterns)

    return patterns


def build_route_registry(pages_dir: Path) -> dict[str, RouteNode]:
    """Build a name -> RouteNode lookup dict. Used by mango routes command."""
    routes = scan_pages(pages_dir)
    assign_names(routes)
    return {get_full_name(r): r for r in routes}

"""Generate Django URL patterns from RouteNode objects.

Converts the scanned route tree into a list of django.urls.path() entries
with placeholder view functions. The real views are wired in Step 4/5.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from django.http import HttpResponse
from django.urls import path, URLPattern

from mangoflow.core.router.scanner import RouteNode, scan_pages
from mangoflow.core.router.naming import assign_names, get_full_name
from mangoflow.core.router.conflicts import detect_conflicts, sort_by_priority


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
        # In dev, we log warnings. In production, this should be a hard error.
        # For now, raise on conflicts.
        messages = "\n\n".join(c.message for c in conflicts)
        raise RuntimeError(f"Route conflicts detected:\n\n{messages}")

    # Sort by priority (static first, catch-all last)
    routes = sort_by_priority(routes)

    # Build URL patterns
    patterns: list[URLPattern | Any] = []

    for route in routes:
        view = _make_placeholder_view(route)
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


def _make_placeholder_view(route: RouteNode):
    """Create a simple placeholder view for a route.

    This will be replaced by the real view factory in Step 4 (layouts/guards)
    and Step 5 (template compiler).
    """

    def view(request, **kwargs):
        # For now, try to render the template directly
        from django.template.loader import render_to_string
        from django.template import TemplateDoesNotExist

        template_name = route.relative_path.replace("\\", "/")
        try:
            html = render_to_string(template_name, {"url": kwargs, "request": request}, request)
            return HttpResponse(html)
        except TemplateDoesNotExist:
            return HttpResponse(
                f"<h1>MangoFlow</h1><p>Template not found: {template_name}</p>",
                status=404,
            )

    view.__name__ = f"page_{route.route_name}"
    view.__qualname__ = f"page_{route.route_name}"
    return view

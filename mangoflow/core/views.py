"""View factory for MangoFlow pages.

Creates Django view functions for each route that handle:
1. Guard execution (cascade, short-circuit)
2. Route middleware (before phase)
3. Context building (page_context + future query compilation)
4. Template rendering with layout cascade (full) or fragment (SPA)
5. Route middleware (after phase)
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from django.http import HttpRequest, HttpResponse, Http404
from django.template import TemplateDoesNotExist

from mangoflow.core.guards import execute_guards
from mangoflow.core.route_middleware import execute_middleware_before, execute_middleware_after
from mangoflow.core.layouts import render_with_layouts, render_page_only
from mangoflow.core.router.scanner import RouteNode


def make_view(route: RouteNode, pages_dir: Path):
    """Create a Django view function for a RouteNode.

    The returned view handles the full MangoFlow request lifecycle.
    """
    template_name = route.relative_path.replace("\\", "/")
    guard_paths = route.guards
    middleware_paths = route.middlewares
    layout_paths = route.layouts

    def view(request: HttpRequest, **kwargs: Any) -> HttpResponse:
        # 1. Execute guards
        if guard_paths:
            guard_response = execute_guards(guard_paths, request, kwargs)
            if guard_response is not None:
                return guard_response

        # 2. Route middleware — before phase
        if middleware_paths:
            request = execute_middleware_before(middleware_paths, request)

        # 3. Build context
        context: dict[str, Any] = {
            "request": request,
            "url": kwargs,
        }

        # Load @page_context from co-located .py file
        from mangoflow.core.page_context import load_page_context

        page_ctx = load_page_context(route.file_path, pages_dir, request, kwargs)
        context.update(page_ctx)

        # {% query %} and {% fetch %} tags execute during template rendering
        # via the template tag nodes (query_tags.py). They inject results
        # into the template context at render time.

        # 4. Render
        try:
            is_spa = getattr(request, "is_spa_request", False)

            if is_spa or not layout_paths:
                html = render_page_only(template_name, context, request)
            else:
                html = render_with_layouts(
                    template_name, context, request, layout_paths, pages_dir
                )
        except TemplateDoesNotExist:
            raise Http404(f"Template not found: {template_name}")

        response = HttpResponse(html)

        # 5. Route middleware — after phase
        if middleware_paths:
            response = execute_middleware_after(middleware_paths, request, response)

        return response

    view.__name__ = f"page_{route.route_name}"
    view.__qualname__ = f"page_{route.route_name}"
    return view

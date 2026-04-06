"""Internal root URLconf for MangoFlow projects.

This module is set as ROOT_URLCONF by the settings generator.
It dynamically generates URL patterns from the pages/ directory
using the file-based router.
"""

from pathlib import Path

from django.conf import settings
from django.http import HttpResponse


def _build_urlpatterns():
    """Build urlpatterns from the file-based router + action endpoint."""
    from django.urls import path

    project_dir = Path(getattr(settings, "MANGOFLOW_PROJECT_DIR", "."))
    pages_dir = project_dir / "pages"
    config = getattr(settings, "MANGOFLOW_CONFIG", None)
    extra = getattr(config, "extra_urlpatterns", []) if config else []

    patterns = []

    # Action RPC endpoint — BEFORE page routes to avoid catch-all conflicts
    from mangoflow.core.actions.views import action_dispatch

    patterns.append(
        path("_mango/action/<str:action_name>", action_dispatch, name="mango_action")
    )

    # Page routes from file-based router
    if pages_dir.is_dir():
        from mangoflow.core.router.patterns import generate_urlpatterns

        try:
            page_patterns = generate_urlpatterns(pages_dir, extra_urlpatterns=extra)
            patterns.extend(page_patterns)
        except RuntimeError as e:
            import logging

            logging.getLogger("mangoflow.router").error(str(e))
            patterns.extend(_fallback_patterns(str(e)))
    else:
        patterns.extend(_fallback_patterns("No pages/ directory found."))

    return patterns


def _fallback_patterns(message: str = ""):
    """Return a single fallback route when no pages are found."""
    from django.urls import path

    def fallback(request):
        return HttpResponse(
            f"<h1>MangoFlow</h1>"
            f"<p>No routes configured. Create <code>pages/index.html</code> to get started.</p>"
            f"{'<pre>' + message + '</pre>' if message else ''}",
            content_type="text/html",
        )

    return [path("", fallback, name="fallback")]


# Django expects urlpatterns at module level
urlpatterns = _build_urlpatterns()

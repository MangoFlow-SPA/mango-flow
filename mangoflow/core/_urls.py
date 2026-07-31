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

    # Framework endpoints — BEFORE page routes
    from mangoflow.core.actions.views import action_dispatch
    from mangoflow.core.health import health_check, health_ready
    from mangoflow.core.seo.views import robots_txt

    patterns.append(path("_mango/action/<str:action_name>", action_dispatch, name="mango_action"))

    # Metrics endpoint
    from mangoflow.core.metrics.views import metrics_view
    patterns.append(path("_mango/metrics", metrics_view, name="mango_metrics"))

    # A11y component behaviors (modal, tabs, menu, combobox, toast)
    from mangoflow.core.components.assets import a11y_behaviors_js
    patterns.append(path("_mango/a11y.js", a11y_behaviors_js, name="mango_a11y_js"))

    # HMR events (dev only — the view itself 404s when DEBUG is off)
    if getattr(settings, "DEBUG", False):
        from mangoflow.core.devtools.hmr import hmr_events
        patterns.append(path("_mango/hmr", hmr_events, name="mango_hmr"))

    # Realtime SSE endpoints
    from mangoflow.core.realtime.views import live_subscribe, live_presence
    patterns.append(path("_mango/live", live_subscribe, name="mango_live"))
    patterns.append(path("_mango/presence", live_presence, name="mango_presence"))

    # JWT endpoints
    from mangoflow.core.auth.jwt.views import jwt_token, jwt_refresh, jwt_revoke, jwt_verify
    patterns.append(path("api/auth/token", jwt_token, name="jwt_token"))
    patterns.append(path("api/auth/token/refresh", jwt_refresh, name="jwt_refresh"))
    patterns.append(path("api/auth/token/revoke", jwt_revoke, name="jwt_revoke"))
    patterns.append(path("api/auth/token/verify", jwt_verify, name="jwt_verify"))

    patterns.append(path("health", health_check, name="health"))
    patterns.append(path("health/ready", health_ready, name="health_ready"))
    patterns.append(path("robots.txt", robots_txt, name="robots_txt"))

    # Sitemap
    from mangoflow.core.seo.sitemap import sitemap_xml

    patterns.append(path("sitemap.xml", sitemap_xml, name="sitemap"))

    # PWA endpoints (if enabled)
    pwa_config = getattr(config, "pwa", None) if config else None
    if pwa_config and getattr(pwa_config, "enabled", False):
        from mangoflow.core.pwa.views import manifest_json, service_worker

        patterns.append(path("manifest.json", manifest_json, name="manifest"))
        patterns.append(path("sw.js", service_worker, name="service_worker"))

    # Admin
    from django.contrib import admin

    patterns.append(path("admin/", admin.site.urls))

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

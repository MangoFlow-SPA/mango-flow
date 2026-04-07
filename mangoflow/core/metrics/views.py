"""Metrics endpoint view — Prometheus-compatible /_mango/metrics."""

from __future__ import annotations

from django.http import HttpRequest, HttpResponse


def metrics_view(request: HttpRequest) -> HttpResponse:
    """Serve Prometheus-format metrics at /_mango/metrics.

    Optional auth via Authorization header (token from settings).
    """
    from django.conf import settings
    from mangoflow.core.metrics.collector import get_registry

    config = getattr(settings, "MANGOFLOW_CONFIG", None)
    monitoring = getattr(config, "monitoring", None) if config else None

    # Optional auth check
    if monitoring and getattr(monitoring, "auth_token", ""):
        token = monitoring.auth_token
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if auth_header != f"Bearer {token}":
            return HttpResponse("Unauthorized", status=401)

    registry = get_registry()
    output = registry.to_prometheus()

    return HttpResponse(output, content_type="text/plain; version=0.0.4")

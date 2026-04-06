"""Built-in CORS middleware for MangoFlow.

Handles Cross-Origin Resource Sharing headers for API routes.
No external dependency (replaces django-cors-headers for basic usage).
"""

from __future__ import annotations

from django.conf import settings
from django.http import HttpRequest, HttpResponse


class CORSMiddleware:
    """Add CORS headers to responses for configured origins."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        # Handle preflight OPTIONS requests
        if request.method == "OPTIONS":
            response = HttpResponse()
            self._add_cors_headers(request, response)
            return response

        response = self.get_response(request)
        self._add_cors_headers(request, response)
        return response

    def _add_cors_headers(self, request: HttpRequest, response: HttpResponse) -> None:
        config = getattr(settings, "MANGOFLOW_CONFIG", None)
        if config is None:
            return

        security = getattr(config, "security", None)
        if security is None:
            return

        cors_origins = getattr(security, "cors_origins", [])
        if not cors_origins:
            return

        origin = request.META.get("HTTP_ORIGIN", "")
        if not origin:
            return

        # Check if origin is allowed
        if "*" in cors_origins or origin in cors_origins:
            response["Access-Control-Allow-Origin"] = origin
            response["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, PATCH, OPTIONS"
            response["Access-Control-Allow-Headers"] = (
                "Content-Type, Authorization, X-CSRFToken, X-MangoFlow-SPA, X-MangoFlow-Action"
            )
            response["Access-Control-Allow-Credentials"] = "true"
            response["Access-Control-Max-Age"] = "86400"

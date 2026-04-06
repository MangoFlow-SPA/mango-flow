"""SPA Middleware for MangoFlow.

Detects the X-MangoFlow-SPA header and sets request.is_spa_request.
This flag is used by the view factory to decide whether to render
with layouts (full page) or without (SPA fragment).
"""

from __future__ import annotations

from django.http import HttpRequest, HttpResponse


class SPAMiddleware:
    """Django middleware that detects SPA navigation requests."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        # Set the SPA flag on the request
        request.is_spa_request = request.headers.get("X-MangoFlow-SPA") == "true"

        response = self.get_response(request)

        # Add SPA-related headers to the response
        if request.is_spa_request:
            response["X-MangoFlow-SPA"] = "true"

        return response

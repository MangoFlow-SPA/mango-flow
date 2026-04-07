"""Request logging middleware.

Logs HTTP method, path, status code, duration, and query count for each request.
Format adapts to config.logging.format (rich/json/plain).
"""

from __future__ import annotations

import logging
import time

from django.db import connection
from django.http import HttpRequest, HttpResponse

logger = logging.getLogger("mangoflow.requests")


class RequestLoggingMiddleware:
    """Middleware that logs each request with timing and query count."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        # Skip framework internal endpoints
        if request.path.startswith("/_mango/") or request.path == "/health":
            return self.get_response(request)

        start = time.monotonic()
        initial_queries = len(connection.queries) if hasattr(connection, "queries") else 0

        response = self.get_response(request)

        duration_ms = (time.monotonic() - start) * 1000
        query_count = (len(connection.queries) - initial_queries) if hasattr(connection, "queries") else 0

        logger.info(
            "%s %s -> %d (%.1fms, %d queries)",
            request.method,
            request.path,
            response.status_code,
            duration_ms,
            query_count,
            extra={
                "method": request.method,
                "path": request.path,
                "status": response.status_code,
                "duration_ms": duration_ms,
                "queries": query_count,
            },
        )

        # Add timing headers
        response["X-MangoFlow-Duration"] = f"{duration_ms:.1f}"
        response["X-MangoFlow-Queries"] = str(query_count)

        return response

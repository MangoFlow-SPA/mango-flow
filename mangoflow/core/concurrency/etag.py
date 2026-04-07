"""Automatic ETag middleware for API routes.

Generates ETag from response content hash, returns 304 Not Modified
when If-None-Match matches.
"""

from __future__ import annotations

import hashlib

from django.http import HttpRequest, HttpResponse


class ETagMiddleware:
    """Add ETag headers to API responses and handle If-None-Match."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        response = self.get_response(request)

        # Only apply to API/JSON responses
        content_type = response.get("Content-Type", "")
        if "json" not in content_type:
            return response

        # Skip non-2xx
        if not (200 <= response.status_code < 300):
            return response

        # Compute ETag from content
        if hasattr(response, "content"):
            etag = '"' + hashlib.md5(response.content).hexdigest() + '"'
            response["ETag"] = etag

            # Check If-None-Match
            if_none_match = request.META.get("HTTP_IF_NONE_MATCH", "")
            if if_none_match == etag:
                # Not modified — return 304 with no body
                response.status_code = 304
                response.content = b""

        return response

"""Timezone detection middleware.

Reads the timezone from a cookie set by the client (via JS Intl API)
and activates it for the duration of the request.
"""

from __future__ import annotations

from django.http import HttpRequest, HttpResponse
from django.utils import timezone


class TimezoneMiddleware:
    """Activates the user's timezone from a cookie if present."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        tz_name = request.COOKIES.get("mango_tz", "")

        if tz_name:
            try:
                # Validate the timezone name
                from zoneinfo import ZoneInfo

                ZoneInfo(tz_name)
                timezone.activate(tz_name)
            except Exception:
                pass

        response = self.get_response(request)
        return response

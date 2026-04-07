"""API response helpers with content negotiation."""

from __future__ import annotations

import json
from typing import Any

from django.http import HttpRequest, HttpResponse, JsonResponse


def json_response(data: Any, status: int = 200) -> JsonResponse:
    """Standard JSON response with safe serialization."""
    return JsonResponse(data, status=status, safe=False)


def respond(data: Any, request: HttpRequest, formats: list[str] | None = None) -> HttpResponse:
    """Content-negotiated response based on Accept header.

    Usage:
        @api.get
        def export(request):
            return api.respond(items, request, formats=['json', 'csv'])
    """
    formats = formats or ["json"]

    accept = request.META.get("HTTP_ACCEPT", "application/json")

    # CSV format
    if "csv" in formats and "csv" in accept:
        return _csv_response(data)

    # XML format
    if "xml" in formats and "xml" in accept:
        return _xml_response(data)

    # Default: JSON
    return json_response(data)


def _csv_response(data: Any) -> HttpResponse:
    """Render data as CSV."""
    import csv
    from io import StringIO

    out = StringIO()

    if not data:
        return HttpResponse("", content_type="text/csv")

    # Convert single dict to list
    if isinstance(data, dict):
        data = [data]

    # Get headers from first item
    if isinstance(data[0], dict):
        headers = list(data[0].keys())
        writer = csv.DictWriter(out, fieldnames=headers)
        writer.writeheader()
        for row in data:
            writer.writerow(row)
    else:
        writer = csv.writer(out)
        for row in data:
            writer.writerow([row])

    return HttpResponse(out.getvalue(), content_type="text/csv")


def _xml_response(data: Any) -> HttpResponse:
    """Render data as basic XML."""
    def to_xml(obj: Any, name: str = "item") -> str:
        if isinstance(obj, dict):
            inner = "".join(to_xml(v, k) for k, v in obj.items())
            return f"<{name}>{inner}</{name}>"
        if isinstance(obj, list):
            return "".join(to_xml(item, name) for item in obj)
        return f"<{name}>{obj}</{name}>"

    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<root>'
    xml += to_xml(data)
    xml += "</root>"

    return HttpResponse(xml, content_type="application/xml")

"""SEO views — robots.txt and sitemap helpers."""

from __future__ import annotations

from django.http import HttpResponse


def robots_txt(request) -> HttpResponse:
    """Serve robots.txt."""
    lines = [
        "User-agent: *",
        "Allow: /",
        f"Sitemap: {request.scheme}://{request.get_host()}/sitemap.xml",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")

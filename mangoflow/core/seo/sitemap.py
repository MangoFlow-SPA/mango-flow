"""Auto-generated sitemap.xml from the file-based router."""

from __future__ import annotations

from pathlib import Path

from django.http import HttpResponse


def sitemap_xml(request) -> HttpResponse:
    """Generate sitemap.xml from all static routes in pages/."""
    from django.conf import settings
    from mangoflow.core.router.scanner import scan_pages
    from mangoflow.core.router.naming import assign_names

    project_dir = Path(getattr(settings, "MANGOFLOW_PROJECT_DIR", "."))
    pages_dir = project_dir / "pages"

    routes = scan_pages(pages_dir)
    assign_names(routes)

    base_url = f"{request.scheme}://{request.get_host()}"

    lines = ['<?xml version="1.0" encoding="UTF-8"?>']
    lines.append('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">')

    for route in routes:
        # Skip dynamic routes (with [param]) — they need a queryset provider
        if route.params or route.is_catch_all or route.is_api:
            continue

        url = f"{base_url}/{route.url_pattern}"
        lines.append("  <url>")
        lines.append(f"    <loc>{url}</loc>")
        lines.append("    <changefreq>weekly</changefreq>")
        lines.append("  </url>")

    lines.append("</urlset>")

    return HttpResponse("\n".join(lines), content_type="application/xml")

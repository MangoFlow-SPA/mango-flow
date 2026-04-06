"""Pagination style renderers."""

from __future__ import annotations

from typing import Any

from django.utils.html import escape


def render_pagination(page_data: dict[str, Any], style: str = "numbered", base_url: str = "?") -> str:
    """Render pagination controls as HTML.

    Styles: numbered, simple, infinite, load_more
    """
    renderers = {
        "numbered": _render_numbered,
        "simple": _render_simple,
        "infinite": _render_infinite,
        "load_more": _render_load_more,
    }
    renderer = renderers.get(style, _render_numbered)
    return renderer(page_data, base_url)


def _render_numbered(data: dict, base_url: str) -> str:
    parts = ['<nav class="mango-pagination" aria-label="Pagination">']
    if data["has_prev"]:
        parts.append(f'  <a href="{base_url}page={data["prev_page"]}" class="mango-page-prev">&laquo; Prev</a>')

    for num in data["page_range"]:
        if num == data["page"]:
            parts.append(f'  <span class="mango-page-current" aria-current="page">{num}</span>')
        else:
            parts.append(f'  <a href="{base_url}page={num}" class="mango-page-link">{num}</a>')

    if data["has_next"]:
        parts.append(f'  <a href="{base_url}page={data["next_page"]}" class="mango-page-next">Next &raquo;</a>')

    parts.append("</nav>")
    return "\n".join(parts)


def _render_simple(data: dict, base_url: str) -> str:
    parts = ['<nav class="mango-pagination mango-pagination--simple">']
    if data["has_prev"]:
        parts.append(f'  <a href="{base_url}page={data["prev_page"]}">Previous</a>')
    parts.append(f'  <span>Page {data["page"]} of {data["pages"]}</span>')
    if data["has_next"]:
        parts.append(f'  <a href="{base_url}page={data["next_page"]}">Next</a>')
    parts.append("</nav>")
    return "\n".join(parts)


def _render_infinite(data: dict, base_url: str) -> str:
    if not data["has_next"]:
        return ""
    return (
        f'<div class="mango-pagination mango-pagination--infinite" '
        f'data-mango-pagination="infinite" '
        f'data-next-url="{base_url}page={data["next_page"]}">'
        f'</div>'
    )


def _render_load_more(data: dict, base_url: str) -> str:
    if not data["has_next"]:
        return ""
    return (
        f'<div class="mango-pagination mango-pagination--load-more">'
        f'  <button data-mango-pagination="load_more" '
        f'data-next-url="{base_url}page={data["next_page"]}">'
        f'Load more</button>'
        f'</div>'
    )

"""Pagination utilities wrapping Django's Paginator."""

from __future__ import annotations

from typing import Any

from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import HttpRequest


def paginate_queryset(
    queryset: Any,
    request: HttpRequest | None,
    per_page: int = 10,
    page_param: str = "page",
) -> dict[str, Any]:
    """Paginate a queryset and return page data.

    Returns dict with:
        items: list of items on current page
        page: current page number
        pages: total page count
        total: total item count
        has_next: bool
        has_prev: bool
        next_page: int | None
        prev_page: int | None
        page_range: list of page numbers
    """
    paginator = Paginator(queryset, per_page)

    # Get page number from request
    page_num = 1
    if request:
        raw = request.GET.get(page_param, "1")
        try:
            page_num = int(raw)
        except (ValueError, TypeError):
            page_num = 1

    try:
        page = paginator.page(page_num)
    except (EmptyPage, PageNotAnInteger):
        page = paginator.page(paginator.num_pages)

    return {
        "items": list(page.object_list),
        "page": page.number,
        "pages": paginator.num_pages,
        "total": paginator.count,
        "has_next": page.has_next(),
        "has_prev": page.has_previous(),
        "next_page": page.next_page_number() if page.has_next() else None,
        "prev_page": page.previous_page_number() if page.has_previous() else None,
        "page_range": list(paginator.page_range),
    }

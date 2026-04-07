"""Standardized API pagination response.

Returns: { data: [...], meta: { page, per_page, total, pages } }
"""

from __future__ import annotations

from typing import Any


def paginate(queryset: Any, page: int = 1, per_page: int = 20) -> dict[str, Any]:
    """Paginate a queryset for an API response.

    Usage:
        @api.get
        def list_posts(request, page: int = 1):
            return api.paginate(Post.objects.all(), page=page, per_page=20)
    """
    from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
    from mangoflow.core.serialization import serialize_queryset

    paginator = Paginator(queryset, per_page)

    try:
        page_obj = paginator.page(page)
    except (EmptyPage, PageNotAnInteger):
        page_obj = paginator.page(1) if paginator.num_pages > 0 else None

    if page_obj is None:
        return {
            "data": [],
            "meta": {"page": 1, "per_page": per_page, "total": 0, "pages": 0},
        }

    # Try to serialize as model instances; fall back to raw items
    try:
        data = serialize_queryset(page_obj.object_list)
    except Exception:
        data = list(page_obj.object_list)

    return {
        "data": data,
        "meta": {
            "page": page_obj.number,
            "per_page": per_page,
            "total": paginator.count,
            "pages": paginator.num_pages,
            "has_next": page_obj.has_next(),
            "has_prev": page_obj.has_previous(),
        },
    }

"""Pagination template tags.

{% paginate queryset per_page=10 style='numbered' %}
"""

from __future__ import annotations

from django import template
from django.utils.safestring import mark_safe

register = template.Library()


class PaginateNode(template.Node):
    """{% paginate queryset per_page=10 style='numbered' %}."""

    def __init__(self, queryset_var: str, kwargs: dict[str, str]):
        self.queryset_var = queryset_var
        self.kwargs = kwargs

    def render(self, context: template.Context) -> str:
        from mangoflow.core.pagination.paginator import paginate_queryset
        from mangoflow.core.pagination.styles import render_pagination

        # Resolve queryset from context
        try:
            queryset = template.Variable(self.queryset_var).resolve(context)
        except template.VariableDoesNotExist:
            return ""

        per_page = int(self.kwargs.get("per_page", "10"))
        style = self.kwargs.get("style", "numbered")
        request = context.get("request")

        page_data = paginate_queryset(queryset, request, per_page=per_page)

        # Inject paginated items back into context (replace original variable)
        context[self.queryset_var] = page_data["items"]
        context[f"{self.queryset_var}_pagination"] = page_data

        html = render_pagination(page_data, style=style)
        return mark_safe(html)


@register.tag("paginate")
def do_paginate(parser: template.base.Parser, token: template.base.Token) -> PaginateNode:
    """Parse {% paginate queryset per_page=10 style='numbered' %}."""
    bits = token.split_contents()
    if len(bits) < 2:
        raise template.TemplateSyntaxError("{% paginate %} requires a queryset variable.")

    queryset_var = bits[1]
    kwargs: dict[str, str] = {}
    for bit in bits[2:]:
        if "=" in bit:
            key, val = bit.split("=", 1)
            kwargs[key.strip()] = val.strip("'\"")

    return PaginateNode(queryset_var, kwargs)

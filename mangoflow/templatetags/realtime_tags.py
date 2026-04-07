"""Realtime template tags: {% live_query %} and {% live_presence %}."""

from __future__ import annotations

from uuid import uuid4

from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

from mangoflow.core.compiler.parser import parse_query_args
from mangoflow.core.compiler.executor import execute_query_node

register = template.Library()


class LiveQueryNode(template.Node):
    """{% live_query 'var' from='Model' filter='...' %}...{% endlive_query %}.

    Renders initial data on the server, then registers a client-side
    SSE subscription that morphs the wrapping div on updates.
    """

    def __init__(self, variable: str, kwargs: dict, nodelist):
        self.variable = variable
        self.kwargs = kwargs
        self.nodelist = nodelist

    def render(self, context: template.Context) -> str:
        # Execute query to get initial data
        try:
            query_node = parse_query_args(self.variable, self.kwargs)
            request = context.get("request")
            url_params = context.get("url", {})
            result = execute_query_node(query_node, request, url_params, dict(context.flatten()))
            context[self.variable] = result
        except Exception:
            context[self.variable] = []

        # Render inner content with the data
        inner = self.nodelist.render(context)

        # Generate subscription ID
        sub_id = str(uuid4())[:8]
        model_label = self.kwargs.get("from", "")
        filter_expr = self.kwargs.get("filter", "")

        # Wrap with subscription marker
        return mark_safe(
            f'<div data-mango-live="{sub_id}" '
            f'data-live-model="{escape(model_label)}" '
            f'data-live-filter="{escape(filter_expr)}">'
            f'{inner}'
            f'</div>'
        )


class LivePresenceNode(template.Node):
    """{% live_presence channel='room-1' as='users' %}...{% endlive_presence %}."""

    def __init__(self, kwargs: dict, nodelist):
        self.kwargs = kwargs
        self.nodelist = nodelist

    def render(self, context: template.Context) -> str:
        from mangoflow.core.realtime.presence import get_presence, join_presence

        channel = self.kwargs.get("channel", "")
        var_name = self.kwargs.get("as", "users")

        request = context.get("request")
        if request and hasattr(request, "user") and request.user.is_authenticated:
            user_id = request.user.pk
            join_presence(channel, user_id, {
                "name": getattr(request.user, "first_name", "") or getattr(request.user, "username", ""),
            })

        users = get_presence(channel)
        context[var_name] = users

        inner = self.nodelist.render(context)

        return mark_safe(
            f'<div data-mango-presence="{escape(channel)}">{inner}</div>'
        )


def _smart_split(text: str) -> list[str]:
    """Split tag content respecting quoted strings."""
    tokens: list[str] = []
    current: list[str] = []
    in_quote: str | None = None

    for char in text:
        if char in ('"', "'") and in_quote is None:
            in_quote = char
            current.append(char)
        elif char == in_quote:
            in_quote = None
            current.append(char)
        elif char == " " and in_quote is None:
            if current:
                tokens.append("".join(current))
                current = []
        else:
            current.append(char)

    if current:
        tokens.append("".join(current))
    return tokens


@register.tag("live_query")
def do_live_query(parser, token):
    parts = _smart_split(token.contents)
    if len(parts) < 2:
        raise template.TemplateSyntaxError("{% live_query %} requires a variable name.")

    variable = parts[1].strip("'\"")
    kwargs: dict[str, str] = {}
    for part in parts[2:]:
        if "=" in part:
            key, val = part.split("=", 1)
            kwargs[key.strip()] = val.strip("'\"")

    nodelist = parser.parse(("endlive_query",))
    parser.delete_first_token()

    return LiveQueryNode(variable, kwargs, nodelist)


@register.tag("live_presence")
def do_live_presence(parser, token):
    parts = _smart_split(token.contents)
    kwargs: dict[str, str] = {}
    for part in parts[1:]:
        if "=" in part:
            key, val = part.split("=", 1)
            kwargs[key.strip()] = val.strip("'\"")

    nodelist = parser.parse(("endlive_presence",))
    parser.delete_first_token()

    return LivePresenceNode(kwargs, nodelist)

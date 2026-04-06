"""Template tags for data fetching: {% query %} and {% fetch %}.

These tags are registered as builtins — no {% load %} required.

Usage:
    {% query 'posts' from='blog.Post' filter='published=True' order='-created_at' limit=10 %}
    {% query 'post' from='blog.Post' get='slug=url.slug' %}
    {% fetch 'stats' from='dashboard.get_stats' %}
"""

from __future__ import annotations

import re
from typing import Any

from django import template
from django.utils.safestring import mark_safe

from mangoflow.core.compiler.parser import parse_query_args, parse_fetch_args
from mangoflow.core.compiler.executor import execute_query_node, execute_fetch_node

register = template.Library()


class QueryTagNode(template.Node):
    """Template node for {% query 'var' from='Model' ... %}."""

    def __init__(self, variable: str, kwargs: dict[str, str]):
        self.variable = variable
        self.kwargs = kwargs

    def render(self, context: template.Context) -> str:
        """Execute the query and inject result into context."""
        try:
            query_node = parse_query_args(self.variable, self.kwargs)
            request = context.get("request")
            url_params = context.get("url", {})

            # Check cache if cache=N is specified
            cache_ttl = query_node.cache_ttl
            cache_hit_key = None

            if cache_ttl and cache_ttl > 0:
                from mangoflow.core.cache.backend import cache_get, cache_set, cache_key

                cache_hit_key = cache_key(
                    "query", query_node.model_ref,
                    str(query_node.filters), str(query_node.ordering),
                    str(query_node.limit), str(url_params),
                )
                cached = cache_get(cache_hit_key)
                if cached is not None:
                    context[self.variable] = cached
                    return ""

            result = execute_query_node(query_node, request, url_params, dict(context.flatten()))

            # Cache the result
            if cache_ttl and cache_ttl > 0 and cache_hit_key:
                # Evaluate queryset to list before caching
                if hasattr(result, '__iter__') and hasattr(result, 'model'):
                    result = list(result)
                cache_set(cache_hit_key, result, cache_ttl, model_label=query_node.model_ref)

            context[self.variable] = result
        except Exception as e:
            from django.conf import settings

            if settings.DEBUG:
                return f'<!-- MangoFlow query error: {e} -->'
            context[self.variable] = None

        return ""


class FetchTagNode(template.Node):
    """Template node for {% fetch 'var' from='action.name' %}."""

    def __init__(self, variable: str, kwargs: dict[str, str]):
        self.variable = variable
        self.kwargs = kwargs

    def render(self, context: template.Context) -> str:
        """Execute the fetch and inject result into context."""
        try:
            fetch_node = parse_fetch_args(self.variable, self.kwargs)
            request = context.get("request")

            result = execute_fetch_node(fetch_node, request)
            context[self.variable] = result
        except Exception as e:
            from django.conf import settings

            if settings.DEBUG:
                return f'<!-- MangoFlow fetch error: {e} -->'
            context[self.variable] = None

        return ""


def _parse_tag_args(token_contents: str) -> tuple[str, dict[str, str]]:
    """Parse tag arguments: 'variable' key='value' key2='value2'.

    Returns (variable_name, {key: value, ...}).
    """
    # Split respecting quoted values
    parts = _smart_split(token_contents)

    if len(parts) < 2:
        raise template.TemplateSyntaxError(
            f"Tag requires at least a variable name: {token_contents}"
        )

    # First part is the tag name (query/fetch), skip it
    tag_name = parts[0]

    # Second part is the variable name (possibly quoted)
    variable = parts[1].strip("'\"")

    # Remaining parts are key=value pairs
    kwargs: dict[str, str] = {}
    for part in parts[2:]:
        if "=" not in part:
            raise template.TemplateSyntaxError(
                f"Invalid argument '{part}' in {{% {tag_name} %}}. Expected key='value'."
            )
        key, value = part.split("=", 1)
        kwargs[key.strip()] = value.strip("'\"")

    return variable, kwargs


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


@register.tag("query")
def do_query(parser: template.base.Parser, token: template.base.Token) -> QueryTagNode:
    """Parse {% query 'variable' from='Model' ... %}."""
    variable, kwargs = _parse_tag_args(token.contents)
    return QueryTagNode(variable, kwargs)


@register.tag("fetch")
def do_fetch(parser: template.base.Parser, token: template.base.Token) -> FetchTagNode:
    """Parse {% fetch 'variable' from='action.name' %}."""
    variable, kwargs = _parse_tag_args(token.contents)
    return FetchTagNode(variable, kwargs)

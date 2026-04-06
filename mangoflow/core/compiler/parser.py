"""Parse {% query %} and {% fetch %} tag arguments into AST nodes.

This module handles the parsing of tag arguments from the template tag
invocation into structured QueryNode / FetchNode objects.
"""

from __future__ import annotations

import re
from typing import Any

from mangoflow.core.compiler.query_node import QueryNode, FetchNode
from mangoflow.core.compiler.expression import (
    parse_filter,
    parse_annotate,
    parse_order,
)


def parse_query_args(variable: str, kwargs: dict[str, str]) -> QueryNode:
    """Parse {% query %} keyword arguments into a QueryNode.

    Args:
        variable: The target variable name (first positional arg)
        kwargs: Dict of keyword arguments from the tag
            Required: from (model reference)
            Optional: filter, get, annotate, order, limit,
                      select_related, prefetch_related, auto_relations, cache
    """
    model_ref = kwargs.get("from", "")
    if not model_ref:
        raise ValueError(
            f"{{% query '{variable}' %}} is missing the 'from' argument.\n"
            f"  Usage: {{% query '{variable}' from='app.Model' %}}"
        )

    node = QueryNode(variable=variable, model_ref=model_ref)

    # Parse filter= or get=
    if "get" in kwargs:
        node.get_filters = parse_filter(kwargs["get"])
        node.is_get = True
    if "filter" in kwargs:
        node.filters = parse_filter(kwargs["filter"])

    # Annotations
    if "annotate" in kwargs:
        node.annotations = parse_annotate(kwargs["annotate"])

    # Ordering
    if "order" in kwargs:
        node.ordering = parse_order(kwargs["order"])

    # Limit
    if "limit" in kwargs:
        try:
            node.limit = int(kwargs["limit"])
        except ValueError:
            raise ValueError(
                f"{{% query '{variable}' %}}: 'limit' must be an integer, got '{kwargs['limit']}'"
            )

    # Relations
    if "select_related" in kwargs:
        node.select_related = [r.strip() for r in kwargs["select_related"].split(",")]
    if "prefetch_related" in kwargs:
        node.prefetch_related = [r.strip() for r in kwargs["prefetch_related"].split(",")]
    if "auto_relations" in kwargs:
        node.auto_relations = kwargs["auto_relations"].lower() not in ("false", "0", "no")

    # Cache
    if "cache" in kwargs:
        try:
            node.cache_ttl = int(kwargs["cache"])
        except ValueError:
            raise ValueError(
                f"{{% query '{variable}' %}}: 'cache' must be an integer (seconds), "
                f"got '{kwargs['cache']}'"
            )
    if "cache_key" in kwargs:
        node.cache_key = kwargs["cache_key"]

    return node


def parse_fetch_args(variable: str, kwargs: dict[str, str]) -> FetchNode:
    """Parse {% fetch %} keyword arguments into a FetchNode.

    Args:
        variable: The target variable name
        kwargs: Must contain 'from' (action reference)
    """
    action_ref = kwargs.get("from", "")
    if not action_ref:
        raise ValueError(
            f"{{% fetch '{variable}' %}} is missing the 'from' argument.\n"
            f"  Usage: {{% fetch '{variable}' from='module.function' %}}"
        )

    return FetchNode(variable=variable, action_ref=action_ref)

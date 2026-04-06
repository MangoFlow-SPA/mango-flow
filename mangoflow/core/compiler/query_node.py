"""QueryNode — the AST representation of a {% query %} tag.

Each {% query %} in a template is parsed into a QueryNode which
holds all the information needed to generate an ORM query.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from mangoflow.core.compiler.expression import (
    FilterCondition,
    Annotation,
    OrderSpec,
)


@dataclass
class QueryNode:
    """Parsed representation of a {% query %} tag."""

    # Target variable name in template context
    variable: str  # e.g., "posts"

    # Model reference
    model_ref: str  # e.g., "blog.Post"

    # Query parameters
    filters: list[FilterCondition] = field(default_factory=list)
    annotations: list[Annotation] = field(default_factory=list)
    ordering: list[OrderSpec] = field(default_factory=list)
    limit: int | None = None

    # Single object fetch (get= instead of filter=)
    get_filters: list[FilterCondition] = field(default_factory=list)
    is_get: bool = False  # True if using get= (returns single object)

    # Relations
    select_related: list[str] = field(default_factory=list)
    prefetch_related: list[str] = field(default_factory=list)
    auto_relations: bool = True  # Whether to auto-detect relations

    # Cache
    cache_ttl: int | None = None  # Cache duration in seconds
    cache_key: str = ""  # Custom cache key template


@dataclass
class FetchNode:
    """Parsed representation of a {% fetch %} tag."""

    # Target variable name in template context
    variable: str  # e.g., "stats"

    # Action/function reference
    action_ref: str  # e.g., "dashboard.get_stats"

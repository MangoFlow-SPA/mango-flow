"""Expression parser for {% query %} tag attributes.

Parses the mini-language used in filter=, annotate=, order=, get= attributes.

Grammar:
  filter_expr   := condition (',' condition)*
  condition     := field_lookup '=' value
  field_lookup  := field_name ('__' lookup)?
  value         := literal | url_ref | request_ref | context_ref
  literal       := string | number | boolean | 'None'
  url_ref       := 'url.' identifier
  request_ref   := 'request.' dotted_path
  context_ref   := identifier

  annotate_expr := annotation (',' annotation)*
  annotation    := identifier '=' func '(' field_ref ')'

  order_expr    := field (',' field)*
  field         := '-'? field_name
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ValueType(Enum):
    LITERAL = "literal"
    URL_REF = "url_ref"  # url.slug, url.id
    REQUEST_REF = "request_ref"  # request.user, request.user.id
    CONTEXT_REF = "context_ref"  # variable from earlier {% query %}


@dataclass
class FilterValue:
    """A parsed value in a filter expression."""
    raw: str
    type: ValueType
    resolved_path: str = ""  # e.g., "slug" for url.slug, "user" for request.user

    @property
    def python_literal(self) -> Any:
        """Convert string literal to Python value."""
        if self.type != ValueType.LITERAL:
            return self.raw
        return _parse_literal(self.raw)


@dataclass
class FilterCondition:
    """A single filter condition: field__lookup = value."""
    field: str  # e.g., "published", "title__icontains", "author__name"
    lookup: str  # e.g., "exact", "icontains", "gte"
    value: FilterValue

    @property
    def orm_key(self) -> str:
        """The Django ORM keyword argument key."""
        if self.lookup and self.lookup != "exact":
            return f"{self.field}__{self.lookup}"
        return self.field


@dataclass
class Annotation:
    """A parsed annotation: name = Func(field)."""
    name: str  # Target variable name
    func: str  # Aggregation function: Count, Sum, Avg, Min, Max, F
    field: str  # Source field


@dataclass
class OrderSpec:
    """A parsed ordering field."""
    field: str
    descending: bool = False

    @property
    def orm_value(self) -> str:
        return f"-{self.field}" if self.descending else self.field


def parse_filter(expr: str) -> list[FilterCondition]:
    """Parse a filter= expression into a list of FilterConditions.

    Examples:
        'published=True' -> [FilterCondition(field='published', lookup='exact', value=True)]
        'title__icontains=search,published=True' -> [...]
        'author=request.user' -> [FilterCondition(..., value=ValueType.REQUEST_REF)]
        'slug=url.slug' -> [FilterCondition(..., value=ValueType.URL_REF)]
    """
    if not expr or not expr.strip():
        return []

    conditions: list[FilterCondition] = []
    parts = _split_respecting_quotes(expr)

    for part in parts:
        part = part.strip()
        if not part:
            continue

        if "=" not in part:
            raise ValueError(f"Invalid filter condition (missing '='): '{part}'")

        # Split on first '=' only
        key, value_str = part.split("=", 1)
        key = key.strip()
        value_str = value_str.strip()

        # Parse field and lookup
        field_name, lookup = _split_field_lookup(key)

        # Parse value
        value = _parse_value(value_str)

        conditions.append(FilterCondition(field=field_name, lookup=lookup, value=value))

    return conditions


def parse_annotate(expr: str) -> list[Annotation]:
    """Parse an annotate= expression.

    Example: 'like_count=Count(likes),avg_score=Avg(score)'
    """
    if not expr or not expr.strip():
        return []

    annotations: list[Annotation] = []
    # Match pattern: name=Func(field) or name=Func(field1,field2)
    pattern = re.compile(r"(\w+)\s*=\s*(\w+)\(([^)]+)\)")

    for match in pattern.finditer(expr):
        name = match.group(1)
        func = match.group(2)
        field_expr = match.group(3).strip()
        annotations.append(Annotation(name=name, func=func, field=field_expr))

    return annotations


def parse_order(expr: str) -> list[OrderSpec]:
    """Parse an order= expression.

    Example: '-created_at,title' -> [OrderSpec('created_at', desc=True), OrderSpec('title')]
    """
    if not expr or not expr.strip():
        return []

    specs: list[OrderSpec] = []
    for part in expr.split(","):
        part = part.strip()
        if not part:
            continue
        if part.startswith("-"):
            specs.append(OrderSpec(field=part[1:], descending=True))
        else:
            specs.append(OrderSpec(field=part, descending=False))

    return specs


def _split_respecting_quotes(expr: str) -> list[str]:
    """Split on commas, but respect quoted strings."""
    parts: list[str] = []
    current: list[str] = []
    in_quote: str | None = None

    for char in expr:
        if char in ('"', "'") and in_quote is None:
            in_quote = char
            current.append(char)
        elif char == in_quote:
            in_quote = None
            current.append(char)
        elif char == "," and in_quote is None:
            parts.append("".join(current))
            current = []
        else:
            current.append(char)

    if current:
        parts.append("".join(current))

    return parts


def _split_field_lookup(key: str) -> tuple[str, str]:
    """Split 'field__lookup' into (field, lookup). Default lookup is 'exact'."""
    # Known Django lookups
    lookups = {
        "exact", "iexact", "contains", "icontains", "gt", "gte", "lt", "lte",
        "in", "startswith", "istartswith", "endswith", "iendswith", "range",
        "isnull", "date", "year", "month", "day", "regex", "iregex",
    }

    if "__" not in key:
        return key, "exact"

    # Try to find a lookup suffix
    parts = key.rsplit("__", 1)
    if len(parts) == 2 and parts[1] in lookups:
        return parts[0], parts[1]

    # No recognized lookup — the whole thing is a field path (e.g., author__name)
    return key, "exact"


def _parse_value(value_str: str) -> FilterValue:
    """Parse a value string into a FilterValue."""
    # URL reference: url.slug, url.id
    if value_str.startswith("url."):
        path = value_str[4:]
        return FilterValue(raw=value_str, type=ValueType.URL_REF, resolved_path=path)

    # Request reference: request.user, request.user.id
    if value_str.startswith("request."):
        path = value_str[8:]
        return FilterValue(raw=value_str, type=ValueType.REQUEST_REF, resolved_path=path)

    # Quoted string literal
    if (value_str.startswith("'") and value_str.endswith("'")) or \
       (value_str.startswith('"') and value_str.endswith('"')):
        inner = value_str[1:-1]
        return FilterValue(raw=inner, type=ValueType.LITERAL)

    # Boolean / None
    if value_str in ("True", "False", "None"):
        return FilterValue(raw=value_str, type=ValueType.LITERAL)

    # Number
    if re.match(r"^-?\d+(\.\d+)?$", value_str):
        return FilterValue(raw=value_str, type=ValueType.LITERAL)

    # Otherwise: context variable reference
    return FilterValue(raw=value_str, type=ValueType.CONTEXT_REF, resolved_path=value_str)


def _parse_literal(raw: str) -> Any:
    """Convert a raw literal string to a Python value."""
    if raw == "True":
        return True
    if raw == "False":
        return False
    if raw == "None":
        return None
    try:
        return int(raw)
    except ValueError:
        pass
    try:
        return float(raw)
    except ValueError:
        pass
    return raw

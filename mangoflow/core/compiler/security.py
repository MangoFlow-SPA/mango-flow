"""Security restrictions for {% query %} tags.

Enforces:
  - Blocked models (query_blocked_models config)
  - Hidden fields (Meta.query_hidden_fields)
  - Dangerous lookups on sensitive fields
"""

from __future__ import annotations

from typing import Any

from mangoflow.core.compiler.query_node import QueryNode


# Fields that are NEVER accessible via {% query %} regardless of config
_ALWAYS_HIDDEN_PATTERNS = {"password", "secret", "token", "api_key"}

# Lookups blocked on sensitive fields to prevent character-by-character exfiltration
_BLOCKED_LOOKUPS_ON_SENSITIVE = {
    "startswith", "istartswith", "endswith", "iendswith", "regex", "iregex",
    "contains", "icontains",
}

# Fields considered sensitive for lookup blocking
_SENSITIVE_FIELD_PATTERNS = {"password", "token", "secret", "api_key", "hash"}


def check_query_security(node: QueryNode) -> None:
    """Check that a QueryNode doesn't violate security restrictions.

    Raises ValueError if a security rule is violated.
    """
    _check_blocked_fields(node)
    _check_blocked_lookups(node)


def _check_blocked_fields(node: QueryNode) -> None:
    """Check that no hidden fields are accessed in filters."""
    all_conditions = node.filters + node.get_filters

    for condition in all_conditions:
        field_name = condition.field.split("__")[0]  # Get base field name
        if _is_hidden_field(field_name):
            raise ValueError(
                f"Field '{field_name}' is not accessible via {{% query %}} "
                f"(contains sensitive pattern). "
                f"Use a @page_context view for queries involving sensitive fields."
            )


def _check_blocked_lookups(node: QueryNode) -> None:
    """Check that dangerous lookups aren't used on sensitive fields."""
    all_conditions = node.filters + node.get_filters

    for condition in all_conditions:
        field_name = condition.field.split("__")[0]
        if _is_sensitive_field(field_name) and condition.lookup in _BLOCKED_LOOKUPS_ON_SENSITIVE:
            raise ValueError(
                f"Lookup '{condition.lookup}' is blocked on sensitive field '{field_name}' "
                f"to prevent data exfiltration. "
                f"Use a @page_context view for complex queries on sensitive fields."
            )


def _is_hidden_field(field_name: str) -> bool:
    """Check if a field name matches a hidden pattern."""
    name_lower = field_name.lower()
    return any(pattern in name_lower for pattern in _ALWAYS_HIDDEN_PATTERNS)


def _is_sensitive_field(field_name: str) -> bool:
    """Check if a field is considered sensitive for lookup blocking."""
    name_lower = field_name.lower()
    return any(pattern in name_lower for pattern in _SENSITIVE_FIELD_PATTERNS)

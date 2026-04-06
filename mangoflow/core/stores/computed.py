"""Computed Patterns for MangoFlow stores.

Declarative computed properties. Each returns a ComputedDescriptor
serialized to JSON. The client evaluates them using the micro-DSL translator.

Usage:
    @store
    class CartStore:
        items: list[dict] = []
        total = computed.sum('items', 'price * quantity')
        count = computed.count('items')
        is_empty = computed.expr('len(items) == 0')
"""

from __future__ import annotations

from dataclasses import dataclass, field as dc_field
from typing import Any


@dataclass
class ComputedDescriptor:
    """Declarative description of a computed property."""
    op: str
    source_field: str = ""  # Source list/dict field
    expression: str = ""  # DSL expression
    kwargs: dict[str, Any] = dc_field(default_factory=dict)
    property_name: str = ""  # Set by @store decorator


class _ComputedNamespace:
    """Namespace for computed pattern constructors."""

    @staticmethod
    def sum(list_field: str, expr: str = "") -> ComputedDescriptor:
        """Sum values in a list. Can use a field name or expression."""
        return ComputedDescriptor(op="sum", source_field=list_field, expression=expr)

    @staticmethod
    def count(list_field: str) -> ComputedDescriptor:
        """Count elements in a list."""
        return ComputedDescriptor(op="count", source_field=list_field)

    @staticmethod
    def count_where(list_field: str, condition: str) -> ComputedDescriptor:
        """Count elements matching a condition."""
        return ComputedDescriptor(op="count_where", source_field=list_field, expression=condition)

    @staticmethod
    def min(list_field: str, by: str) -> ComputedDescriptor:
        """Minimum value of a field in a list."""
        return ComputedDescriptor(op="min", source_field=list_field, expression=by)

    @staticmethod
    def max(list_field: str, by: str) -> ComputedDescriptor:
        """Maximum value of a field in a list."""
        return ComputedDescriptor(op="max", source_field=list_field, expression=by)

    @staticmethod
    def any(list_field: str, condition: str) -> ComputedDescriptor:
        """True if any element matches the condition."""
        return ComputedDescriptor(op="any", source_field=list_field, expression=condition)

    @staticmethod
    def all(list_field: str, condition: str) -> ComputedDescriptor:
        """True if all elements match the condition."""
        return ComputedDescriptor(op="all", source_field=list_field, expression=condition)

    @staticmethod
    def expr(expression: str) -> ComputedDescriptor:
        """Arbitrary DSL expression."""
        return ComputedDescriptor(op="expr", expression=expression)

    @staticmethod
    def format(template: str) -> ComputedDescriptor:
        """String format template using store fields."""
        return ComputedDescriptor(op="format", expression=template)


computed = _ComputedNamespace()

"""Mutation Patterns for MangoFlow stores.

Pre-built declarative mutation operations. Each returns a MutationDescriptor
that is serialized to JSON for the client. The client has native JS
implementations of each operation — no transpilation.

Usage:
    @store
    class CartStore:
        items: list[dict] = []
        remove_item = mutations.filter_out('items', by='product_id')
        clear = mutations.reset('items')
"""

from __future__ import annotations

from dataclasses import dataclass, field as dc_field
from typing import Any


@dataclass
class MutationDescriptor:
    """Declarative description of a mutation operation."""
    op: str
    target_field: str = ""
    kwargs: dict[str, Any] = dc_field(default_factory=dict)
    method_name: str = ""  # Set by @store decorator


class _MutationsNamespace:
    """Namespace for mutation pattern constructors."""

    @staticmethod
    def set(field_name: str) -> MutationDescriptor:
        """Assign a value to a field. Usage: set_name = mutations.set('name')"""
        return MutationDescriptor(op="set", target_field=field_name)

    @staticmethod
    def reset(field_name: str) -> MutationDescriptor:
        """Reset a field to its default value."""
        return MutationDescriptor(op="reset", target_field=field_name)

    @staticmethod
    def toggle(field_name: str) -> MutationDescriptor:
        """Invert a boolean field."""
        return MutationDescriptor(op="toggle", target_field=field_name)

    @staticmethod
    def increment(field_name: str, by: int = 1) -> MutationDescriptor:
        """Increment a numeric field."""
        return MutationDescriptor(op="increment", target_field=field_name, kwargs={"by": by})

    @staticmethod
    def decrement(field_name: str, by: int = 1) -> MutationDescriptor:
        """Decrement a numeric field."""
        return MutationDescriptor(op="decrement", target_field=field_name, kwargs={"by": by})

    @staticmethod
    def append(field_name: str) -> MutationDescriptor:
        """Append an element to a list field."""
        return MutationDescriptor(op="append", target_field=field_name)

    @staticmethod
    def prepend(field_name: str) -> MutationDescriptor:
        """Prepend an element to a list field."""
        return MutationDescriptor(op="prepend", target_field=field_name)

    @staticmethod
    def filter_out(field_name: str, by: str = "id") -> MutationDescriptor:
        """Remove elements from a list by key match."""
        return MutationDescriptor(op="filter_out", target_field=field_name, kwargs={"by": by})

    @staticmethod
    def update_where(field_name: str, match: str = "id", set: str = "") -> MutationDescriptor:
        """Update an element in a list that matches a key."""
        return MutationDescriptor(op="update_where", target_field=field_name, kwargs={"match": match, "set": set})

    @staticmethod
    def sort(field_name: str, by: str = "", desc: bool = False) -> MutationDescriptor:
        """Sort a list field."""
        return MutationDescriptor(op="sort", target_field=field_name, kwargs={"by": by, "desc": desc})

    @staticmethod
    def clear_all() -> MutationDescriptor:
        """Reset all fields to defaults."""
        return MutationDescriptor(op="clear_all")

    @staticmethod
    def merge(field_name: str) -> MutationDescriptor:
        """Merge a dict into a dict field."""
        return MutationDescriptor(op="merge", target_field=field_name)


mutations = _MutationsNamespace()

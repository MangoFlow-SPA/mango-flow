"""@store and @persist decorators.

Introspect a class to extract state fields, mutation descriptors,
and computed descriptors. Store the metadata for registry/serialization.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any, get_type_hints

from mangoflow.core.stores.mutations import MutationDescriptor
from mangoflow.core.stores.computed import ComputedDescriptor


@dataclass
class StoreMeta:
    """Metadata extracted from a @store-decorated class."""
    name: str  # snake_case name derived from class
    state_fields: dict[str, Any]  # field_name -> default value
    mutations: list[MutationDescriptor]
    computeds: list[ComputedDescriptor]
    persist: bool = False
    server: bool = False
    channel: str = ""
    version: int = 0  # Hash of schema for migration detection


def store(cls: type | None = None, *, server: bool = False, channel: str = "") -> type:
    """Decorator to register a class as a MangoFlow store.

    Usage:
        @store
        class CartStore:
            items: list[dict] = []
            total = computed.sum('items', 'price * quantity')
            remove = mutations.filter_out('items', by='product_id')
    """
    def decorator(cls: type) -> type:
        name = _class_to_store_name(cls.__name__)

        # Extract state fields (typed class attributes with defaults)
        state_fields: dict[str, Any] = {}
        mutation_list: list[MutationDescriptor] = []
        computed_list: list[ComputedDescriptor] = []

        # Get type hints for the class
        hints = {}
        try:
            hints = get_type_hints(cls)
        except Exception:
            pass

        for attr_name in list(vars(cls)):
            if attr_name.startswith("_"):
                continue

            value = getattr(cls, attr_name)

            if isinstance(value, MutationDescriptor):
                value.method_name = attr_name
                mutation_list.append(value)
            elif isinstance(value, ComputedDescriptor):
                value.property_name = attr_name
                computed_list.append(value)
            elif attr_name in hints and not callable(value):
                state_fields[attr_name] = value
            elif not callable(value) and attr_name in hints:
                state_fields[attr_name] = value

        # Also check for typed fields without values (use type default)
        for field_name, field_type in hints.items():
            if field_name.startswith("_"):
                continue
            if field_name not in state_fields and field_name not in [m.method_name for m in mutation_list] and field_name not in [c.property_name for c in computed_list]:
                state_fields[field_name] = _default_for_type(field_type)

        # Compute schema version hash
        schema_str = str(sorted(state_fields.keys())) + str(sorted(hints.keys()))
        version = int(hashlib.md5(schema_str.encode()).hexdigest()[:8], 16)

        # Check for @persist
        persist = getattr(cls, "_store_persist", False)

        meta = StoreMeta(
            name=name,
            state_fields=state_fields,
            mutations=mutation_list,
            computeds=computed_list,
            persist=persist,
            server=server,
            channel=channel,
            version=version,
        )

        cls._is_store = True
        cls._store_meta = meta

        return cls

    if cls is not None:
        return decorator(cls)
    return decorator


def persist(cls: type) -> type:
    """Mark a store for localStorage persistence.

    Usage:
        @store
        @persist
        class CartStore:
            items: list[dict] = []
    """
    cls._store_persist = True
    # If @store was already applied, update its meta
    if hasattr(cls, "_store_meta"):
        cls._store_meta.persist = True
    return cls


def _class_to_store_name(class_name: str) -> str:
    """Convert CamelCase class name to snake_case store name.

    CartStore -> cart
    OnlineUsersStore -> online_users
    AuthStore -> auth
    """
    import re

    # Remove 'Store' suffix
    name = class_name
    if name.endswith("Store"):
        name = name[:-5]

    # CamelCase to snake_case
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    name = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    return name.lower()


def _default_for_type(type_hint: Any) -> Any:
    """Get a default value for a type hint."""
    origin = getattr(type_hint, "__origin__", None)
    if origin is list:
        return []
    if origin is dict:
        return {}
    if type_hint is str:
        return ""
    if type_hint is int:
        return 0
    if type_hint is float:
        return 0.0
    if type_hint is bool:
        return False
    return None

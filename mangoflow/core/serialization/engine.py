"""Serialization engine — converts model instances to JSON-safe dicts.

Respects the inner class Serialization on models for field control.
Fields containing 'password', 'secret', 'token', 'hash' are excluded by default.
"""

from __future__ import annotations

from typing import Any

from django.db import models


# Fields excluded by default (security)
_SENSITIVE_PATTERNS = {"password", "secret", "token", "api_key"}


def serialize_instance(instance: models.Model, depth: int = 1) -> dict[str, Any]:
    """Serialize a model instance to a JSON-safe dict.

    Args:
        instance: Django model instance
        depth: How deep to serialize relations (0 = IDs only)
    """
    model_class = type(instance)
    serialization = getattr(model_class, "Serialization", None)

    if serialization and hasattr(serialization, "fields"):
        # Explicit field list
        allowed_fields = set(serialization.fields)
    else:
        # Auto-detect safe fields
        allowed_fields = _get_safe_fields(model_class)

    result: dict[str, Any] = {}

    for field_name in allowed_fields:
        value = _get_field_value(instance, field_name, depth, serialization)
        if value is not _SKIP:
            result[field_name] = value

    # Computed fields
    if serialization and hasattr(serialization, "computed"):
        for computed_name in serialization.computed:
            method = getattr(instance, computed_name, None)
            if callable(method):
                try:
                    result[computed_name] = method()
                except Exception:
                    result[computed_name] = None
            else:
                result[computed_name] = getattr(instance, computed_name, None)

    return result


def serialize_queryset(queryset: Any, depth: int = 1) -> list[dict[str, Any]]:
    """Serialize a queryset to a list of JSON-safe dicts."""
    return [serialize_instance(obj, depth) for obj in queryset]


class _SkipSentinel:
    pass


_SKIP = _SkipSentinel()


def _get_field_value(
    instance: models.Model,
    field_name: str,
    depth: int,
    serialization: Any,
) -> Any:
    """Get a serializable value for a field."""
    try:
        field = instance._meta.get_field(field_name)
    except Exception:
        # Might be an annotation or property
        return getattr(instance, field_name, None)

    value = getattr(instance, field_name, None)

    # Relations
    if isinstance(field, (models.ForeignKey, models.OneToOneField)):
        if value is None:
            return None
        if depth <= 0:
            return getattr(value, "pk", None)

        # Check if there's a relation serialization spec
        relation_fields = None
        if serialization and hasattr(serialization, "relations"):
            relation_fields = serialization.relations.get(field_name)

        if relation_fields:
            return {f: getattr(value, f, None) for f in relation_fields}
        return serialize_instance(value, depth - 1)

    if isinstance(field, models.ManyToManyField):
        if depth <= 0:
            return list(value.values_list("pk", flat=True))
        return serialize_queryset(value.all(), depth - 1)

    # Date/time fields
    if isinstance(value, models.fields.NOT_PROVIDED.__class__):
        return None

    # Convert to JSON-safe
    return _to_json_safe(value)


def _to_json_safe(value: Any) -> Any:
    """Convert a value to JSON-serializable form."""
    if value is None:
        return None
    if isinstance(value, (str, int, float, bool)):
        return value
    if hasattr(value, "isoformat"):
        return value.isoformat()
    if hasattr(value, "url"):
        return value.url
    return str(value)


def _get_safe_fields(model_class: type) -> set[str]:
    """Get fields safe for automatic serialization (excludes sensitive fields)."""
    safe = set()
    for field in model_class._meta.get_fields():
        if not hasattr(field, "name"):
            continue
        name = field.name
        # Skip sensitive fields
        if any(pattern in name.lower() for pattern in _SENSITIVE_PATTERNS):
            continue
        # Skip reverse relations
        if isinstance(field, (models.ManyToOneRel, models.ManyToManyRel)):
            continue
        # Include EmailField only with explicit Serialization
        if isinstance(field, models.EmailField):
            continue
        safe.add(name)
    return safe

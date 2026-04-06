"""Serialize store definitions to JSON for client-side initialization."""

from __future__ import annotations

from typing import Any

from mangoflow.core.stores.decorator import StoreMeta


def serialize_store_def(meta: StoreMeta) -> dict[str, Any]:
    """Serialize a StoreMeta into a JSON-compatible dict for the client."""
    return {
        "name": meta.name,
        "state": {k: _serialize_value(v) for k, v in meta.state_fields.items()},
        "mutations": [
            {
                "name": m.method_name,
                "op": m.op,
                "field": m.target_field,
                **m.kwargs,
            }
            for m in meta.mutations
        ],
        "computeds": [
            {
                "name": c.property_name,
                "op": c.op,
                "field": c.source_field,
                "expression": c.expression,
                **c.kwargs,
            }
            for c in meta.computeds
        ],
        "persist": meta.persist,
        "version": meta.version,
    }


def serialize_all_stores(store_metas: dict[str, StoreMeta]) -> dict[str, Any]:
    """Serialize all stores for embedding in the HTML page."""
    return {name: serialize_store_def(meta) for name, meta in store_metas.items()}


def serialize_store_state(store_metas: dict[str, StoreMeta]) -> dict[str, Any]:
    """Serialize initial state of all stores."""
    return {
        name: {k: _serialize_value(v) for k, v in meta.state_fields.items()}
        for name, meta in store_metas.items()
    }


def _serialize_value(value: Any) -> Any:
    """Ensure a value is JSON-serializable."""
    if isinstance(value, (str, int, float, bool, type(None))):
        return value
    if isinstance(value, (list, tuple)):
        return [_serialize_value(v) for v in value]
    if isinstance(value, dict):
        return {k: _serialize_value(v) for k, v in value.items()}
    return str(value)

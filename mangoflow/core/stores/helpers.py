"""Store helper functions for use in server actions."""

from __future__ import annotations

from typing import Any

from mangoflow.core.stores.mutations import MutationDescriptor


def store_update(store_name: str, mutation_or_state: Any = None, **state: Any) -> dict:
    """Create a store update dict for inclusion in action responses.

    Usage in actions:
        return store_update('cart', mutations.append('items', new_item))
        return store_update('cart', items=[...])
        return store_update('cart', count=5)
    """
    if isinstance(mutation_or_state, MutationDescriptor):
        delta = {
            "_mutation": {
                "op": mutation_or_state.op,
                "field": mutation_or_state.target_field,
                **mutation_or_state.kwargs,
            }
        }
    elif isinstance(mutation_or_state, dict):
        delta = mutation_or_state
    elif mutation_or_state is not None:
        delta = {"_value": mutation_or_state}
    else:
        delta = {}

    delta.update(state)

    return {"store_updates": {store_name: delta}}

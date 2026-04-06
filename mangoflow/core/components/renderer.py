"""Component rendering engine.

Renders a component template with validated props injected into context.
Handles component nesting with recursion depth protection.
"""

from __future__ import annotations

import threading
from pathlib import Path
from typing import Any

from django.http import HttpRequest
from django.template.loader import render_to_string
from django.utils.safestring import mark_safe

from mangoflow.core.components.registry import ensure_components_scanned, get_registry
from mangoflow.core.components.props import validate_props

# Thread-local render depth tracking
_render_state = threading.local()

# Maximum component nesting depth
MAX_COMPONENT_DEPTH = 20


def render_component(
    name: str,
    props: dict[str, Any],
    request: HttpRequest | None = None,
    parent_context: dict[str, Any] | None = None,
    slot_content: str = "",
    named_slots: dict[str, str] | None = None,
) -> str:
    """Render a component and return its HTML.

    Args:
        name: Component name (e.g., 'ui/card')
        props: Dict of prop values
        request: The HTTP request (for template rendering)
        parent_context: Parent template context (for variable access)
        slot_content: Default slot content (from {% component %}...{% endcomponent %})
        named_slots: Dict of slot_name -> content HTML

    Returns:
        Rendered HTML string.
    """
    # Check recursion depth
    depth = getattr(_render_state, "depth", 0)
    if depth >= MAX_COMPONENT_DEPTH:
        raise RuntimeError(
            f"Maximum component nesting depth ({MAX_COMPONENT_DEPTH}) exceeded "
            f"while rendering '{name}'. This likely indicates infinite recursion."
        )

    # Discover components if not already done
    ensure_components_scanned()

    # Lookup component
    registry = get_registry()
    comp_def = registry.get_or_raise(name)

    # Parse and validate props
    comp_def.ensure_props_parsed()
    validated_props = validate_props(comp_def.props, props, name)

    # Build context
    context: dict[str, Any] = {}
    if parent_context:
        context.update(parent_context)
    context.update(validated_props)
    context["__slot_content__"] = mark_safe(slot_content)
    context["__named_slots__"] = named_slots or {}

    if request:
        context["request"] = request

    # Render with depth tracking
    _render_state.depth = depth + 1
    try:
        html = render_to_string(comp_def.template_name, context, request)
    finally:
        _render_state.depth = depth

    return html

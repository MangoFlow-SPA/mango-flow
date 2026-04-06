"""Map Python validation rules to HTML5/JS validation attributes.

Reads action signature type hints and Django model field constraints,
generates appropriate HTML5 input attributes for client-side validation.
"""

from __future__ import annotations

import inspect
from typing import Any, Literal, Optional, Union, get_args, get_origin


def python_type_to_html_attrs(
    param_name: str,
    param_type: type,
    has_default: bool,
    default: Any = None,
) -> dict[str, str]:
    """Convert a Python type hint to HTML input attributes.

    Returns dict like {'type': 'email', 'required': '', 'pattern': '...'}
    """
    attrs: dict[str, str] = {}

    if not has_default and not _is_optional(param_type):
        attrs["required"] = ""

    # Unwrap Optional
    origin = get_origin(param_type)
    if origin is Union:
        args = get_args(param_type)
        non_none = [a for a in args if a is not type(None)]
        if non_none:
            param_type = non_none[0]
            origin = get_origin(param_type)

    # Type-specific attributes
    if param_type is int:
        attrs["type"] = "number"
        attrs["step"] = "1"
    elif param_type is float:
        attrs["type"] = "number"
        attrs["step"] = "any"
    elif param_type is bool:
        attrs["type"] = "checkbox"
    elif origin is Literal:
        # Multiple choice
        attrs["type"] = "select"
        attrs["choices"] = ",".join(str(a) for a in get_args(param_type))
    elif param_type is str:
        # Auto-detect by name
        name_lower = param_name.lower()
        if "email" in name_lower:
            attrs["type"] = "email"
        elif "password" in name_lower:
            attrs["type"] = "password"
        elif "url" in name_lower or "website" in name_lower:
            attrs["type"] = "url"
        elif "phone" in name_lower or "tel" in name_lower:
            attrs["type"] = "tel"
        else:
            attrs["type"] = "text"

    return attrs


def get_action_form_schema(action_fn: Any) -> list[dict[str, Any]]:
    """Generate form schema from an action function's signature.

    Returns list of field specs ready to render with {% field %}.
    """
    from typing import get_type_hints

    hints = get_type_hints(action_fn)
    sig = inspect.signature(action_fn)
    schema: list[dict[str, Any]] = []

    for name, param in sig.parameters.items():
        if name == "request":
            continue

        param_type = hints.get(name, str)
        has_default = param.default is not inspect.Parameter.empty

        attrs = python_type_to_html_attrs(name, param_type, has_default, param.default)

        schema.append({
            "name": name,
            "label": name.replace("_", " ").title(),
            **attrs,
        })

    return schema


def _is_optional(type_hint: Any) -> bool:
    if type_hint is None:
        return True
    origin = get_origin(type_hint)
    if origin is Union:
        return type(None) in get_args(type_hint)
    return False

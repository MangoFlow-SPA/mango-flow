"""Type-hint based validation for server action parameters.

Inspects a function's type hints and validates incoming parameters.
Supports: str, int, float, bool, list, dict, Optional, Literal.
"""

from __future__ import annotations

import inspect
from typing import Any, Literal, Optional, Union, get_args, get_origin, get_type_hints


class ValidationError(Exception):
    """Raised when action parameter validation fails."""

    def __init__(self, errors: dict[str, list[str]]):
        self.errors = errors
        super().__init__(str(errors))


def validate_action_params(fn: Any, params: dict[str, Any]) -> dict[str, Any]:
    """Validate and coerce parameters based on the function's type hints.

    Args:
        fn: The action function
        params: Raw parameters from the request (JSON)

    Returns:
        Validated and coerced parameter dict

    Raises:
        ValidationError with field-level error messages
    """
    hints = get_type_hints(fn)
    sig = inspect.signature(fn)
    errors: dict[str, list[str]] = {}
    validated: dict[str, Any] = {}

    for param_name, param in sig.parameters.items():
        # Skip 'request' parameter
        if param_name == "request":
            continue

        hint = hints.get(param_name)
        raw_value = params.get(param_name)
        has_default = param.default is not inspect.Parameter.empty

        # Check required
        if raw_value is None and not has_default and not _is_optional(hint):
            errors.setdefault(param_name, []).append("This field is required.")
            continue

        # Use default if not provided
        if raw_value is None:
            if has_default:
                validated[param_name] = param.default
            else:
                validated[param_name] = None
            continue

        # Validate and coerce type
        try:
            validated[param_name] = _coerce_value(raw_value, hint, param_name)
        except (ValueError, TypeError) as e:
            errors.setdefault(param_name, []).append(str(e))

    if errors:
        raise ValidationError(errors)

    return validated


def get_param_info(fn: Any) -> list[dict[str, Any]]:
    """Extract parameter information for documentation/client validation."""
    hints = get_type_hints(fn)
    sig = inspect.signature(fn)
    params_info = []

    for name, param in sig.parameters.items():
        if name == "request":
            continue

        hint = hints.get(name)
        info: dict[str, Any] = {
            "name": name,
            "type": _type_name(hint),
            "required": param.default is inspect.Parameter.empty and not _is_optional(hint),
        }

        if param.default is not inspect.Parameter.empty:
            info["default"] = param.default

        # Literal choices
        if get_origin(hint) is Literal:
            info["choices"] = list(get_args(hint))

        params_info.append(info)

    return params_info


def _coerce_value(value: Any, hint: Any, param_name: str) -> Any:
    """Coerce a value to the expected type."""
    if hint is None:
        return value

    # Unwrap Optional
    origin = get_origin(hint)
    if origin is Union:
        args = get_args(hint)
        non_none = [a for a in args if a is not type(None)]
        if non_none:
            hint = non_none[0]
            origin = get_origin(hint)

    # Literal validation
    if origin is Literal:
        allowed = get_args(hint)
        if value not in allowed:
            raise ValueError(
                f"Must be one of: {', '.join(repr(a) for a in allowed)}. Got: {value!r}"
            )
        return value

    # Basic type coercion
    if hint is str:
        return str(value)
    if hint is int:
        try:
            return int(value)
        except (ValueError, TypeError):
            raise ValueError(f"Expected integer, got: {value!r}")
    if hint is float:
        try:
            return float(value)
        except (ValueError, TypeError):
            raise ValueError(f"Expected number, got: {value!r}")
    if hint is bool:
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            return value.lower() in ("true", "1", "yes")
        return bool(value)
    if hint is list:
        if not isinstance(value, list):
            raise ValueError(f"Expected list, got: {type(value).__name__}")
        return value
    if hint is dict:
        if not isinstance(value, dict):
            raise ValueError(f"Expected dict, got: {type(value).__name__}")
        return value

    return value


def _is_optional(hint: Any) -> bool:
    """Check if a type hint is Optional (Union with None)."""
    if hint is None:
        return True
    origin = get_origin(hint)
    if origin is Union:
        return type(None) in get_args(hint)
    return False


def _type_name(hint: Any) -> str:
    """Get a human-readable name for a type hint."""
    if hint is None:
        return "any"
    if hint is str:
        return "string"
    if hint is int:
        return "integer"
    if hint is float:
        return "number"
    if hint is bool:
        return "boolean"
    if hint is list:
        return "array"
    if hint is dict:
        return "object"

    origin = get_origin(hint)
    if origin is Literal:
        return f"literal"
    if origin is Union:
        args = get_args(hint)
        non_none = [a for a in args if a is not type(None)]
        if non_none:
            return _type_name(non_none[0]) + "?"
    return str(hint)

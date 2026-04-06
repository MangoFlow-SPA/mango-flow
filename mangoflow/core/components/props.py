"""Component prop definitions and validation.

Props are declared inside component templates with {% prop %} tags.
They define the interface for component usage.

Syntax:
  {% prop title required %}
  {% prop subtitle default='' %}
  {% prop variant default='default' choices='default,primary,danger' %}
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class PropDef:
    """A single prop definition for a component."""

    name: str
    required: bool = False
    default: str | None = None
    choices: list[str] = field(default_factory=list)

    def validate(self, value: Any, component_name: str) -> Any:
        """Validate a prop value. Returns the value (possibly coerced) or raises."""
        if value is None:
            if self.required:
                raise ValueError(
                    f"Missing required prop '{self.name}' for component '{component_name}'.\n"
                    f"  Add {self.name}='...' to the {{% component '{component_name}' %}} tag."
                )
            return self.default

        str_value = str(value)
        if self.choices and str_value not in self.choices:
            raise ValueError(
                f"Invalid value '{str_value}' for prop '{self.name}' "
                f"of component '{component_name}'.\n"
                f"  Valid choices: {', '.join(self.choices)}"
            )

        return value


def validate_props(
    prop_defs: list[PropDef],
    provided: dict[str, Any],
    component_name: str,
) -> dict[str, Any]:
    """Validate provided props against prop definitions.

    Returns a dict with all props (including defaults for missing optional props).
    """
    validated: dict[str, Any] = {}

    for prop_def in prop_defs:
        value = provided.get(prop_def.name)
        validated[prop_def.name] = prop_def.validate(value, component_name)

    # Pass through any extra props not in definitions (for flexibility)
    for key, value in provided.items():
        if key not in validated:
            validated[key] = value

    return validated


# ── Template parsing ──

# Matches {% prop name ... %} inside component templates
_PROP_RE = re.compile(
    r"\{%\s*prop\s+(\w+)(.*?)%\}",
    re.DOTALL,
)


def parse_prop_defs_from_template(source: str) -> list[PropDef]:
    """Extract {% prop %} definitions from a component template source."""
    props: list[PropDef] = []

    for match in _PROP_RE.finditer(source):
        name = match.group(1)
        rest = match.group(2).strip()

        required = "required" in rest
        default = _extract_kwarg(rest, "default")
        choices_str = _extract_kwarg(rest, "choices")
        choices = [c.strip() for c in choices_str.split(",")] if choices_str else []

        props.append(PropDef(
            name=name,
            required=required,
            default=default,
            choices=choices,
        ))

    return props


def _extract_kwarg(text: str, key: str) -> str | None:
    """Extract a key='value' from a string of tag arguments."""
    pattern = re.compile(rf"{key}\s*=\s*['\"]([^'\"]*)['\"]")
    match = pattern.search(text)
    if match:
        return match.group(1)
    return None

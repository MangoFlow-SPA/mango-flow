"""Parse route parameter syntax from file/directory names.

Syntax:
  [slug]       -> <slug:slug>     (inferred: slug)
  [id]         -> <int:id>        (inferred: int, names containing 'id')
  [uuid]       -> <uuid:uuid>     (inferred: uuid)
  [name:str]   -> <str:name>      (explicit type)
  [year:int]   -> <int:year>      (explicit type)
  [...path]    -> <path:path>     (catch-all)
"""

from __future__ import annotations

import re
from dataclasses import dataclass


# Regex to match parameter brackets: [param], [param:type], [...param]
_PARAM_RE = re.compile(r"^\[(?P<catch_all>\.\.\.)?(?P<name>\w+)(?::(?P<type>\w+))?\]$")

# Names that auto-infer to int
_INT_NAMES = {"id", "pk", "page", "year", "month", "day"}

# Names that auto-infer to uuid
_UUID_NAMES = {"uuid"}

# Names that auto-infer to slug
_SLUG_NAMES = {"slug"}

# Valid Django path converter types
_VALID_TYPES = {"str", "int", "slug", "uuid", "path"}


@dataclass
class RouteParam:
    """A parsed route parameter."""

    name: str  # Parameter name (e.g., "slug", "id")
    type: str  # Django converter type (e.g., "slug", "int", "str")
    is_catch_all: bool = False  # [...path] catch-all parameter

    @property
    def django_converter(self) -> str:
        """Return the Django URL converter string (e.g., '<slug:slug>')."""
        return f"<{self.type}:{self.name}>"


def parse_params(segment: str) -> RouteParam | None:
    """Parse a URL segment for parameter syntax.

    Returns a RouteParam if the segment is a parameter (e.g., [slug]),
    or None if it's a static segment.
    """
    match = _PARAM_RE.match(segment)
    if not match:
        return None

    name = match.group("name")
    explicit_type = match.group("type")
    is_catch_all = match.group("catch_all") is not None

    if is_catch_all:
        return RouteParam(name=name, type="path", is_catch_all=True)

    if explicit_type:
        if explicit_type not in _VALID_TYPES:
            raise ValueError(
                f"Invalid route parameter type '{explicit_type}' in '[{name}:{explicit_type}]'.\n"
                f"  Valid types: {', '.join(sorted(_VALID_TYPES))}"
            )
        return RouteParam(name=name, type=explicit_type)

    # Auto-infer type from name
    param_type = _infer_type(name)
    return RouteParam(name=name, type=param_type)


def _infer_type(name: str) -> str:
    """Infer the Django converter type from the parameter name."""
    name_lower = name.lower()

    if name_lower in _UUID_NAMES:
        return "uuid"

    if name_lower in _INT_NAMES or name_lower.endswith("_id"):
        return "int"

    if name_lower in _SLUG_NAMES:
        return "slug"

    # Default: str
    return "str"

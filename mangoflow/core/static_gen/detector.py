"""Detect SSG/ISR directives in template source.

Looks for `{# @static #}` or `{# @static revalidate=N #}` comments in templates.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class StaticDirective:
    """Parsed @static directive."""
    enabled: bool = False
    revalidate: int = 0  # Seconds; 0 = pure SSG (no revalidation)


_DIRECTIVE_RE = re.compile(
    r"\{#\s*@static\b(?:\s+revalidate\s*=\s*(\d+))?\s*#\}",
    re.IGNORECASE,
)


def parse_static_directive(template_source: str) -> StaticDirective:
    """Extract @static directive from template source."""
    match = _DIRECTIVE_RE.search(template_source)
    if not match:
        return StaticDirective(enabled=False)

    revalidate = int(match.group(1)) if match.group(1) else 0
    return StaticDirective(enabled=True, revalidate=revalidate)


def is_static_page(template_path: Path) -> StaticDirective:
    """Check if a template file is marked for static generation."""
    if not template_path.is_file():
        return StaticDirective(enabled=False)

    try:
        source = template_path.read_text(encoding="utf-8")
    except Exception:
        return StaticDirective(enabled=False)

    return parse_static_directive(source)

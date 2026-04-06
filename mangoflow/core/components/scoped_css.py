"""Scoped CSS rewriting for components.

Rewrites CSS selectors to include a data-m-* attribute selector,
ensuring styles are scoped to the component instance.

Example:
  .card { color: red; }
  -> [data-m-a1b2] .card { color: red; }
"""

from __future__ import annotations

import re


def scope_css(css: str, scope_id: str) -> str:
    """Rewrite CSS selectors to scope them with a data attribute.

    Each rule gets prefixed with [data-m-{scope_id}].
    The :deep() pseudo-selector bypasses scoping.
    """
    attr = f"[data-mango-{scope_id}]"

    # Process each CSS rule
    result_parts: list[str] = []

    # Simple CSS parser: split on { and }
    # This handles basic rules but not @media queries nested rules
    chunks = _split_css_rules(css)

    for selector, body in chunks:
        selector = selector.strip()
        if not selector:
            continue

        # Handle :deep() — bypass scoping
        if ":deep(" in selector:
            # :deep(.title) -> .title (no scope prefix)
            selector = re.sub(r":deep\(([^)]+)\)", r"\1", selector)
            result_parts.append(f"{selector} {{{body}}}")
        elif selector.startswith("@"):
            # At-rules (@media, @keyframes) — pass through
            result_parts.append(f"{selector} {{{body}}}")
        else:
            # Normal selector — prefix with scope attribute
            # Handle comma-separated selectors
            scoped_selectors = []
            for sel in selector.split(","):
                sel = sel.strip()
                if sel:
                    scoped_selectors.append(f"{attr} {sel}")
            result_parts.append(f"{', '.join(scoped_selectors)} {{{body}}}")

    return "\n".join(result_parts)


def _split_css_rules(css: str) -> list[tuple[str, str]]:
    """Split CSS into (selector, body) pairs."""
    rules: list[tuple[str, str]] = []
    depth = 0
    current_selector = ""
    current_body = ""
    in_body = False

    for char in css:
        if char == "{" and not in_body:
            in_body = True
            depth = 1
            continue
        elif char == "{" and in_body:
            depth += 1
            current_body += char
        elif char == "}" and in_body:
            depth -= 1
            if depth == 0:
                rules.append((current_selector.strip(), current_body.strip()))
                current_selector = ""
                current_body = ""
                in_body = False
            else:
                current_body += char
        elif in_body:
            current_body += char
        else:
            current_selector += char

    return rules

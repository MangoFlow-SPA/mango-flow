"""Static Site Generation (SSG) and Incremental Static Regeneration (ISR).

Pages marked with {# @static #} are rendered at build time and served
as static HTML. {# @static revalidate=3600 #} enables ISR.
"""

from mangoflow.core.static_gen.detector import is_static_page, parse_static_directive
from mangoflow.core.static_gen.cache import (
    get_static_html, set_static_html, invalidate_page, get_static_meta,
)
from mangoflow.core.static_gen.decorators import static_paths

__all__ = [
    "is_static_page", "parse_static_directive",
    "get_static_html", "set_static_html", "invalidate_page", "get_static_meta",
    "static_paths",
]

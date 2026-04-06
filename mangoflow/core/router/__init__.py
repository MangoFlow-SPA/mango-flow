"""MangoFlow file-based router.

Scans pages/ directory and generates Django URL patterns automatically.
"""

from mangoflow.core.router.scanner import scan_pages, RouteNode

__all__ = ["scan_pages", "RouteNode"]

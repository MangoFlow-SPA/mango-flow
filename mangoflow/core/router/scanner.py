"""Scan pages/ directory and produce a list of RouteNode objects.

The scanner walks the pages/ directory tree, classifies each file,
and produces RouteNode objects that represent routable pages.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from mangoflow.core.router.params import parse_params, RouteParam

# Files that are special and should not generate routes
SPECIAL_FILES = {
    "__layout.html",
    "__error.html",
    "__loading.html",
    "__guard.py",
    "__middleware.py",
}


@dataclass
class RouteNode:
    """Represents a single routable page discovered by the scanner."""

    # Filesystem
    file_path: Path  # Absolute path to the file
    relative_path: str  # Relative to pages/ (e.g., "blog/[slug].html")

    # URL
    url_pattern: str  # Django URL pattern (e.g., "blog/<slug:slug>/")
    url_segments: list[str]  # URL segments for priority sorting

    # Parameters
    params: list[RouteParam] = field(default_factory=list)

    # Naming
    route_name: str = ""  # Auto-generated Django route name
    namespace: str = ""  # Namespace prefix (e.g., "blog")

    # Layout chain
    layouts: list[Path] = field(default_factory=list)  # __layout.html chain (outer to inner)

    # Guards chain
    guards: list[Path] = field(default_factory=list)  # __guard.py chain (outer to inner)

    # Middleware chain
    middlewares: list[Path] = field(default_factory=list)  # __middleware.py chain

    # Flags
    is_index: bool = False  # index.html page
    is_api: bool = False  # .py file (API route)
    is_catch_all: bool = False  # Has [...path] parameter

    # Route group (parenthesized directory)
    group: str = ""  # e.g., "auth" for (auth)/


def scan_pages(pages_dir: Path) -> list[RouteNode]:
    """Scan the pages/ directory and return a list of RouteNode objects.

    Special files (__layout.html, __guard.py, etc.) are not returned
    as routes but are collected and attached to their child routes.
    """
    if not pages_dir.is_dir():
        return []

    nodes: list[RouteNode] = []

    # Collect special files per directory
    layouts: dict[str, Path] = {}  # dir_rel -> layout path
    guards: dict[str, Path] = {}
    middlewares: dict[str, Path] = {}

    # First pass: collect special files
    for path in sorted(pages_dir.rglob("*")):
        if not path.is_file():
            continue
        if path.name in SPECIAL_FILES:
            dir_rel = str(path.parent.relative_to(pages_dir))
            if dir_rel == ".":
                dir_rel = ""
            if path.name == "__layout.html":
                layouts[dir_rel] = path
            elif path.name == "__guard.py":
                guards[dir_rel] = path
            elif path.name == "__middleware.py":
                middlewares[dir_rel] = path

    # Second pass: collect routable files
    for path in sorted(pages_dir.rglob("*")):
        if not path.is_file():
            continue
        if path.name in SPECIAL_FILES:
            continue
        if path.name.startswith("_") and path.name != "__init__.py":
            continue

        # Only .html and .py files
        if path.suffix not in (".html", ".py"):
            continue

        # Skip __init__.py
        if path.name == "__init__.py":
            continue

        relative = path.relative_to(pages_dir)
        node = _build_route_node(path, relative, pages_dir, layouts, guards, middlewares)
        if node is not None:
            nodes.append(node)

    return nodes


def _build_route_node(
    file_path: Path,
    relative: Path,
    pages_dir: Path,
    layouts: dict[str, Path],
    guards: dict[str, Path],
    middlewares: dict[str, Path],
) -> RouteNode | None:
    """Build a RouteNode from a file path."""
    parts = list(relative.parts)
    filename = parts[-1]
    dir_parts = parts[:-1]

    # Determine if this is an API route (.py) or a page (.html)
    is_api = filename.endswith(".py")

    # Strip extension
    if filename.endswith(".html"):
        name_part = filename[:-5]
    elif filename.endswith(".py"):
        name_part = filename[:-3]
    else:
        return None

    # Build URL segments, handling groups and params
    url_segments: list[str] = []
    group_name = ""

    for part in dir_parts:
        # Route groups: (name)/ -> no URL prefix
        if part.startswith("(") and part.endswith(")"):
            group_name = part[1:-1]
            continue
        url_segments.append(part)

    # Handle index files
    is_index = name_part == "index"
    if not is_index:
        url_segments.append(name_part)

    # Parse parameters in segments
    params: list[RouteParam] = []
    django_segments: list[str] = []
    is_catch_all = False

    for seg in url_segments:
        parsed = parse_params(seg)
        if parsed:
            param = parsed
            params.append(param)
            django_segments.append(param.django_converter)
            if param.is_catch_all:
                is_catch_all = True
        else:
            django_segments.append(seg)

    # Build URL pattern
    url_pattern = "/".join(django_segments)
    if url_pattern and not url_pattern.endswith("/"):
        url_pattern += "/"
    # Root path (index) is empty string
    if not url_pattern:
        url_pattern = ""

    # Resolve layout chain
    layout_chain = _resolve_chain(file_path, pages_dir, layouts)
    guard_chain = _resolve_chain(file_path, pages_dir, guards)
    middleware_chain = _resolve_chain(file_path, pages_dir, middlewares)

    return RouteNode(
        file_path=file_path,
        relative_path=str(relative),
        url_pattern=url_pattern,
        url_segments=url_segments,
        params=params,
        layouts=layout_chain,
        guards=guard_chain,
        middlewares=middleware_chain,
        is_index=is_index,
        is_api=is_api,
        is_catch_all=is_catch_all,
        group=group_name,
    )


def _resolve_chain(file_path: Path, pages_dir: Path, registry: dict[str, Path]) -> list[Path]:
    """Walk from root to the file's directory, collecting special files along the way."""
    chain: list[Path] = []
    current = file_path.parent
    dirs_to_check: list[str] = []

    # Collect all ancestor dirs relative to pages_dir
    while current >= pages_dir:
        rel = str(current.relative_to(pages_dir))
        if rel == ".":
            rel = ""
        dirs_to_check.append(rel)
        if current == pages_dir:
            break
        current = current.parent

    # Reverse so root is first (outermost)
    dirs_to_check.reverse()

    for dir_rel in dirs_to_check:
        if dir_rel in registry:
            chain.append(registry[dir_rel])

    return chain

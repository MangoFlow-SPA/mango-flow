"""Route conflict detection and priority resolution.

Detects:
  - Duplicate routes (about.html vs about/index.html)
  - Ambiguous same-type params ([slug].html vs [title].html in same dir)

Priority order (most specific first):
  1. Static routes (about.html)
  2. int params ([id])
  3. slug params ([slug])
  4. str params ([name:str])
  5. catch-all ([...path])
"""

from __future__ import annotations

from dataclasses import dataclass

from mangoflow.core.router.scanner import RouteNode


@dataclass
class RouteConflict:
    """Describes a conflict between two routes."""

    route_a: RouteNode
    route_b: RouteNode
    message: str


# Priority values: lower = higher priority
_TYPE_PRIORITY = {
    "static": 0,
    "int": 1,
    "uuid": 2,
    "slug": 3,
    "str": 4,
    "path": 5,
}


def detect_conflicts(routes: list[RouteNode]) -> list[RouteConflict]:
    """Detect conflicting routes. Returns a list of RouteConflict objects."""
    conflicts: list[RouteConflict] = []

    # Group routes by their effective URL pattern (ignoring param names)
    pattern_groups: dict[str, list[RouteNode]] = {}

    for route in routes:
        # Normalize pattern: replace specific param converters with placeholder
        key = _normalize_pattern(route.url_pattern)
        pattern_groups.setdefault(key, []).append(route)

    for key, group in pattern_groups.items():
        if len(group) < 2:
            continue

        # Check for exact duplicates (same pattern, same types)
        seen_signatures: dict[str, RouteNode] = {}
        for route in group:
            sig = route.url_pattern
            if sig in seen_signatures:
                other = seen_signatures[sig]
                conflicts.append(
                    RouteConflict(
                        route_a=other,
                        route_b=route,
                        message=(
                            f"Route conflict detected:\n"
                            f"  {other.relative_path} -> /{other.url_pattern}\n"
                            f"  {route.relative_path} -> /{route.url_pattern}\n"
                            f"  Both resolve to the same URL. Remove one of them."
                        ),
                    )
                )
            else:
                seen_signatures[sig] = route

    # Check for ambiguous params in same directory
    # e.g., blog/[slug].html and blog/[title].html
    dir_params: dict[str, list[RouteNode]] = {}
    for route in routes:
        if route.params:
            # Group by parent dir + param type
            parent = "/".join(route.url_segments[:-1]) if len(route.url_segments) > 1 else ""
            for param in route.params:
                dir_key = f"{parent}:{param.type}"
                dir_params.setdefault(dir_key, []).append(route)

    for key, group in dir_params.items():
        if len(group) < 2:
            continue
        # Multiple routes with same param type in same directory
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                a, b = group[i], group[j]
                if a.url_pattern == b.url_pattern:
                    continue  # Already caught as exact duplicate above
                else:
                    conflicts.append(
                        RouteConflict(
                            route_a=a,
                            route_b=b,
                            message=(
                                f"Ambiguous route parameters:\n"
                                f"  {a.relative_path} -> /{a.url_pattern}\n"
                                f"  {b.relative_path} -> /{b.url_pattern}\n"
                                f"  Both use the same parameter type and are indistinguishable."
                            ),
                        )
                    )

    return conflicts


def sort_by_priority(routes: list[RouteNode]) -> list[RouteNode]:
    """Sort routes by specificity (most specific first).

    Priority: static > int > uuid > slug > str > catch-all
    """
    return sorted(routes, key=_route_priority_key)


def _route_priority_key(route: RouteNode) -> tuple:
    """Generate a sort key for a route based on its specificity."""
    # Catch-all routes always go last
    if route.is_catch_all:
        return (1, 999, route.url_pattern)

    # Build a set of param segment names for quick lookup
    param_names = {p.name for p in route.params}

    # For each segment, assign priority based on type
    segment_priorities: list[int] = []
    for seg in route.url_segments:
        # Check if this segment is a parameter (matches [name] or [name:type])
        matched_param = None
        for param in route.params:
            if seg == f"[{param.name}]" or seg.startswith(f"[{param.name}:") or seg == f"[...{param.name}]":
                matched_param = param
                break

        if matched_param:
            segment_priorities.append(_TYPE_PRIORITY.get(matched_param.type, 4))
        else:
            segment_priorities.append(_TYPE_PRIORITY["static"])

    # Routes with fewer dynamic segments are more specific
    dynamic_count = sum(1 for p in segment_priorities if p > 0)

    return (0, dynamic_count, tuple(segment_priorities), route.url_pattern)


def _normalize_pattern(pattern: str) -> str:
    """Normalize a URL pattern by replacing converter details with generic placeholder."""
    import re

    return re.sub(r"<\w+:\w+>", "<PARAM>", pattern)

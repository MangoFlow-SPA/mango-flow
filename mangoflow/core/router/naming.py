"""Auto-generate Django route names and namespaces from file paths.

Convention:
  pages/index.html           -> name="index"
  pages/about.html           -> name="about"
  pages/blog/index.html      -> name="blog:index"
  pages/blog/[slug].html     -> name="blog:detail"
  pages/blog/[id].html       -> name="blog:detail_by_id"
  pages/dashboard/settings.html -> name="dashboard:settings"
  pages/api/users.py         -> name="api:users"
  pages/(auth)/login.html    -> name="auth:login"
  pages/docs/[...path].html  -> name="docs:catch_all"
"""

from __future__ import annotations

from mangoflow.core.router.scanner import RouteNode


def assign_names(routes: list[RouteNode]) -> None:
    """Assign route_name and namespace to each RouteNode. Mutates in place."""
    # Track names to detect ambiguity
    used_names: dict[str, RouteNode] = {}

    for route in routes:
        name, namespace = _generate_name(route)
        route.route_name = name
        route.namespace = namespace

    # Disambiguate: if multiple routes share the same full name,
    # append param names (e.g., "detail" -> "detail_by_id")
    name_counts: dict[str, list[RouteNode]] = {}
    for route in routes:
        full_name = f"{route.namespace}:{route.route_name}" if route.namespace else route.route_name
        name_counts.setdefault(full_name, []).append(route)

    for full_name, group in name_counts.items():
        if len(group) <= 1:
            continue
        # Disambiguate by appending param info
        for route in group:
            if route.params and route.route_name == "detail":
                primary_param = route.params[0]
                route.route_name = f"detail_by_{primary_param.name}"


def _generate_name(route: RouteNode) -> tuple[str, str]:
    """Generate (route_name, namespace) for a route."""
    parts = route.relative_path.replace("\\", "/").split("/")
    filename = parts[-1]
    dir_parts = parts[:-1]

    # Strip extension
    if filename.endswith(".html"):
        base = filename[:-5]
    elif filename.endswith(".py"):
        base = filename[:-3]
    else:
        base = filename

    # Build namespace from directory parts
    namespace_parts: list[str] = []
    for part in dir_parts:
        if part.startswith("(") and part.endswith(")"):
            # Route group: use group name as namespace
            namespace_parts.append(part[1:-1])
        else:
            namespace_parts.append(part)

    namespace = ":".join(namespace_parts)

    # Determine route name
    if base == "index":
        name = "index"
    elif base.startswith("[") and base.endswith("]"):
        # Parameter page
        if "..." in base:
            name = "catch_all"
        else:
            name = "detail"
    else:
        # Static page name
        name = base.replace("-", "_")

    return name, namespace


def get_full_name(route: RouteNode) -> str:
    """Get the fully qualified route name (namespace:name)."""
    if route.namespace:
        return f"{route.namespace}:{route.route_name}"
    return route.route_name

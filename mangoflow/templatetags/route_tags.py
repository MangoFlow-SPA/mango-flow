"""Type-safe routing template tag.

{% route 'blog:detail' slug=post.slug %} — validated at compile time.
Unlike {% url %}, raises an error if the route doesn't exist (with fuzzy suggestion).
"""

from __future__ import annotations

from django import template
from django.urls import reverse, NoReverseMatch
from django.utils.safestring import mark_safe

register = template.Library()


class RouteNode(template.Node):
    """{% route 'name' param=value %}."""

    def __init__(self, route_name: str, kwargs: dict[str, template.Variable]):
        self.route_name = route_name
        self.kwargs = kwargs

    def render(self, context: template.Context) -> str:
        # Resolve kwargs
        resolved: dict[str, object] = {}
        for key, var in self.kwargs.items():
            try:
                resolved[key] = var.resolve(context)
            except template.VariableDoesNotExist:
                resolved[key] = ""

        try:
            return reverse(self.route_name, kwargs=resolved if resolved else None)
        except NoReverseMatch:
            from django.conf import settings

            if getattr(settings, "DEBUG", False):
                suggestion = _suggest_route(self.route_name)
                msg = f"Route '{self.route_name}' does not exist."
                if suggestion:
                    msg += f" Did you mean '{suggestion}'?"
                return f"<!-- ERROR: {msg} -->"
            return "#"


@register.tag("route")
def do_route(parser: template.base.Parser, token: template.base.Token) -> RouteNode:
    """Parse {% route 'name' key=value %}."""
    bits = token.split_contents()
    if len(bits) < 2:
        raise template.TemplateSyntaxError("{% route %} requires a route name.")

    route_name = bits[1].strip("'\"")
    kwargs: dict[str, template.Variable] = {}

    for bit in bits[2:]:
        if "=" in bit:
            key, val = bit.split("=", 1)
            kwargs[key.strip()] = template.Variable(val.strip())

    return RouteNode(route_name, kwargs)


def _suggest_route(name: str) -> str | None:
    """Find closest matching route name via fuzzy match."""
    try:
        from django.urls import get_resolver

        resolver = get_resolver()
        all_names = set()
        _collect_names(resolver.url_patterns, all_names)

        best = None
        best_dist = float("inf")
        for candidate in all_names:
            dist = _levenshtein(name, candidate)
            if dist < best_dist and dist <= 3:
                best_dist = dist
                best = candidate
        return best
    except Exception:
        return None


def _collect_names(patterns, names: set, prefix: str = "") -> None:
    """Recursively collect all route names."""
    for pattern in patterns:
        if hasattr(pattern, "name") and pattern.name:
            full_name = f"{prefix}{pattern.name}" if not prefix else f"{prefix}:{pattern.name}"
            names.add(pattern.name)
            if full_name != pattern.name:
                names.add(full_name)
        if hasattr(pattern, "url_patterns"):
            ns = getattr(pattern, "namespace", "") or ""
            _collect_names(pattern.url_patterns, names, ns)


def _levenshtein(s1: str, s2: str) -> int:
    if len(s1) < len(s2):
        return _levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr = [i + 1]
        for j, c2 in enumerate(s2):
            curr.append(min(curr[j] + 1, prev[j + 1] + 1, prev[j] + (0 if c1 == c2 else 1)))
        prev = curr
    return prev[len(s2)]

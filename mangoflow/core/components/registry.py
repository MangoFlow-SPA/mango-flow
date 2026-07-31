"""Component registry — discovers and caches components from components/ directory.

Components are .html files in the components/ directory. They are discovered
lazily on first use and cached for subsequent lookups.

Naming convention:
  components/button.html          -> 'button'
  components/ui/card.html         -> 'ui/card'
  components/app/post_card.html   -> 'app/post_card'
"""

from __future__ import annotations

from pathlib import Path

from mangoflow.core.components.props import PropDef, parse_prop_defs_from_template


class ComponentDef:
    """A registered component definition."""

    def __init__(self, name: str, template_path: Path, template_name: str):
        self.name = name
        self.template_path = template_path
        self.template_name = template_name  # Relative path for Django template loader
        self.props: list[PropDef] = []
        self._props_parsed = False

    def ensure_props_parsed(self) -> None:
        """Parse prop definitions from the template source (lazy)."""
        if self._props_parsed:
            return
        self._props_parsed = True
        source = self.template_path.read_text(encoding="utf-8")
        self.props = parse_prop_defs_from_template(source)


class ComponentRegistry:
    """Singleton registry that discovers and caches component definitions."""

    def __init__(self):
        self._components: dict[str, ComponentDef] = {}
        self._scanned_dirs: set[str] = set()

    def scan(self, components_dir: Path) -> None:
        """Scan a components/ directory and register all .html files."""
        dir_key = str(components_dir)
        if dir_key in self._scanned_dirs:
            return
        self._scanned_dirs.add(dir_key)

        if not components_dir.is_dir():
            return

        for path in sorted(components_dir.rglob("*.html")):
            if path.name.startswith("_"):
                continue

            relative = path.relative_to(components_dir)
            # Component name: strip .html, use forward slashes
            name = str(relative.with_suffix("")).replace("\\", "/")

            # Template name relative to components_dir (which is in TEMPLATES DIRS)
            template_name = str(relative).replace("\\", "/")

            self._components[name] = ComponentDef(
                name=name,
                template_path=path,
                template_name=template_name,
            )

    def get(self, name: str) -> ComponentDef | None:
        """Lookup a component by name."""
        return self._components.get(name)

    def get_or_raise(self, name: str) -> ComponentDef:
        """Lookup a component by name, raising ValueError if not found."""
        comp = self._components.get(name)
        if comp is None:
            available = ", ".join(sorted(self._components.keys()))
            suggestion = _fuzzy_suggest(name, self._components.keys())
            msg = f"Component '{name}' not found."
            if suggestion:
                msg += f" Did you mean '{suggestion}'?"
            if available:
                msg += f" Available: {available}"
            raise ValueError(msg)
        return comp

    def all(self) -> dict[str, ComponentDef]:
        """Return all registered components."""
        return dict(self._components)

    def clear(self) -> None:
        """Clear the registry (for testing)."""
        self._components.clear()
        self._scanned_dirs.clear()


# Global singleton
_registry = ComponentRegistry()


def get_registry() -> ComponentRegistry:
    """Get the global component registry."""
    return _registry


#: Built-in components shipped with the framework (a11y/modal, a11y/tabs, …).
BUILTIN_COMPONENTS_DIR = Path(__file__).parent / "builtin"


def ensure_components_scanned() -> None:
    """Ensure components have been scanned.

    Built-ins are scanned first, then the project's components/ directory —
    so a project component with the same name overrides the built-in one.
    """
    from django.conf import settings

    _registry.scan(BUILTIN_COMPONENTS_DIR)

    project_dir = Path(getattr(settings, "MANGOFLOW_PROJECT_DIR", "."))
    components_dir = project_dir / "components"
    _registry.scan(components_dir)


def _fuzzy_suggest(name: str, candidates: object) -> str | None:
    """Find the closest matching name using simple edit distance."""
    best = None
    best_dist = float("inf")

    for candidate in candidates:
        dist = _levenshtein(name, candidate)
        if dist < best_dist and dist <= 3:  # Max 3 edits
            best_dist = dist
            best = candidate

    return best


def _levenshtein(s1: str, s2: str) -> int:
    """Compute Levenshtein edit distance."""
    if len(s1) < len(s2):
        return _levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)

    prev = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr = [i + 1]
        for j, c2 in enumerate(s2):
            cost = 0 if c1 == c2 else 1
            curr.append(min(curr[j] + 1, prev[j + 1] + 1, prev[j] + cost))
        prev = curr

    return prev[len(s2)]

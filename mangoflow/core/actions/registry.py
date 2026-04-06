"""Action registry — discovers and caches @action-decorated functions.

Scans the actions/ directory and registers all functions marked with @action.
Actions are identified by their module.function_name (e.g., 'blog.create_post').
"""

from __future__ import annotations

import importlib
import importlib.util
import sys
from pathlib import Path
from typing import Any, Callable


class ActionRegistry:
    """Registry of all discovered server actions."""

    def __init__(self):
        self._actions: dict[str, Callable] = {}
        self._scanned = False

    def scan(self, actions_dir: Path) -> None:
        """Scan the actions/ directory and register @action-decorated functions."""
        if not actions_dir.is_dir():
            return

        for py_file in sorted(actions_dir.rglob("*.py")):
            if py_file.name.startswith("_"):
                continue

            module_rel = py_file.relative_to(actions_dir).with_suffix("")
            module_name = str(module_rel).replace("\\", "/").replace("/", ".")

            self._load_module_actions(py_file, module_name)

        self._scanned = True

    def register(self, name: str, fn: Callable) -> None:
        """Manually register an action."""
        self._actions[name] = fn

    def get(self, name: str) -> Callable | None:
        """Lookup an action by name."""
        return self._actions.get(name)

    def get_or_raise(self, name: str) -> Callable:
        """Lookup an action, raising ValueError if not found."""
        fn = self._actions.get(name)
        if fn is None:
            available = ", ".join(sorted(self._actions.keys()))
            raise ValueError(
                f"Action '{name}' not found."
                + (f" Available: {available}" if available else "")
            )
        return fn

    def all(self) -> dict[str, Callable]:
        """Return all registered actions."""
        return dict(self._actions)

    def clear(self) -> None:
        """Clear the registry (for testing)."""
        self._actions.clear()
        self._scanned = False

    def _load_module_actions(self, file_path: Path, module_name: str) -> None:
        """Load a Python file and register any @action functions."""
        full_module = f"actions.{module_name}"

        spec = importlib.util.spec_from_file_location(full_module, file_path)
        if spec is None or spec.loader is None:
            return

        module = importlib.util.module_from_spec(spec)
        sys.modules[full_module] = module

        try:
            spec.loader.exec_module(module)
        except Exception:
            return

        for attr_name in dir(module):
            obj = getattr(module, attr_name)
            if callable(obj) and getattr(obj, "_is_action", False):
                action_name = f"{module_name}.{attr_name}"
                self._actions[action_name] = obj


# Global singleton
_registry = ActionRegistry()


def get_action_registry() -> ActionRegistry:
    """Get the global action registry."""
    return _registry


def ensure_actions_scanned() -> None:
    """Ensure actions have been scanned from the project directory."""
    if _registry._scanned:
        return

    from django.conf import settings

    project_dir = Path(getattr(settings, "MANGOFLOW_PROJECT_DIR", "."))
    actions_dir = project_dir / "actions"
    _registry.scan(actions_dir)

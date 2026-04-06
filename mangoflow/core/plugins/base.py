"""Plugin base class and registry.

Plugins extend MangoFlow with custom routes, middleware, template tags, and settings.

Usage:
    class MyPlugin(Plugin):
        name = "my-plugin"

        def on_setup(self, config):
            ...

        def get_urlpatterns(self):
            return [path("my/", my_view)]
"""

from __future__ import annotations

from typing import Any


class Plugin:
    """Base class for MangoFlow plugins."""

    name: str = ""

    def on_setup(self, config: Any) -> None:
        """Called during Django setup. Configure the plugin."""
        pass

    def get_urlpatterns(self) -> list:
        """Return URL patterns to include."""
        return []

    def get_middleware(self) -> list[str]:
        """Return middleware class paths to add."""
        return []

    def get_template_builtins(self) -> list[str]:
        """Return template tag library paths to register as builtins."""
        return []

    def get_installed_apps(self) -> list[str]:
        """Return Django app names to add to INSTALLED_APPS."""
        return []

    def get_settings(self) -> dict[str, Any]:
        """Return additional Django settings."""
        return {}


class PluginRegistry:
    """Registry that loads and manages plugins."""

    def __init__(self):
        self._plugins: list[Plugin] = []

    def load_from_config(self, plugin_names: list[str]) -> None:
        """Load plugins by dotted path."""
        import importlib

        for path in plugin_names:
            try:
                parts = path.rsplit(".", 1)
                if len(parts) == 2:
                    module = importlib.import_module(parts[0])
                    cls = getattr(module, parts[1])
                else:
                    module = importlib.import_module(path)
                    # Look for a Plugin subclass
                    cls = None
                    for attr in dir(module):
                        obj = getattr(module, attr)
                        if isinstance(obj, type) and issubclass(obj, Plugin) and obj is not Plugin:
                            cls = obj
                            break

                if cls and issubclass(cls, Plugin):
                    self._plugins.append(cls())
            except (ImportError, AttributeError):
                import logging

                logging.getLogger("mangoflow.plugins").warning(
                    f"Plugin '{path}' not found."
                )

    def all(self) -> list[Plugin]:
        return list(self._plugins)

    def collect_urlpatterns(self) -> list:
        patterns = []
        for plugin in self._plugins:
            patterns.extend(plugin.get_urlpatterns())
        return patterns

    def collect_middleware(self) -> list[str]:
        middleware = []
        for plugin in self._plugins:
            middleware.extend(plugin.get_middleware())
        return middleware

    def collect_apps(self) -> list[str]:
        apps = []
        for plugin in self._plugins:
            apps.extend(plugin.get_installed_apps())
        return apps


_registry = PluginRegistry()


def get_plugin_registry() -> PluginRegistry:
    return _registry

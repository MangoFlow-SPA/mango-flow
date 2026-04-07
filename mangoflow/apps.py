"""Django AppConfig for MangoFlow."""

from django.apps import AppConfig


class MangoFlowConfig(AppConfig):
    name = "mangoflow"
    verbose_name = "MangoFlow"
    default_auto_field = "django.db.models.BigAutoField"

    def ready(self):
        """Called when Django is ready. Set up MangoFlow internals."""
        # Template tags are registered via builtins in settings (settings_generator.py)

        # Set up cache invalidation signals
        from mangoflow.core.cache.invalidation import setup_cache_signals

        setup_cache_signals()

        # Set up realtime broadcast signals
        from mangoflow.core.realtime.signals import setup_realtime_signals

        setup_realtime_signals()

        # Auto-discover signals from project's signals/ directory
        self._discover_signals()

    def _discover_signals(self) -> None:
        """Import all .py files from the project's signals/ directory."""
        from django.conf import settings
        from pathlib import Path
        import importlib.util, sys

        project_dir = Path(getattr(settings, "MANGOFLOW_PROJECT_DIR", "."))
        signals_dir = project_dir / "signals"

        if not signals_dir.is_dir():
            return

        for py_file in sorted(signals_dir.rglob("*.py")):
            if py_file.name.startswith("_"):
                continue
            module_name = f"signals.{py_file.stem}"
            if module_name not in sys.modules:
                spec = importlib.util.spec_from_file_location(module_name, py_file)
                if spec and spec.loader:
                    module = importlib.util.module_from_spec(spec)
                    sys.modules[module_name] = module
                    try:
                        spec.loader.exec_module(module)
                    except Exception:
                        pass

"""Django AppConfig for MangoFlow."""

from django.apps import AppConfig


class MangoFlowConfig(AppConfig):
    name = "mangoflow"
    verbose_name = "MangoFlow"
    default_auto_field = "django.db.models.BigAutoField"

    def ready(self):
        """Called when Django is ready. Set up MangoFlow internals."""
        # Template tags are registered via builtins in settings (settings_generator.py)
        # Future: register signal handlers, run router scan, etc.
        pass

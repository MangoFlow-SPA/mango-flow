"""Shared utility to bootstrap Django from app.config.py."""

import os
import sys
from pathlib import Path


_django_ready = False


def ensure_django() -> None:
    """Bootstrap Django using the project's app.config.py. Idempotent."""
    global _django_ready
    if _django_ready:
        return

    import django
    from django.conf import settings

    if settings.configured:
        _django_ready = True
        return

    # Find app.config.py in the current working directory
    project_dir = Path.cwd()
    config_file = project_dir / "app.config.py"

    if not config_file.exists():
        from rich import print as rprint

        rprint(
            "[red]Error:[/red] No app.config.py found in the current directory.\n"
            "  Run this command from your MangoFlow project root,\n"
            "  or create a project with: mango create myapp"
        )
        raise SystemExit(1)

    # Add project dir to sys.path so models/ etc. are importable
    project_dir_str = str(project_dir)
    if project_dir_str not in sys.path:
        sys.path.insert(0, project_dir_str)

    # Load the config
    from mangoflow.conf.loader import load_config
    from mangoflow.conf.settings_generator import generate_settings

    config = load_config(config_file)
    settings_dict = generate_settings(config, project_dir)

    settings.configure(**settings_dict)

    # Set the environment variable for tools that need it
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mangoflow._settings")

    django.setup()
    _django_ready = True

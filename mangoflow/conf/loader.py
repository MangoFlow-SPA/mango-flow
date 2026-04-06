"""Load app.config.py from a project directory."""

import importlib.util
from pathlib import Path
from typing import Any


def load_config(config_path: Path) -> Any:
    """Load and return the `config` object from an app.config.py file."""
    spec = importlib.util.spec_from_file_location("app_config", config_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load config from {config_path}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    if not hasattr(module, "config"):
        raise RuntimeError(
            f"app.config.py must define a 'config' variable.\n"
            f"  Example: config = Config(name='myapp')"
        )

    return module.config

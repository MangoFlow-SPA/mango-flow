"""Load app.config.py from a project directory.

Full loading sequence:
  1. Load .env files (multi-environment cascade)
  2. Execute app.config.py to get the Config object
  3. Apply MANGO_* environment variable overrides
"""

import importlib.util
from pathlib import Path
from typing import Any

from mangoflow.conf.env import load_env
from mangoflow.conf.overrides import apply_env_overrides


def load_config(config_path: Path) -> Any:
    """Load the Config object from app.config.py with env overrides applied.

    Steps:
      1. Load .env files from the project directory
      2. Import and execute app.config.py
      3. Apply MANGO_* env var overrides to the Config
    """
    project_dir = config_path.parent

    # Step 1: Load .env files
    load_env(project_dir)

    # Step 2: Execute app.config.py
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

    config = module.config

    # Step 3: Apply environment variable overrides
    apply_env_overrides(config)

    return config

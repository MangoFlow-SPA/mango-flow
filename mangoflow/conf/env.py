"""Multi-environment .env file loading for MangoFlow.

Load order (each overrides the previous):
  1. .env                — base variables, shared across environments
  2. .env.{MANGO_ENV}    — environment-specific (development, production, staging)
  3. .env.local          — local developer overrides (gitignored)

MANGO_ENV defaults to 'development' if not set.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import dotenv_values


def load_env(project_dir: Path) -> dict[str, str | None]:
    """Load environment variables from .env files with cascading priority.

    Returns a merged dict of all loaded variables. Also sets them in os.environ.
    """
    # Determine the environment
    mango_env = os.environ.get("MANGO_ENV", "development")

    # Files in priority order (lowest to highest)
    env_files = [
        project_dir / ".env",
        project_dir / f".env.{mango_env}",
        project_dir / ".env.local",
    ]

    merged: dict[str, str | None] = {}

    for env_file in env_files:
        if env_file.is_file():
            values = dotenv_values(env_file)
            merged.update(values)

    # Apply to os.environ (don't override already-set system env vars)
    for key, value in merged.items():
        if value is not None:
            os.environ.setdefault(key, value)

    return merged


def get_env(key: str, default: str | None = None) -> str | None:
    """Get an environment variable, with optional default."""
    return os.environ.get(key, default)

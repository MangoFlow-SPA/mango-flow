"""Shared test fixtures for MangoFlow tests.

IMPORTANT: Django can only be configured once per process. All integration tests
share the same Django configuration. The project_dir fixture creates temp files
but Django's TEMPLATES DIRS are overridden per-test via settings override.
"""

import os
import sys
from pathlib import Path

import pytest


@pytest.fixture
def tmp_project(tmp_path: Path) -> Path:
    """Create a minimal MangoFlow project in a temp directory."""
    project_dir = tmp_path / "testproject"
    project_dir.mkdir()

    (project_dir / "app.config.py").write_text(
        "from mangoflow import Config\n"
        "config = Config(name='testproject', debug=True, secret_key='test-secret-key')\n",
        encoding="utf-8",
    )

    (project_dir / "pages").mkdir()
    (project_dir / "pages" / "index.html").write_text("<h1>Test</h1>", encoding="utf-8")
    (project_dir / "models").mkdir()
    (project_dir / "models" / "__init__.py").write_text("", encoding="utf-8")
    (project_dir / "static").mkdir()
    (project_dir / "templates").mkdir()
    (project_dir / "components").mkdir()

    return project_dir


def _ensure_django():
    """Configure Django once for all tests."""
    import django
    from django.conf import settings

    if settings.configured:
        return

    from mangoflow.conf.config import Config
    from mangoflow.conf.settings_generator import generate_settings

    # Use CWD as base — templates are loaded by explicit path in tests
    base = Path(__file__).parent.parent
    config = Config(name="testproject", debug=True, secret_key="test-secret-for-all-tests")
    settings_dict = generate_settings(config, base)
    settings_dict["DATABASES"]["default"]["NAME"] = ":memory:"
    settings_dict["INSTALLED_APPS"].append("tests.testapp")

    settings.configure(**settings_dict)
    django.setup()


# Configure Django at import time so all tests share the same settings
_ensure_django()

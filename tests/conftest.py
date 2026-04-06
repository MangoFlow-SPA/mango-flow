"""Shared test fixtures for MangoFlow tests."""

import os
import tempfile
from pathlib import Path

import pytest


@pytest.fixture
def tmp_project(tmp_path: Path) -> Path:
    """Create a minimal MangoFlow project in a temp directory."""
    project_dir = tmp_path / "testproject"
    project_dir.mkdir()

    # Minimal app.config.py
    (project_dir / "app.config.py").write_text(
        "from mangoflow import Config\n"
        "config = Config(name='testproject', debug=True, secret_key='test-secret-key')\n",
        encoding="utf-8",
    )

    # Minimal pages/
    (project_dir / "pages").mkdir()
    (project_dir / "pages" / "index.html").write_text(
        "<h1>Test</h1>",
        encoding="utf-8",
    )

    # Required dirs
    (project_dir / "models").mkdir()
    (project_dir / "models" / "__init__.py").write_text("", encoding="utf-8")
    (project_dir / "static").mkdir()
    (project_dir / "templates").mkdir()
    (project_dir / "components").mkdir()

    return project_dir

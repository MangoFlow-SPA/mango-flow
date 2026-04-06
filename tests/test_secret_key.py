"""Tests for secret key management."""

import pytest
from pathlib import Path

from mangoflow.conf.secret_key import resolve_secret_key


def test_auto_dev_generates_key(tmp_path):
    """secret_key='auto' in dev should generate and persist a key."""
    key = resolve_secret_key("auto", debug=True, project_dir=tmp_path)
    assert len(key) == 50
    assert (tmp_path / ".mango" / "secret_key").exists()


def test_auto_dev_reuses_key(tmp_path):
    """Subsequent calls with 'auto' in dev should return the same key."""
    key1 = resolve_secret_key("auto", debug=True, project_dir=tmp_path)
    key2 = resolve_secret_key("auto", debug=True, project_dir=tmp_path)
    assert key1 == key2


def test_auto_prod_raises(tmp_path):
    """secret_key='auto' in production should raise an error."""
    with pytest.raises(RuntimeError, match="not allowed in production"):
        resolve_secret_key("auto", debug=False, project_dir=tmp_path)


def test_explicit_key_returned():
    """An explicit secret key should be returned as-is."""
    key = resolve_secret_key("my-explicit-key", debug=True, project_dir=Path("/tmp"))
    assert key == "my-explicit-key"


def test_explicit_key_prod():
    """An explicit secret key should work in production."""
    key = resolve_secret_key("prod-key-123", debug=False, project_dir=Path("/tmp"))
    assert key == "prod-key-123"

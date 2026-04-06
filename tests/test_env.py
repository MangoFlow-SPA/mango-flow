"""Tests for .env multi-environment loading and MANGO_* overrides."""

import os
from pathlib import Path

import pytest

from mangoflow.conf.config import Config
from mangoflow.conf.env import load_env
from mangoflow.conf.overrides import apply_env_overrides
from mangoflow.conf.loader import load_config


class TestEnvLoading:
    """Tests for .env file cascade."""

    def test_loads_base_env(self, tmp_path):
        """Should load .env file."""
        (tmp_path / ".env").write_text("MY_VAR=hello\n", encoding="utf-8")

        result = load_env(tmp_path)
        assert result["MY_VAR"] == "hello"

    def test_env_cascade_priority(self, tmp_path):
        """.env.local should override .env."""
        (tmp_path / ".env").write_text("APP_NAME=base\nONLY_BASE=yes\n", encoding="utf-8")
        (tmp_path / ".env.local").write_text("APP_NAME=local\n", encoding="utf-8")

        result = load_env(tmp_path)
        assert result["APP_NAME"] == "local"  # .env.local wins
        assert result["ONLY_BASE"] == "yes"  # Only in .env, still loaded

    def test_env_environment_specific(self, tmp_path, monkeypatch):
        """.env.production should load when MANGO_ENV=production."""
        monkeypatch.setenv("MANGO_ENV", "production")
        (tmp_path / ".env").write_text("DB=dev_db\n", encoding="utf-8")
        (tmp_path / ".env.production").write_text("DB=prod_db\n", encoding="utf-8")

        result = load_env(tmp_path)
        assert result["DB"] == "prod_db"

    def test_env_full_cascade(self, tmp_path, monkeypatch):
        """Full cascade: .env < .env.staging < .env.local."""
        monkeypatch.setenv("MANGO_ENV", "staging")
        (tmp_path / ".env").write_text("A=1\nB=1\nC=1\n", encoding="utf-8")
        (tmp_path / ".env.staging").write_text("B=2\nC=2\n", encoding="utf-8")
        (tmp_path / ".env.local").write_text("C=3\n", encoding="utf-8")

        result = load_env(tmp_path)
        assert result["A"] == "1"  # Only in .env
        assert result["B"] == "2"  # .env.staging overrides .env
        assert result["C"] == "3"  # .env.local overrides all

    def test_missing_env_files_no_error(self, tmp_path):
        """Should not crash if .env files don't exist."""
        result = load_env(tmp_path)
        assert result == {}

    def test_env_sets_os_environ(self, tmp_path, monkeypatch):
        """Loaded vars should be available in os.environ."""
        # Clear any existing value
        monkeypatch.delenv("TEST_UNIQUE_VAR_12345", raising=False)
        (tmp_path / ".env").write_text("TEST_UNIQUE_VAR_12345=from_env\n", encoding="utf-8")

        load_env(tmp_path)
        assert os.environ.get("TEST_UNIQUE_VAR_12345") == "from_env"

    def test_env_does_not_override_system_vars(self, tmp_path, monkeypatch):
        """System env vars should NOT be overridden by .env files."""
        monkeypatch.setenv("ALREADY_SET", "system_value")
        (tmp_path / ".env").write_text("ALREADY_SET=env_value\n", encoding="utf-8")

        load_env(tmp_path)
        assert os.environ["ALREADY_SET"] == "system_value"


class TestEnvOverrides:
    """Tests for MANGO_* environment variable overrides on Config."""

    def test_override_debug(self, monkeypatch):
        """MANGO_DEBUG=false should set config.debug to False."""
        monkeypatch.setenv("MANGO_DEBUG", "false")
        config = Config(debug=True)
        apply_env_overrides(config)
        assert config.debug is False

    def test_override_debug_true(self, monkeypatch):
        """MANGO_DEBUG=true should set config.debug to True."""
        monkeypatch.setenv("MANGO_DEBUG", "true")
        config = Config(debug=False)
        apply_env_overrides(config)
        assert config.debug is True

    def test_override_secret_key(self, monkeypatch):
        """MANGO_SECRET_KEY should override secret_key."""
        monkeypatch.setenv("MANGO_SECRET_KEY", "production-secret")
        config = Config(secret_key="auto")
        apply_env_overrides(config)
        assert config.secret_key == "production-secret"

    def test_override_database_url(self, monkeypatch):
        """MANGO_DATABASE_URL should override config.database.url."""
        monkeypatch.setenv("MANGO_DATABASE_URL", "postgresql://user:pass@host/db")
        config = Config()
        apply_env_overrides(config)
        assert config.database.url == "postgresql://user:pass@host/db"

    def test_override_database_port(self, monkeypatch):
        """MANGO_DATABASE_PORT should be cast to int."""
        monkeypatch.setenv("MANGO_DATABASE_PORT", "5432")
        config = Config()
        apply_env_overrides(config)
        assert config.database.port == 5432
        assert isinstance(config.database.port, int)

    def test_override_cache_timeout(self, monkeypatch):
        """MANGO_CACHE_TIMEOUT should be cast to int."""
        monkeypatch.setenv("MANGO_CACHE_TIMEOUT", "600")
        config = Config()
        apply_env_overrides(config)
        assert config.cache.timeout == 600

    def test_override_allowed_hosts_list(self, monkeypatch):
        """MANGO_SECURITY_ALLOWED_HOSTS should be split as comma-separated list."""
        monkeypatch.setenv("MANGO_SECURITY_ALLOWED_HOSTS", "example.com, api.example.com")
        config = Config()
        apply_env_overrides(config)
        assert config.security.allowed_hosts == ["example.com", "api.example.com"]

    def test_no_override_when_env_not_set(self):
        """Config should remain unchanged when no MANGO_* vars are set."""
        config = Config(name="myapp", debug=True, secret_key="my-key")
        # Clean environment - no MANGO_* should be set in test env normally
        apply_env_overrides(config)
        assert config.name == "myapp"
        assert config.secret_key == "my-key"


class TestFullLoadConfig:
    """Integration tests for the full config loading pipeline."""

    def test_load_config_basic(self, tmp_path):
        """load_config should read app.config.py and return a Config."""
        (tmp_path / "app.config.py").write_text(
            "from mangoflow import Config\n"
            "config = Config(name='testapp', debug=True, secret_key='test-key')\n",
            encoding="utf-8",
        )
        config = load_config(tmp_path / "app.config.py")
        assert config.name == "testapp"
        assert config.debug is True

    def test_load_config_with_env_override(self, tmp_path, monkeypatch):
        """MANGO_* vars should override values from app.config.py."""
        (tmp_path / "app.config.py").write_text(
            "from mangoflow import Config\n"
            "config = Config(name='testapp', debug=True, secret_key='dev-key')\n",
            encoding="utf-8",
        )
        monkeypatch.setenv("MANGO_SECRET_KEY", "prod-key-from-env")

        config = load_config(tmp_path / "app.config.py")
        assert config.secret_key == "prod-key-from-env"

    def test_load_config_with_dotenv(self, tmp_path, monkeypatch):
        """Values from .env file should apply via overrides."""
        (tmp_path / "app.config.py").write_text(
            "from mangoflow import Config\n"
            "config = Config(name='testapp', secret_key='auto')\n",
            encoding="utf-8",
        )
        (tmp_path / ".env").write_text(
            "MANGO_SECRET_KEY=from-dotenv-file\n",
            encoding="utf-8",
        )
        # Ensure no prior env var
        monkeypatch.delenv("MANGO_SECRET_KEY", raising=False)

        config = load_config(tmp_path / "app.config.py")
        assert config.secret_key == "from-dotenv-file"

    def test_load_config_missing_config_var(self, tmp_path):
        """Should raise if app.config.py doesn't define 'config'."""
        (tmp_path / "app.config.py").write_text("x = 42\n", encoding="utf-8")

        with pytest.raises(RuntimeError, match="must define a 'config' variable"):
            load_config(tmp_path / "app.config.py")

    def test_load_config_with_database(self, tmp_path):
        """Config with nested Database should load correctly."""
        (tmp_path / "app.config.py").write_text(
            "from mangoflow import Config\n"
            "config = Config(\n"
            "    name='dbtest',\n"
            "    secret_key='test',\n"
            "    database=Config.Database(engine='postgresql', name='mydb', host='localhost', port=5432),\n"
            ")\n",
            encoding="utf-8",
        )
        config = load_config(tmp_path / "app.config.py")
        assert config.database.engine == "postgresql"
        assert config.database.name == "mydb"
        assert config.database.port == 5432

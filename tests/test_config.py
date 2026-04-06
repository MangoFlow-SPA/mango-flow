"""Tests for the MangoFlow configuration system."""

from pathlib import Path

from mangoflow.conf.config import Config
from mangoflow.conf.settings_generator import generate_settings


def test_default_config():
    """Config with defaults should be valid."""
    config = Config()
    assert config.name == "mangoflow_project"
    assert config.debug is True
    assert config.secret_key == "auto"
    assert config.database.engine == "sqlite"


def test_custom_config():
    """Config with custom values should preserve them."""
    config = Config(
        name="myapp",
        debug=False,
        secret_key="my-secret",
        database=Config.Database(engine="postgresql", name="mydb", host="localhost", port=5432),
    )
    assert config.name == "myapp"
    assert config.debug is False
    assert config.database.engine == "postgresql"
    assert config.database.port == 5432


def test_settings_generation(tmp_path):
    """generate_settings should produce a valid Django settings dict."""
    config = Config(name="testapp", debug=True, secret_key="test-key-12345")
    settings = generate_settings(config, tmp_path)

    assert settings["DEBUG"] is True
    assert settings["SECRET_KEY"] == "test-key-12345"
    assert settings["ROOT_URLCONF"] == "mangoflow.core._urls"
    assert "mangoflow" in settings["INSTALLED_APPS"]
    assert settings["LANGUAGE_CODE"] == "en"
    assert settings["TIME_ZONE"] == "UTC"


def test_settings_database_sqlite(tmp_path):
    """SQLite database should default to db.sqlite3 in project dir."""
    config = Config(database=Config.Database(engine="sqlite"))
    settings = generate_settings(config, tmp_path)

    db = settings["DATABASES"]["default"]
    assert db["ENGINE"] == "django.db.backends.sqlite3"
    assert "db.sqlite3" in db["NAME"]


def test_settings_database_postgresql(tmp_path):
    """PostgreSQL database config should map correctly."""
    config = Config(
        database=Config.Database(
            engine="postgresql", name="mydb", host="localhost", port=5432, user="admin"
        )
    )
    settings = generate_settings(config, tmp_path)

    db = settings["DATABASES"]["default"]
    assert db["ENGINE"] == "django.db.backends.postgresql"
    assert db["NAME"] == "mydb"
    assert db["HOST"] == "localhost"
    assert db["PORT"] == 5432


def test_settings_database_url(tmp_path):
    """Database URL should be parsed correctly."""
    config = Config(
        database=Config.Database(url="postgresql://admin:pass@db-host:5432/proddb")
    )
    settings = generate_settings(config, tmp_path)

    db = settings["DATABASES"]["default"]
    assert db["ENGINE"] == "django.db.backends.postgresql"
    assert db["NAME"] == "proddb"
    assert db["HOST"] == "db-host"
    assert db["PORT"] == 5432
    assert db["USER"] == "admin"


def test_settings_extra_apps(tmp_path):
    """INSTALLED_APPS_EXTRA should be appended."""
    config = Config(
        django_settings={"INSTALLED_APPS_EXTRA": ["django_extensions", "debug_toolbar"]}
    )
    settings = generate_settings(config, tmp_path)

    assert "django_extensions" in settings["INSTALLED_APPS"]
    assert "debug_toolbar" in settings["INSTALLED_APPS"]


def test_settings_template_dirs(tmp_path):
    """Template dirs should include pages/, components/, templates/."""
    config = Config()
    settings = generate_settings(config, tmp_path)

    dirs = settings["TEMPLATES"][0]["DIRS"]
    assert str(tmp_path / "pages") in dirs
    assert str(tmp_path / "components") in dirs
    assert str(tmp_path / "templates") in dirs

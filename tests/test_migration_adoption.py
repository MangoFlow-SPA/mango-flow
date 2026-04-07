"""Tests for the Migration & Adoption sprint."""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from mangoflow.cli import app


runner = CliRunner()


# ── mango migrate-project ──


class TestMigrateProject:
    def test_no_django_project_fails(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)

        result = runner.invoke(app, ["migrate-project"])
        assert result.exit_code != 0
        assert "No Django project detected" in result.output or "Error" in result.output

    def test_creates_mangoflow_structure(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)

        # Create a fake Django project
        (tmp_path / "manage.py").write_text("#!/usr/bin/env python\n", encoding="utf-8")
        proj = tmp_path / "myproject"
        proj.mkdir()
        (proj / "__init__.py").write_text("", encoding="utf-8")
        (proj / "settings.py").write_text(
            'INSTALLED_APPS = []\nROOT_URLCONF = "myproject.urls"\n',
            encoding="utf-8",
        )
        (proj / "urls.py").write_text("urlpatterns = []\n", encoding="utf-8")

        result = runner.invoke(app, ["migrate-project", "--structure-only"])
        assert result.exit_code == 0

        assert (tmp_path / "pages").is_dir()
        assert (tmp_path / "components").is_dir()
        assert (tmp_path / "actions").is_dir()
        assert (tmp_path / "stores").is_dir()
        assert (tmp_path / "app.config.py").is_file()
        assert (tmp_path / "pages" / "__layout.html").is_file()

    def test_app_config_contains_extra_urlpatterns(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)

        (tmp_path / "manage.py").write_text("", encoding="utf-8")
        proj = tmp_path / "testproj"
        proj.mkdir()
        (proj / "settings.py").write_text(
            'ROOT_URLCONF = "testproj.urls"\n', encoding="utf-8"
        )
        (proj / "urls.py").write_text("urlpatterns = []\n", encoding="utf-8")

        runner.invoke(app, ["migrate-project", "--structure-only"])

        config_content = (tmp_path / "app.config.py").read_text()
        assert "extra_urlpatterns" in config_content
        assert "testproj" in config_content


# ── mango eject ──


class TestEject:
    def test_eject_command_exists(self):
        result = runner.invoke(app, ["eject", "--help"])
        assert result.exit_code == 0
        assert "Django" in result.output or "convert" in result.output.lower()


# ── mango upgrade ──


class TestUpgrade:
    def test_upgrade_no_issues(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)

        result = runner.invoke(app, ["upgrade", "--check"])
        assert result.exit_code == 0
        # No deprecations in v0.1.0
        assert "up to date" in result.output.lower() or "no deprecated" in result.output.lower()


# ── mango generate ──


class TestGenerateComponent:
    def test_creates_component_file(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)

        result = runner.invoke(app, ["generate", "component", "ui/badge", "--props", "label,variant"])
        assert result.exit_code == 0

        comp = tmp_path / "components" / "ui" / "badge.html"
        assert comp.is_file()
        content = comp.read_text()
        assert "{% prop label %}" in content
        assert "{% prop variant %}" in content


class TestGenerateAction:
    def test_creates_action_file(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)

        result = runner.invoke(app, ["generate", "action", "blog/create_post"])
        assert result.exit_code == 0

        action_file = tmp_path / "actions" / "blog.py"
        assert action_file.is_file()
        content = action_file.read_text()
        assert "@action" in content
        assert "def create_post" in content

    def test_action_with_auth(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)

        result = runner.invoke(app, ["generate", "action", "secret/admin_only", "--auth"])
        assert result.exit_code == 0

        content = (tmp_path / "actions" / "secret.py").read_text()
        assert "auth_required=True" in content


class TestGenerateModel:
    def test_creates_model_file(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)

        result = runner.invoke(
            app,
            ["generate", "model", "Post", "--fields", "title:char,content:text,published:bool"],
        )
        assert result.exit_code == 0

        model_file = tmp_path / "models" / "post.py"
        assert model_file.is_file()
        content = model_file.read_text()
        assert "class Post(models.Model)" in content
        assert "CharField" in content
        assert "TextField" in content
        assert "BooleanField" in content


class TestGenerateStore:
    def test_creates_store_file(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)

        result = runner.invoke(app, ["generate", "store", "cart"])
        assert result.exit_code == 0

        store_file = tmp_path / "stores" / "cart.py"
        assert store_file.is_file()
        content = store_file.read_text()
        assert "@store" in content
        assert "@persist" in content
        assert "class CartStore" in content


class TestGeneratePlugin:
    def test_creates_plugin_package(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)

        result = runner.invoke(app, ["generate", "plugin", "myextension"])
        assert result.exit_code == 0

        plugin_dir = tmp_path / "myextension"
        assert plugin_dir.is_dir()
        assert (plugin_dir / "__init__.py").is_file()
        assert (plugin_dir / "plugin.py").is_file()

        plugin_content = (plugin_dir / "plugin.py").read_text()
        assert "class MyextensionPlugin(Plugin)" in plugin_content


# ── CLI Commands Available ──


class TestCLIRegistration:
    def test_migrate_project_command_exists(self):
        result = runner.invoke(app, ["--help"])
        assert "migrate-project" in result.output

    def test_eject_command_exists(self):
        result = runner.invoke(app, ["--help"])
        assert "eject" in result.output

    def test_upgrade_command_exists(self):
        result = runner.invoke(app, ["--help"])
        assert "upgrade" in result.output

    def test_generate_subcommands(self):
        result = runner.invoke(app, ["generate", "--help"])
        assert "component" in result.output
        assert "action" in result.output
        assert "model" in result.output
        assert "store" in result.output
        assert "plugin" in result.output

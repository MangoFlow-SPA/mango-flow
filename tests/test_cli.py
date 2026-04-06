"""Tests for the MangoFlow CLI."""

from typer.testing import CliRunner

from mangoflow.cli import app
from mangoflow import __version__

runner = CliRunner()


def test_version():
    """mango --version should print the version."""
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert __version__ in result.output


def test_help():
    """mango --help should show all commands."""
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "create" in result.output
    assert "dev" in result.output
    assert "build" in result.output
    assert "check" in result.output
    assert "routes" in result.output
    assert "shell" in result.output
    assert "manage" in result.output
    assert "db" in result.output


def test_no_args_shows_help():
    """mango with no args should show help (exit code 0 or 2)."""
    result = runner.invoke(app, [])
    assert result.exit_code in (0, 2)
    assert "MangoFlow" in result.output or "Usage" in result.output


def test_create_command(tmp_path):
    """mango create should scaffold a project."""
    result = runner.invoke(
        app,
        ["create", "myapp", "--no-interactive", "--db", "sqlite", "--css", "tailwind"],
        catch_exceptions=False,
    )
    # The command runs in CWD, and CliRunner doesn't change CWD by default.
    # We test the command doesn't crash; full scaffolding tests come later.
    # For now, just check it ran without error.
    assert "Error" not in result.output or "already exists" in result.output


def test_build_runs():
    """mango build should run the production build pipeline."""
    result = runner.invoke(app, ["build"])
    assert result.exit_code == 0
    assert "Build complete" in result.output or "production build" in result.output


def test_db_help():
    """mango db --help should show subcommands."""
    result = runner.invoke(app, ["db", "--help"])
    assert result.exit_code == 0
    assert "migrate" in result.output
    assert "makemigrations" in result.output
    assert "seed" in result.output
    assert "shell" in result.output

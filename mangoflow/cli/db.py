"""mango db — database operations (migrate, makemigrations, seed, shell)."""

from typing import Optional

import typer
from rich import print as rprint


def migrate(
    app_label: Optional[str] = typer.Argument(None, help="App label to migrate."),
    migration_name: Optional[str] = typer.Argument(None, help="Migration name to target."),
) -> None:
    """Apply database migrations."""
    from mangoflow.cli._django import ensure_django

    ensure_django()

    from django.core.management import call_command

    args = [a for a in [app_label, migration_name] if a is not None]
    call_command("migrate", *args)


def makemigrations(
    app_label: Optional[str] = typer.Argument(None, help="App label to create migrations for."),
    name: Optional[str] = typer.Option(None, "--name", "-n", help="Migration name."),
) -> None:
    """Create new database migrations."""
    from mangoflow.cli._django import ensure_django

    ensure_django()

    from django.core.management import call_command

    kwargs = {}
    if name:
        kwargs["name"] = name
    args = [app_label] if app_label else []
    call_command("makemigrations", *args, **kwargs)


def seed(
    file: Optional[str] = typer.Option(None, "--file", "-f", help="Fixture file to load."),
    fixture: Optional[str] = typer.Option(None, "--fixture", help="Named fixture to load."),
) -> None:
    """Load initial data from fixtures."""
    from mangoflow.cli._django import ensure_django

    ensure_django()

    from django.core.management import call_command

    if file:
        call_command("loaddata", file)
    elif fixture:
        call_command("loaddata", fixture)
    else:
        rprint("[yellow]Specify --file or --fixture to load data.[/yellow]")
        raise typer.Exit(1)


def db_shell() -> None:
    """Launch the database shell."""
    from mangoflow.cli._django import ensure_django

    ensure_django()

    from django.core.management import call_command

    call_command("dbshell")

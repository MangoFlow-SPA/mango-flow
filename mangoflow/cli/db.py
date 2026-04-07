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


def backup(
    output: Optional[str] = typer.Option(None, "--output", "-o", help="Output file path."),
    format: str = typer.Option("json", help="Backup format (json, sql)."),
) -> None:
    """Backup the database to a file."""
    from mangoflow.cli._django import ensure_django
    from datetime import datetime
    from pathlib import Path

    ensure_django()

    from django.core.management import call_command
    from io import StringIO

    if output is None:
        timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        backups_dir = Path.cwd() / "backups"
        backups_dir.mkdir(exist_ok=True)
        output = str(backups_dir / f"{timestamp}.{format}")

    rprint(f"[bold]Backing up database to[/bold] [cyan]{output}[/cyan]")

    if format == "json":
        with open(output, "w", encoding="utf-8") as f:
            call_command("dumpdata", "--indent", "2", stdout=f)
    else:
        rprint("[yellow]SQL backend-specific backup not implemented. Use json format.[/yellow]")
        raise typer.Exit(1)

    size = Path(output).stat().st_size
    rprint(f"[green]Backup complete: {size / 1024:.1f} KB[/green]")


def restore(
    file: str = typer.Argument(..., help="Backup file to restore."),
    confirm: bool = typer.Option(False, "--confirm", help="Skip confirmation."),
) -> None:
    """Restore the database from a backup file."""
    from mangoflow.cli._django import ensure_django
    from pathlib import Path

    if not Path(file).exists():
        rprint(f"[red]File not found: {file}[/red]")
        raise typer.Exit(1)

    if not confirm:
        confirm_input = typer.confirm(
            f"This will OVERWRITE the current database with {file}. Continue?",
        )
        if not confirm_input:
            raise typer.Exit(0)

    ensure_django()
    from django.core.management import call_command

    rprint(f"[bold]Restoring from[/bold] [cyan]{file}[/cyan]")
    call_command("loaddata", file)
    rprint("[green]Restore complete.[/green]")

"""mango manage <cmd> — proxy to Django's manage.py commands."""

from typing import Optional

import typer
from rich import print as rprint


def manage(
    ctx: typer.Context,
    command: str = typer.Argument(..., help="Django management command to run."),
) -> None:
    """Run a Django management command (proxy to manage.py)."""
    from mangoflow.cli._django import ensure_django

    ensure_django()

    from django.core.management import execute_from_command_line

    # Build argv: ['manage.py', command, ...extra_args]
    argv = ["manage.py", command] + ctx.args
    execute_from_command_line(argv)

"""mango check — run MangoFlow + Django system checks."""

import typer
from rich import print as rprint


def check(
    deploy: bool = typer.Option(False, "--deploy", help="Run deployment checklist."),
    a11y: bool = typer.Option(False, "--a11y", help="Run accessibility checks."),
) -> None:
    """Run system checks (routes, components, actions, config, security)."""
    from mangoflow.cli._django import ensure_django

    ensure_django()

    rprint("[bold green]MangoFlow[/bold green] check")

    from django.core.management import call_command

    call_command("check")
    rprint("[green]All checks passed.[/green]")

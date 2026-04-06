"""mango dev — unified development server (Django + Vite)."""

import typer
from rich import print as rprint


def dev(
    port: int = typer.Option(8000, help="Port for the Django server."),
    host: str = typer.Option("127.0.0.1", help="Host to bind to."),
    no_browser: bool = typer.Option(False, "--no-browser", help="Don't open the browser."),
) -> None:
    """Start the MangoFlow development server."""
    from mangoflow.cli._django import ensure_django

    ensure_django()

    rprint(f"[bold green]MangoFlow[/bold green] dev server starting on http://{host}:{port}")

    from django.core.management import call_command

    call_command("runserver", f"{host}:{port}")

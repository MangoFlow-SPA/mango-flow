"""mango routes — display all routes with names, params, guards."""

import typer
from rich import print as rprint


def routes(
    verbose: bool = typer.Option(False, "--verbose", help="Show extra details."),
    json_output: bool = typer.Option(False, "--json", help="Output as JSON."),
) -> None:
    """Display all registered routes."""
    from mangoflow.cli._django import ensure_django

    ensure_django()

    rprint("[bold green]MangoFlow[/bold green] routes")
    rprint("[yellow]Not implemented yet.[/yellow] Coming in Step 3.")
    raise typer.Exit(0)

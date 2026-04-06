"""mango build — production build (Vite + collectstatic + manifest)."""

import typer
from rich import print as rprint


def build(
    analyze: bool = typer.Option(False, "--analyze", help="Show bundle treemap."),
    no_minify: bool = typer.Option(False, "--no-minify", help="Skip minification."),
) -> None:
    """Build the project for production."""
    rprint("[bold green]MangoFlow[/bold green] build")
    rprint("[yellow]Not implemented yet.[/yellow] Coming in Step 8.")
    raise typer.Exit(0)

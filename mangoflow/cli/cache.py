"""mango cache — cache management commands."""

import typer
from rich import print as rprint
from rich.table import Table


def cache_stats() -> None:
    """Show cache statistics."""
    from mangoflow.cli._django import ensure_django

    ensure_django()

    from mangoflow.core.cache.backend import get_cache_stats

    stats = get_cache_stats()

    table = Table(title="Cache Statistics")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")

    for key, value in stats.items():
        table.add_row(key, str(value))

    rprint(table)


def cache_clear(
    pattern: str = typer.Option("", "--pattern", help="Key pattern to clear (e.g., 'query:*')."),
    all_keys: bool = typer.Option(False, "--all", help="Clear all MangoFlow cache entries."),
) -> None:
    """Clear cache entries."""
    from mangoflow.cli._django import ensure_django

    ensure_django()

    from django.core.cache import cache

    if all_keys:
        cache.clear()
        rprint("[green]All cache entries cleared.[/green]")
    elif pattern:
        rprint(f"[yellow]Pattern-based clearing not supported by all backends.[/yellow]")
        rprint("Use --all to clear everything.")
    else:
        rprint("[yellow]Specify --pattern or --all.[/yellow]")

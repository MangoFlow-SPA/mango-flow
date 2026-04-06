"""mango routes — display all routes with names, params, guards."""

from pathlib import Path

import typer
from rich import print as rprint
from rich.table import Table


def routes(
    verbose: bool = typer.Option(False, "--verbose", help="Show extra details."),
    json_output: bool = typer.Option(False, "--json", help="Output as JSON."),
) -> None:
    """Display all registered routes."""
    from mangoflow.cli._django import ensure_django

    ensure_django()

    from django.conf import settings
    from mangoflow.core.router.scanner import scan_pages
    from mangoflow.core.router.naming import assign_names, get_full_name
    from mangoflow.core.router.conflicts import sort_by_priority

    project_dir = Path(settings.MANGOFLOW_PROJECT_DIR)
    pages_dir = project_dir / "pages"

    route_nodes = scan_pages(pages_dir)

    if not route_nodes:
        rprint("[yellow]No routes found.[/yellow] Create pages in the pages/ directory.")
        raise typer.Exit(0)

    assign_names(route_nodes)
    route_nodes = sort_by_priority(route_nodes)

    if json_output:
        import json

        data = [
            {
                "name": get_full_name(r),
                "url": f"/{r.url_pattern}",
                "params": [{"name": p.name, "type": p.type} for p in r.params],
                "guards": [str(g) for g in r.guards],
                "file": r.relative_path,
            }
            for r in route_nodes
        ]
        rprint(json.dumps(data, indent=2))
        raise typer.Exit(0)

    table = Table(title="MangoFlow Routes", show_lines=False)
    table.add_column("Name", style="cyan", no_wrap=True)
    table.add_column("URL", style="green")
    table.add_column("Params", style="yellow")
    table.add_column("Guard", style="red")

    if verbose:
        table.add_column("File", style="dim")
        table.add_column("Layouts", style="dim")

    for route in route_nodes:
        full_name = get_full_name(route)
        url = f"/{route.url_pattern}" if route.url_pattern else "/"
        params = ", ".join(f"{p.name}:{p.type}" for p in route.params)
        guard_names = ", ".join(g.stem for g in route.guards) if route.guards else ""

        row = [full_name, url, params, guard_names]
        if verbose:
            row.append(route.relative_path)
            row.append(str(len(route.layouts)))

        table.add_row(*row)

    rprint(table)

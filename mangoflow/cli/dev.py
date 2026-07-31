"""mango dev — unified development server.

Launches the Django development server with MangoFlow auto-reload.
In the future (when Vite integration is full), this will also launch
Vite dev server in parallel for HMR on JS/CSS.
"""


import typer
from rich import print as rprint
from rich.panel import Panel


def dev(
    port: int = typer.Option(8000, help="Port for the Django server."),
    host: str = typer.Option("127.0.0.1", help="Host to bind to."),
    no_browser: bool = typer.Option(False, "--no-browser", help="Don't open the browser."),
) -> None:
    """Start the MangoFlow development server."""
    from mangoflow.cli._django import ensure_django

    ensure_django()

    from mangoflow import __version__

    rprint(Panel.fit(
        f"[bold green]MangoFlow[/bold green] v{__version__}\n"
        f"Server running at [cyan]http://{host}:{port}[/cyan]\n"
        f"Press [bold]Ctrl+C[/bold] to stop",
        border_style="green",
    ))

    # Show routes summary
    _print_routes_summary()

    # Template/asset watcher → HMR events on /_mango/hmr (needs watchdog)
    _start_hmr_watcher()

    from django.core.management import call_command

    call_command("runserver", f"{host}:{port}", use_reloader=True, verbosity=1)


def _start_hmr_watcher() -> None:
    from pathlib import Path

    from django.conf import settings

    try:
        from mangoflow.core.devtools.hmr import start_watcher

        observer = start_watcher(Path(settings.MANGOFLOW_PROJECT_DIR))
        if observer is not None:
            rprint("  [dim]HMR: watching pages/, components/, templates/, static/[/dim]\n")
        else:
            rprint("  [dim]HMR: off (pip install watchdog to enable)[/dim]\n")
    except Exception:
        pass


def _print_routes_summary() -> None:
    """Print a compact summary of registered routes."""
    from django.conf import settings
    from pathlib import Path

    try:
        from mangoflow.core.router.scanner import scan_pages
        from mangoflow.core.router.naming import assign_names, get_full_name

        project_dir = Path(settings.MANGOFLOW_PROJECT_DIR)
        pages_dir = project_dir / "pages"
        routes = scan_pages(pages_dir)

        if routes:
            assign_names(routes)
            rprint(f"\n  [dim]{len(routes)} route(s) registered:[/dim]")
            for route in routes[:8]:
                url = f"/{route.url_pattern}" if route.url_pattern else "/"
                name = get_full_name(route)
                rprint(f"    [cyan]{name:<25}[/cyan] [green]{url}[/green]")
            if len(routes) > 8:
                rprint(f"    [dim]... and {len(routes) - 8} more (run mango routes)[/dim]")
            rprint()
    except Exception:
        pass

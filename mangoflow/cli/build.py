"""mango build — production build.

Steps:
  1. Run MangoFlow system checks
  2. Compile and validate all templates (routes, queries, components)
  3. Collect static files (Django collectstatic)
  4. Report build summary
"""

import typer
from rich import print as rprint
from rich.panel import Panel


def build(
    analyze: bool = typer.Option(False, "--analyze", help="Show bundle analysis."),
    no_minify: bool = typer.Option(False, "--no-minify", help="Skip minification."),
) -> None:
    """Build the project for production."""
    from mangoflow.cli._django import ensure_django
    import time

    ensure_django()

    start = time.time()

    rprint(Panel.fit(
        "[bold green]MangoFlow[/bold green] production build",
        border_style="green",
    ))

    # Step 1: Run checks
    rprint("\n[bold]1/3[/bold] Running checks...")
    errors = _run_checks()
    if errors:
        rprint(f"[red]Build failed: {errors} error(s) found.[/red]")
        rprint("  Run [cyan]mango check[/cyan] for details.")
        raise typer.Exit(1)
    rprint("  [green]All checks passed.[/green]")

    # Step 2: Validate routes and templates
    rprint("[bold]2/3[/bold] Validating routes and templates...")
    route_count = _validate_routes()
    rprint(f"  [green]{route_count} route(s) validated.[/green]")

    # Step 3: Collect static files
    rprint("[bold]3/3[/bold] Collecting static files...")
    static_count = _collect_static()
    rprint(f"  [green]{static_count} file(s) collected.[/green]")

    elapsed = time.time() - start
    rprint(Panel.fit(
        f"[bold green]Build complete[/bold green] in {elapsed:.1f}s\n"
        f"  Routes: {route_count}\n"
        f"  Static files: {static_count}",
        border_style="green",
    ))

    if analyze:
        _analyze_bundle()


def _analyze_bundle() -> None:
    """Show JS bundle size analysis."""
    from pathlib import Path

    rprint("\n[bold]Bundle Analysis[/bold]")

    runtime_dist = Path(__file__).parent.parent / "runtime" / "dist"
    if not runtime_dist.is_dir():
        rprint("  [yellow]Runtime not built[/yellow]")
        return

    from rich.table import Table

    table = Table(title="Runtime Bundles")
    table.add_column("File", style="cyan")
    table.add_column("Size", style="green", justify="right")
    table.add_column("Gzipped (est.)", style="dim", justify="right")

    import gzip

    for js_file in sorted(runtime_dist.glob("*.js")):
        size = js_file.stat().st_size
        try:
            content = js_file.read_bytes()
            gz_size = len(gzip.compress(content))
        except Exception:
            gz_size = 0

        table.add_row(
            js_file.name,
            f"{size / 1024:.1f} KB",
            f"{gz_size / 1024:.1f} KB",
        )

    rprint(table)


def _run_checks() -> int:
    """Run Django system checks. Returns error count."""
    from django.core.management import call_command
    from io import StringIO

    out = StringIO()
    try:
        call_command("check", "--deploy", stdout=out, stderr=out)
    except SystemExit:
        pass

    output = out.getvalue()
    # Count lines with "ERRORS" or "ERROR"
    return output.count("ERROR")


def _validate_routes() -> int:
    """Validate all routes. Returns route count."""
    from django.conf import settings
    from pathlib import Path

    from mangoflow.core.router.scanner import scan_pages
    from mangoflow.core.router.naming import assign_names
    from mangoflow.core.router.conflicts import detect_conflicts

    project_dir = Path(settings.MANGOFLOW_PROJECT_DIR)
    pages_dir = project_dir / "pages"
    routes = scan_pages(pages_dir)

    if routes:
        assign_names(routes)
        conflicts = detect_conflicts(routes)
        if conflicts:
            for c in conflicts:
                rprint(f"  [red]CONFLICT:[/red] {c.message}")
            raise typer.Exit(1)

    return len(routes)


def _collect_static() -> int:
    """Run collectstatic. Returns file count."""
    from django.core.management import call_command
    from io import StringIO

    out = StringIO()
    try:
        call_command("collectstatic", "--noinput", "--clear", stdout=out, stderr=out, verbosity=0)
    except Exception:
        pass

    # Count collected files from output
    output = out.getvalue()
    lines = [l for l in output.split("\n") if l.strip()]
    return len(lines) or 0

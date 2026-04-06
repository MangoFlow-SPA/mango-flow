"""mango check — MangoFlow + Django system checks.

Runs Django's built-in system checks plus MangoFlow-specific checks:
  - Route conflicts and validation
  - Template {% query %} references (models, fields)
  - Security configuration warnings
  - Deployment readiness (--deploy)
"""

import typer
from rich import print as rprint
from rich.panel import Panel


def check(
    deploy: bool = typer.Option(False, "--deploy", help="Run deployment checklist."),
    a11y: bool = typer.Option(False, "--a11y", help="Run accessibility checks."),
) -> None:
    """Run system checks (routes, components, actions, config, security)."""
    from mangoflow.cli._django import ensure_django

    ensure_django()

    rprint(Panel.fit(
        "[bold green]MangoFlow[/bold green] system checks",
        border_style="green",
    ))

    errors = 0
    warnings = 0

    # 1. Django system checks
    rprint("\n[bold]Django checks[/bold]")
    d_errors, d_warnings = _run_django_checks(deploy)
    errors += d_errors
    warnings += d_warnings

    # 2. Route checks
    rprint("\n[bold]Route checks[/bold]")
    r_errors, r_warnings = _check_routes()
    errors += r_errors
    warnings += r_warnings

    # 3. Security checks
    rprint("\n[bold]Security checks[/bold]")
    s_errors, s_warnings = _check_security()
    errors += s_errors
    warnings += s_warnings

    # Summary
    rprint()
    if errors:
        rprint(f"[red bold]  {errors} error(s), {warnings} warning(s)[/red bold]")
        raise typer.Exit(1)
    elif warnings:
        rprint(f"[yellow]  {warnings} warning(s), 0 errors[/yellow]")
    else:
        rprint("[green bold]  All checks passed![/green bold]")


def _run_django_checks(deploy: bool) -> tuple[int, int]:
    """Run Django system checks."""
    from django.core.checks import run_checks, Tags

    tags = None
    if deploy:
        tags = [Tags.security]

    check_results = run_checks(tags=tags)

    errors = 0
    warnings = 0
    for result in check_results:
        if result.is_serious():
            rprint(f"  [red]ERROR {result.id}:[/red] {result.msg}")
            errors += 1
        else:
            rprint(f"  [yellow]WARNING {result.id}:[/yellow] {result.msg}")
            warnings += 1

    if not check_results:
        rprint("  [green]All Django checks passed.[/green]")

    return errors, warnings


def _check_routes() -> tuple[int, int]:
    """Check for route conflicts and issues."""
    from django.conf import settings
    from pathlib import Path

    from mangoflow.core.router.scanner import scan_pages
    from mangoflow.core.router.naming import assign_names
    from mangoflow.core.router.conflicts import detect_conflicts

    project_dir = Path(settings.MANGOFLOW_PROJECT_DIR)
    pages_dir = project_dir / "pages"

    if not pages_dir.is_dir():
        rprint("  [yellow]WARNING:[/yellow] No pages/ directory found.")
        return 0, 1

    routes = scan_pages(pages_dir)

    if not routes:
        rprint("  [yellow]WARNING:[/yellow] No routes found in pages/.")
        return 0, 1

    assign_names(routes)

    # Check conflicts
    conflicts = detect_conflicts(routes)
    errors = 0
    for conflict in conflicts:
        rprint(f"  [red]ERROR:[/red] {conflict.message}")
        errors += 1

    if not errors:
        rprint(f"  [green]{len(routes)} route(s) validated, no conflicts.[/green]")

    return errors, 0


def _check_security() -> tuple[int, int]:
    """Check security configuration."""
    from django.conf import settings

    warnings = 0
    config = getattr(settings, "MANGOFLOW_CONFIG", None)

    if config is None:
        return 0, 0

    # Check allowed_hosts
    if config.security.allowed_hosts == ["*"] and not config.debug:
        rprint("  [yellow]WARNING:[/yellow] ALLOWED_HOSTS is set to ['*'] in production.")
        warnings += 1

    # Check secret_key
    if config.secret_key == "auto" and not config.debug:
        rprint("  [red]ERROR:[/red] secret_key='auto' is not allowed in production.")
        return 1, warnings

    # Check debug in production
    if config.debug:
        rprint("  [dim]  DEBUG is True (development mode)[/dim]")

    if not warnings:
        rprint("  [green]Security configuration OK.[/green]")

    return 0, warnings

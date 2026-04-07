"""mango test — wraps pytest with optional coverage enforcement."""

from __future__ import annotations

import subprocess
import sys

import typer
from rich import print as rprint


def test(
    path: str = typer.Argument("tests", help="Path to tests directory or file."),
    coverage: bool = typer.Option(False, "--coverage", help="Run with coverage measurement."),
    min_coverage: int = typer.Option(
        0, "--min-coverage", help="Fail if coverage < N percent (requires --coverage)."
    ),
    verbose: bool = typer.Option(False, "-v", "--verbose"),
) -> None:
    """Run the project's tests with optional coverage."""
    if coverage:
        try:
            import coverage as _cov  # noqa: F401
        except ImportError:
            rprint("[red]coverage.py is not installed.[/red] Run: pip install coverage")
            raise typer.Exit(1)

        cmd = [
            sys.executable, "-m", "coverage", "run",
            "--source", "mangoflow",
            "-m", "pytest", path,
        ]
        if verbose:
            cmd.append("-v")

        result = subprocess.run(cmd)
        if result.returncode != 0:
            raise typer.Exit(result.returncode)

        report = subprocess.run(
            [sys.executable, "-m", "coverage", "report",
             f"--fail-under={min_coverage}"],
        )
        # Always generate HTML for convenience
        subprocess.run([sys.executable, "-m", "coverage", "html", "-d", "htmlcov"])
        if report.returncode != 0:
            rprint(f"[red]Coverage below {min_coverage}%[/red]")
            raise typer.Exit(report.returncode)
        rprint(f"[green]✓[/green] Coverage report written to htmlcov/")
        return

    cmd = [sys.executable, "-m", "pytest", path]
    if verbose:
        cmd.append("-v")
    result = subprocess.run(cmd)
    if result.returncode != 0:
        raise typer.Exit(result.returncode)

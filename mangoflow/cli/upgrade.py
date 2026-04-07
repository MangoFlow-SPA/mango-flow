"""mango upgrade — version migration assistant."""

from __future__ import annotations

from pathlib import Path

import typer
from rich import print as rprint
from rich.panel import Panel


def upgrade(
    check: bool = typer.Option(False, "--check", help="Check for deprecated usages without applying."),
    apply: bool = typer.Option(False, "--apply", help="Apply automatic fixes."),
) -> None:
    """Check for deprecated APIs and apply automatic migrations."""
    from mangoflow import __version__

    rprint(Panel.fit(
        f"[bold green]MangoFlow[/bold green] upgrade (current: v{__version__})",
        border_style="green",
    ))

    cwd = Path.cwd()
    issues = _find_deprecations(cwd)

    if not issues:
        rprint("\n[green]No deprecated usages found. You're up to date![/green]")
        return

    rprint(f"\n[yellow]Found {len(issues)} potential issue(s):[/yellow]\n")
    for issue in issues:
        rprint(f"  [cyan]{issue['file']}[/cyan]:[dim]{issue['line']}[/dim]")
        rprint(f"    [yellow]{issue['message']}[/yellow]")
        if issue.get("suggestion"):
            rprint(f"    [green]→ {issue['suggestion']}[/green]")

    if apply:
        rprint("\n[bold]Applying fixes...[/bold]")
        applied = _apply_fixes(issues)
        rprint(f"[green]{applied} fix(es) applied.[/green]")
    elif not check:
        rprint("\nUse [cyan]--apply[/cyan] to apply fixes automatically.")


def _find_deprecations(cwd: Path) -> list[dict]:
    """Scan project for deprecated API usage."""
    issues: list[dict] = []

    # Example deprecation patterns (will grow as the framework evolves)
    deprecation_patterns: list[tuple[str, str, str]] = [
        # (pattern, message, suggestion)
        # No deprecations yet in v0.1.0
    ]

    for py_file in cwd.rglob("*.py"):
        if "site-packages" in str(py_file) or ".mango" in str(py_file):
            continue
        try:
            content = py_file.read_text(encoding="utf-8")
        except Exception:
            continue

        for pattern, message, suggestion in deprecation_patterns:
            import re

            for match in re.finditer(pattern, content):
                line_num = content[: match.start()].count("\n") + 1
                issues.append({
                    "file": str(py_file.relative_to(cwd)),
                    "line": line_num,
                    "message": message,
                    "suggestion": suggestion,
                })

    return issues


def _apply_fixes(issues: list[dict]) -> int:
    """Apply automatic fixes for deprecation issues."""
    # Stub for now — real implementation would rewrite files
    return 0

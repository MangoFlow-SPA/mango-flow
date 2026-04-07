"""mango workers — task worker daemon and task management commands."""

import time

import typer
from rich import print as rprint
from rich.table import Table


def workers(
    count: int = typer.Option(1, "--count", "-c", help="Number of workers."),
    queue: str = typer.Option("default", "--queue", "-q", help="Queue to process."),
    interval: float = typer.Option(1.0, "--interval", help="Polling interval (seconds)."),
) -> None:
    """Start task worker(s) processing the queue."""
    from mangoflow.cli._django import ensure_django

    ensure_django()

    from mangoflow.core.tasks import run_pending, get_queue

    rprint(f"[bold green]MangoFlow workers[/bold green] — {count} worker(s) on '{queue}'")
    rprint(f"  Polling every {interval}s. Press Ctrl+C to stop.\n")

    try:
        while True:
            processed = run_pending(queue=queue, limit=100)
            if processed:
                stats = get_queue().stats()
                rprint(
                    f"  [dim]processed {processed} | "
                    f"pending={stats['pending']} completed={stats['completed']} failed={stats['failed']}[/dim]"
                )
            time.sleep(interval)
    except KeyboardInterrupt:
        rprint("\n[yellow]Workers stopped.[/yellow]")


def tasks_list(
    failed: bool = typer.Option(False, "--failed", help="Show only failed tasks."),
) -> None:
    """List tasks in the queue."""
    from mangoflow.cli._django import ensure_django

    ensure_django()

    from mangoflow.core.tasks import get_queue

    q = get_queue()
    stats = q.stats()

    table = Table(title="Task Queue")
    table.add_column("Metric", style="cyan")
    table.add_column("Count", style="green", justify="right")
    table.add_row("Pending", str(stats["pending"]))
    table.add_row("Completed", str(stats["completed"]))
    table.add_row("Failed", str(stats["failed"]))

    rprint(table)

    if failed and stats["failed"]:
        rprint("\n[red]Failed jobs:[/red]")
        for job in q._failed[-10:]:
            rprint(f"  • {job.function.__name__} ({job.id}) — {job.error}")


def tasks_purge(
    older_than_days: int = typer.Option(7, "--older", help="Purge older than N days."),
) -> None:
    """Purge completed/failed tasks older than N days."""
    from mangoflow.cli._django import ensure_django

    ensure_django()

    from mangoflow.core.tasks import get_queue

    q = get_queue()
    initial = len(q._completed) + len(q._failed)

    # In-memory backend has no timestamps; just clear all completed
    q._completed.clear()
    q._failed.clear()

    rprint(f"[green]Purged {initial} task(s).[/green]")

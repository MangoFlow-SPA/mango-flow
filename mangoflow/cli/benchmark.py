"""mango benchmark — basic load test for the dev server."""

import time

import typer
from rich import print as rprint
from rich.table import Table


def benchmark(
    url: str = typer.Argument("http://127.0.0.1:8000/", help="URL to benchmark."),
    requests: int = typer.Option(100, "--requests", "-n", help="Number of requests."),
    concurrency: int = typer.Option(10, "--concurrency", "-c", help="Concurrent connections."),
) -> None:
    """Run a simple HTTP benchmark against a URL."""
    import urllib.request
    import urllib.error
    from concurrent.futures import ThreadPoolExecutor, as_completed

    rprint(f"[bold]MangoFlow benchmark[/bold] — {requests} requests, {concurrency} concurrent")
    rprint(f"  URL: [cyan]{url}[/cyan]\n")

    durations: list[float] = []
    statuses: dict[int, int] = {}
    errors = 0

    def fetch():
        try:
            start = time.monotonic()
            with urllib.request.urlopen(url, timeout=10) as response:
                response.read()
                return time.monotonic() - start, response.status
        except Exception:
            return None, 0

    start_total = time.monotonic()
    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        futures = [executor.submit(fetch) for _ in range(requests)]
        for future in as_completed(futures):
            duration, status = future.result()
            if duration is None:
                errors += 1
            else:
                durations.append(duration)
                statuses[status] = statuses.get(status, 0) + 1

    total_time = time.monotonic() - start_total

    if not durations:
        rprint("[red]All requests failed.[/red]")
        raise typer.Exit(1)

    durations.sort()
    p50 = durations[len(durations) // 2] * 1000
    p95 = durations[int(len(durations) * 0.95)] * 1000
    p99 = durations[int(len(durations) * 0.99)] * 1000
    avg = (sum(durations) / len(durations)) * 1000
    rps = len(durations) / total_time

    table = Table(title="Benchmark Results")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green", justify="right")
    table.add_row("Total time", f"{total_time:.2f}s")
    table.add_row("Requests/sec", f"{rps:.1f}")
    table.add_row("Average", f"{avg:.1f}ms")
    table.add_row("P50", f"{p50:.1f}ms")
    table.add_row("P95", f"{p95:.1f}ms")
    table.add_row("P99", f"{p99:.1f}ms")
    table.add_row("Errors", str(errors))
    for status, count in sorted(statuses.items()):
        table.add_row(f"HTTP {status}", str(count))

    rprint(table)

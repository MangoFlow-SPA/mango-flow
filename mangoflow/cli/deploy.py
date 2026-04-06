"""mango deploy — generate deployment configuration."""

import typer
from rich import print as rprint
from rich.panel import Panel
from pathlib import Path


def deploy(
    target: str = typer.Option("docker", help="Deployment target (docker, fly, railway, render)."),
) -> None:
    """Generate deployment configuration files."""
    rprint(Panel.fit(
        f"[bold green]MangoFlow[/bold green] deploy — target: {target}",
        border_style="green",
    ))

    generators = {
        "docker": _generate_docker,
        "fly": _generate_fly,
        "railway": _generate_railway,
    }

    gen = generators.get(target)
    if gen is None:
        rprint(f"[red]Unknown target '{target}'. Available: {', '.join(generators.keys())}[/red]")
        raise typer.Exit(1)

    gen()
    rprint(f"\n[green]Deployment files generated for {target}.[/green]")


def _generate_docker() -> None:
    """Generate Dockerfile + docker-compose.yml."""
    cwd = Path.cwd()

    dockerfile = cwd / "Dockerfile"
    if not dockerfile.exists():
        dockerfile.write_text('''FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY pyproject.toml .
RUN pip install --no-cache-dir .

# Copy project
COPY . .

# Collect static files
RUN python -m mangoflow.cli build 2>/dev/null || true

# Run with gunicorn
EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "4", "mangoflow.core._wsgi:application"]
''', encoding="utf-8")
        rprint("  [green]Created[/green] Dockerfile")
    else:
        rprint("  [dim]Dockerfile already exists — skipped[/dim]")

    compose = cwd / "docker-compose.yml"
    if not compose.exists():
        compose.write_text('''services:
  web:
    build: .
    ports:
      - "8000:8000"
    env_file:
      - .env
    depends_on:
      - db

  db:
    image: postgres:16
    environment:
      POSTGRES_DB: mangoflow
      POSTGRES_USER: mango
      POSTGRES_PASSWORD: mango
    volumes:
      - pgdata:/var/lib/postgresql/data

volumes:
  pgdata:
''', encoding="utf-8")
        rprint("  [green]Created[/green] docker-compose.yml")
    else:
        rprint("  [dim]docker-compose.yml already exists — skipped[/dim]")


def _generate_fly() -> None:
    """Generate fly.toml for Fly.io."""
    cwd = Path.cwd()
    name = cwd.name

    fly_toml = cwd / "fly.toml"
    if not fly_toml.exists():
        fly_toml.write_text(f'''app = "{name}"

[build]
  dockerfile = "Dockerfile"

[http_service]
  internal_port = 8000
  force_https = true

  [[http_service.checks]]
    path = "/health"
    interval = "10s"
    timeout = "2s"
''', encoding="utf-8")
        rprint("  [green]Created[/green] fly.toml")


def _generate_railway() -> None:
    """Generate railway configuration."""
    cwd = Path.cwd()

    procfile = cwd / "Procfile"
    if not procfile.exists():
        procfile.write_text(
            "web: gunicorn --bind 0.0.0.0:$PORT --workers 4 mangoflow.core._wsgi:application\n",
            encoding="utf-8",
        )
        rprint("  [green]Created[/green] Procfile")

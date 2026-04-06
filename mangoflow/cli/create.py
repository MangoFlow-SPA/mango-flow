"""mango create — scaffold a new MangoFlow project."""

from pathlib import Path

import typer
from rich import print as rprint
from rich.prompt import Prompt, Confirm


def create(
    name: str = typer.Argument(..., help="Name of the project to create."),
    template: str = typer.Option("blank", help="Project template (blank, blog, saas, ecommerce)."),
    db: str = typer.Option(None, help="Database engine (sqlite, postgresql, mysql)."),
    css: str = typer.Option(None, help="CSS framework (tailwind, vanilla, sass)."),
    no_interactive: bool = typer.Option(False, "--no-interactive", help="Skip interactive prompts."),
) -> None:
    """Create a new MangoFlow project with interactive scaffolding."""
    from rich.panel import Panel

    rprint(Panel("[bold green]MangoFlow[/bold green] — Project Creator", expand=False))

    project_dir = Path.cwd() / name

    if project_dir.exists():
        rprint(f"[red]Error:[/red] Directory '{name}' already exists.")
        raise typer.Exit(1)

    # Interactive prompts if not suppressed
    if not no_interactive and db is None:
        db = Prompt.ask(
            "Database",
            choices=["sqlite", "postgresql", "mysql"],
            default="sqlite",
        )

    if not no_interactive and css is None:
        css = Prompt.ask(
            "CSS framework",
            choices=["tailwind", "vanilla", "sass"],
            default="tailwind",
        )

    db = db or "sqlite"
    css = css or "tailwind"

    # Create project structure
    project_dir.mkdir(parents=True)
    (project_dir / "pages").mkdir()
    (project_dir / "components").mkdir()
    (project_dir / "models").mkdir()
    (project_dir / "actions").mkdir()
    (project_dir / "stores").mkdir()
    (project_dir / "signals").mkdir()
    (project_dir / "middleware").mkdir()
    (project_dir / "validators").mkdir()
    (project_dir / "static" / "css").mkdir(parents=True)
    (project_dir / "static" / "js").mkdir(parents=True)
    (project_dir / "static" / "images").mkdir(parents=True)
    (project_dir / "templates" / "emails").mkdir(parents=True)
    (project_dir / "tests").mkdir()
    (project_dir / "migrations").mkdir()
    (project_dir / "fixtures").mkdir()

    # app.config.py
    (project_dir / "app.config.py").write_text(
        f"""from mangoflow import Config

config = Config(
    name='{name}',
    debug=True,
    secret_key='auto',
    database=Config.Database(
        engine='{db}',
    ),
    build=Config.Build(
        css='{css}',
    ),
)
""",
        encoding="utf-8",
    )

    # models/__init__.py
    (project_dir / "models" / "__init__.py").write_text(
        "# MangoFlow auto-discovers models in this directory.\n",
        encoding="utf-8",
    )

    # Root layout
    (project_dir / "pages" / "__layout.html").write_text(
        """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{% block title %}"""
        + name
        + """{% endblock %}</title>
    {% framework_head %}
</head>
<body>
    <main>
        {% page %}
    </main>
    {% framework_scripts %}
</body>
</html>
""",
        encoding="utf-8",
    )

    # Index page
    (project_dir / "pages" / "index.html").write_text(
        f"""<h1>Welcome to {name}</h1>
<p>Your MangoFlow project is ready. Start editing <code>pages/index.html</code>.</p>
""",
        encoding="utf-8",
    )

    # .env
    (project_dir / ".env").write_text(
        f"# MangoFlow environment variables\nMANGO_ENV=development\n",
        encoding="utf-8",
    )

    # .gitignore
    (project_dir / ".gitignore").write_text(
        """.mango/
.env.local
.env.*.local
__pycache__/
*.pyc
.pytest_cache/
dist/
node_modules/
media/
*.sqlite3
""",
        encoding="utf-8",
    )

    rprint(f"\n[green]Project '{name}' created successfully![/green]")
    rprint(f"\n  cd {name}")
    rprint("  mango dev\n")

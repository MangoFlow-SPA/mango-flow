"""mango create — scaffold a new MangoFlow project."""

from pathlib import Path

import typer
from rich import print as rprint
from rich.panel import Panel
from rich.prompt import Prompt


def create(
    name: str = typer.Argument(..., help="Name of the project to create."),
    template: str = typer.Option("blank", help="Project template (blank, blog, saas, ecommerce)."),
    db: str = typer.Option(None, help="Database engine (sqlite, postgresql, mysql)."),
    css: str = typer.Option(None, help="CSS framework (tailwind, vanilla, sass)."),
    no_interactive: bool = typer.Option(False, "--no-interactive", help="Skip interactive prompts."),
) -> None:
    """Create a new MangoFlow project with interactive scaffolding."""
    rprint(Panel.fit(
        "[bold green]MangoFlow[/bold green] — Project Creator",
        border_style="green",
    ))

    project_dir = Path.cwd() / name

    if project_dir.exists():
        rprint(f"[red]Error:[/red] Directory '{name}' already exists.")
        raise typer.Exit(1)

    # Interactive prompts
    if not no_interactive:
        if db is None:
            db = Prompt.ask(
                "  Database",
                choices=["sqlite", "postgresql", "mysql"],
                default="sqlite",
            )
        if css is None:
            css = Prompt.ask(
                "  CSS framework",
                choices=["tailwind", "vanilla", "sass"],
                default="tailwind",
            )

    db = db or "sqlite"
    css = css or "tailwind"

    # Create full project structure
    rprint("\n  Creating project structure...")

    _create_dirs(project_dir)
    _create_config(project_dir, name, db, css)
    _create_pages(project_dir, name)
    _create_models(project_dir)
    _create_env(project_dir)
    _create_gitignore(project_dir)
    _create_pyproject(project_dir, name)
    _init_git(project_dir)

    rprint(f"\n[green]  Project '{name}' created successfully![/green]")
    rprint(Panel.fit(
        f"  [cyan]cd {name}[/cyan]\n"
        f"  [cyan]pip install -e .[/cyan]\n"
        f"  [cyan]mango dev[/cyan]",
        title="Next steps",
        border_style="dim",
    ))


def _create_dirs(root: Path) -> None:
    """Create the standard MangoFlow directory tree."""
    dirs = [
        "pages",
        "pages/blog",
        "components/ui",
        "components/app",
        "models",
        "actions",
        "stores",
        "signals",
        "middleware",
        "validators",
        "static/css",
        "static/js",
        "static/images",
        "templates/emails",
        "tests",
        "tests/e2e",
        "migrations",
        "fixtures",
    ]
    for d in dirs:
        (root / d).mkdir(parents=True, exist_ok=True)


def _create_config(root: Path, name: str, db: str, css: str) -> None:
    """Create app.config.py."""
    (root / "app.config.py").write_text(f'''from mangoflow import Config

config = Config(
    name='{name}',
    debug=True,
    secret_key='auto',

    database=Config.Database(
        engine='{db}',
    ),

    build=Config.Build(
        css='{css}',
        prefetch='viewport',
    ),

    i18n=Config.I18n(
        default_language='en',
        timezone='UTC',
    ),

    security=Config.Security(
        allowed_hosts=['*'],
    ),
)
''', encoding="utf-8")


def _create_pages(root: Path, name: str) -> None:
    """Create the initial pages/ structure."""
    # Root layout
    (root / "pages" / "__layout.html").write_text(f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{{% block title %}}{name}{{% endblock %}}</title>
    {{% framework_head %}}
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; color: #1a1a2e; background: #fafafa; }}
        nav {{ padding: 1rem 2rem; background: white; border-bottom: 1px solid #eee; display: flex; gap: 1.5rem; align-items: center; }}
        nav a {{ color: #555; text-decoration: none; font-size: 0.9rem; }}
        nav a:hover {{ color: #e94560; }}
        nav .brand {{ font-weight: 700; color: #e94560; font-size: 1.1rem; }}
        main {{ max-width: 800px; margin: 2rem auto; padding: 0 1.5rem; }}
    </style>
</head>
<body>
    <nav>
        <a href="/" class="brand">{name}</a>
        <a href="/">Home</a>
        <a href="/about">About</a>
    </nav>
    <main>
        {{% page %}}
    </main>
    {{% framework_scripts %}}
</body>
</html>
''', encoding="utf-8")

    # Index page
    (root / "pages" / "index.html").write_text(f'''<div style="padding: 3rem 0; text-align: center;">
    <h1 style="font-size: 2.5rem; margin-bottom: 1rem;">Welcome to {name}</h1>
    <p style="color: #666; font-size: 1.1rem; margin-bottom: 2rem;">
        Your MangoFlow project is ready. Start editing <code>pages/index.html</code>.
    </p>

    <div x-data="{{ count: 0 }}">
        <p style="font-size: 1.2rem; margin-bottom: 1rem;">
            Counter: <strong x-text="count">0</strong>
        </p>
        <button
            @click="count++"
            style="padding: 0.5rem 1.5rem; background: #e94560; color: white; border: none; border-radius: 6px; cursor: pointer; font-size: 1rem;">
            Click me
        </button>
    </div>
</div>
''', encoding="utf-8")

    # About page
    (root / "pages" / "about.html").write_text(f'''<h1 style="margin-bottom: 1rem;">About {name}</h1>
<p style="color: #666; line-height: 1.7;">
    This is a MangoFlow project. MangoFlow is a full-stack SPA framework built on Django.
</p>
<p style="color: #666; line-height: 1.7; margin-top: 1rem;">
    Navigate between pages — notice the SPA navigation (no full page reload).
</p>
''', encoding="utf-8")

    # Error page
    (root / "pages" / "__error.html").write_text('''<div style="text-align: center; padding: 4rem 0;">
    <h1 style="font-size: 4rem; color: #e94560;">{{ error.status }}</h1>
    <p style="color: #666; font-size: 1.2rem;">{{ error.message|default:"Page not found" }}</p>
    <a href="/" style="color: #e94560; margin-top: 1rem; display: inline-block;">Go home</a>
</div>
''', encoding="utf-8")


def _create_models(root: Path) -> None:
    """Create models/__init__.py."""
    (root / "models" / "__init__.py").write_text(
        "# MangoFlow auto-discovers models in this directory.\n"
        "# Example:\n"
        "#   from django.db import models\n"
        "#   class Post(models.Model):\n"
        "#       title = models.CharField(max_length=200)\n",
        encoding="utf-8",
    )


def _create_env(root: Path) -> None:
    """Create .env files."""
    (root / ".env").write_text(
        "# MangoFlow environment variables\n"
        "MANGO_ENV=development\n",
        encoding="utf-8",
    )


def _create_gitignore(root: Path) -> None:
    """Create .gitignore."""
    (root / ".gitignore").write_text(
        ".mango/\n"
        ".env.local\n"
        ".env.*.local\n"
        "__pycache__/\n"
        "*.pyc\n"
        ".pytest_cache/\n"
        "dist/\n"
        "node_modules/\n"
        "media/\n"
        "*.sqlite3\n"
        "*.egg-info/\n",
        encoding="utf-8",
    )


def _create_pyproject(root: Path, name: str) -> None:
    """Create the user project's pyproject.toml."""
    (root / "pyproject.toml").write_text(f'''[project]
name = "{name}"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
    "mangoflow>=0.1.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-django>=4.8",
]
''', encoding="utf-8")


def _init_git(root: Path) -> None:
    """Initialize a git repository."""
    import subprocess

    try:
        subprocess.run(
            ["git", "init"], cwd=root,
            capture_output=True, timeout=10,
        )
    except Exception:
        pass  # Git not available — not critical

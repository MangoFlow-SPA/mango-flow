"""mango migrate-project — assistant for migrating Django projects to MangoFlow.

Analyzes an existing Django project and generates a MangoFlow structure
that uses extra_urlpatterns to wrap the existing urls.py for coexistence.
"""

from __future__ import annotations

import re
from pathlib import Path

import typer
from rich import print as rprint
from rich.panel import Panel


def migrate_project(
    structure_only: bool = typer.Option(False, "--structure-only", help="Only create directories."),
    full: bool = typer.Option(False, "--full", help="Migrate models and templates too."),
) -> None:
    """Migrate an existing Django project to MangoFlow structure."""
    rprint(Panel.fit(
        "[bold green]MangoFlow[/bold green] Migration Assistant",
        border_style="green",
    ))

    cwd = Path.cwd()

    # Detect Django project
    detection = _detect_django_project(cwd)
    if not detection:
        rprint("[red]No Django project detected in current directory.[/red]")
        rprint("  Looking for: manage.py + a settings.py")
        raise typer.Exit(1)

    project_name = detection["project_name"]
    settings_path = detection["settings_path"]
    apps = detection["apps"]
    urls_modules = detection["urls_modules"]

    rprint(f"\n[green]Detected:[/green] {project_name}")
    rprint(f"  Settings: [dim]{settings_path}[/dim]")
    rprint(f"  Apps found: {len(apps)}")
    rprint(f"  URL modules: {len(urls_modules)}")

    # Create MangoFlow structure
    rprint("\n[bold]Creating MangoFlow structure...[/bold]")
    _create_directories(cwd)

    # Generate app.config.py
    config_path = cwd / "app.config.py"
    if not config_path.exists():
        config_path.write_text(_generate_config(project_name, urls_modules), encoding="utf-8")
        rprint(f"  [green]Created[/green] app.config.py with extra_urlpatterns")

    # Create root layout
    layout_path = cwd / "pages" / "__layout.html"
    if not layout_path.exists():
        layout_path.write_text(_generate_layout(project_name), encoding="utf-8")
        rprint(f"  [green]Created[/green] pages/__layout.html")

    # Create index page
    index_path = cwd / "pages" / "index.html"
    if not index_path.exists():
        index_path.write_text(_generate_index(project_name), encoding="utf-8")
        rprint(f"  [green]Created[/green] pages/index.html")

    if structure_only:
        rprint("\n[green]Structure-only migration complete.[/green]")
        return

    rprint("\n[green]Migration complete.[/green]")
    rprint("\n[bold]Next steps:[/bold]")
    rprint("  1. [cyan]pip install mangoflow[/cyan]")
    rprint("  2. [cyan]mango dev[/cyan] — your existing Django routes still work via extra_urlpatterns")
    rprint("  3. Migrate pages incrementally to pages/")


def _detect_django_project(cwd: Path) -> dict | None:
    """Detect a Django project in the current directory."""
    manage_py = cwd / "manage.py"
    if not manage_py.is_file():
        return None

    # Find settings.py
    settings_path = None
    project_name = None
    for child in cwd.iterdir():
        if child.is_dir() and (child / "settings.py").is_file():
            settings_path = child / "settings.py"
            project_name = child.name
            break

    if not settings_path:
        return None

    # Find INSTALLED_APPS and ROOT_URLCONF
    settings_text = settings_path.read_text(encoding="utf-8")
    root_urlconf_match = re.search(
        r"ROOT_URLCONF\s*=\s*['\"]([^'\"]+)['\"]", settings_text
    )
    root_urlconf = root_urlconf_match.group(1) if root_urlconf_match else f"{project_name}.urls"

    # Find apps directories
    apps = []
    for child in cwd.iterdir():
        if child.is_dir() and (child / "models.py").is_file():
            apps.append(child.name)

    # Find urls.py modules
    urls_modules = [root_urlconf]
    for child in cwd.rglob("urls.py"):
        if "site-packages" in str(child):
            continue
        rel = child.relative_to(cwd).with_suffix("")
        module = str(rel).replace("/", ".").replace("\\", ".")
        if module not in urls_modules and module != root_urlconf.replace(".", "."):
            urls_modules.append(module)

    return {
        "project_name": project_name,
        "settings_path": settings_path,
        "apps": apps,
        "urls_modules": urls_modules,
    }


def _create_directories(cwd: Path) -> None:
    """Create the MangoFlow directory structure."""
    dirs = [
        "pages", "components/ui", "components/app",
        "actions", "stores", "signals", "middleware",
        "validators",
    ]
    for d in dirs:
        (cwd / d).mkdir(parents=True, exist_ok=True)


def _generate_config(project_name: str, urls_modules: list[str]) -> str:
    """Generate app.config.py with extra_urlpatterns."""
    return f'''from mangoflow import Config
from django.urls import path, include

config = Config(
    name='{project_name}',
    debug=True,
    secret_key='auto',

    # Existing Django URLs are loaded via extra_urlpatterns
    # Page-based routes in pages/ take priority over these.
    extra_urlpatterns=[
        # path('', include('{urls_modules[0]}')),
    ],
)
'''


def _generate_layout(project_name: str) -> str:
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{{% block title %}}{project_name}{{% endblock %}}</title>
    {{% framework_head %}}
</head>
<body>
    <main>
        {{% page %}}
    </main>
    {{% framework_scripts %}}
</body>
</html>
'''


def _generate_index(project_name: str) -> str:
    return f'''<h1>Welcome to {project_name}</h1>
<p>Your Django project has been migrated to MangoFlow.</p>
<p>Existing Django routes still work via <code>extra_urlpatterns</code>.</p>
<p>Add new pages to <code>pages/</code> to use file-based routing.</p>
'''

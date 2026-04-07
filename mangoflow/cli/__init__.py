"""MangoFlow CLI — powered by Typer + Rich."""

import typer

from mangoflow import __version__

app = typer.Typer(
    name="mango",
    help="MangoFlow — The Full-Stack SPA Framework Built on Django",
    no_args_is_help=True,
    rich_markup_mode="rich",
)

# -- Subcommand groups --
db_app = typer.Typer(
    name="db",
    help="Database operations (migrate, makemigrations, seed, shell, backup, restore).",
    no_args_is_help=True,
)
generate_app = typer.Typer(
    name="generate",
    help="Generate pages, components, models, actions, stores, and more.",
    no_args_is_help=True,
)

cache_app = typer.Typer(
    name="cache",
    help="Cache management (stats, clear).",
    no_args_is_help=True,
)
tasks_app = typer.Typer(
    name="tasks",
    help="Task queue management (list, purge).",
    no_args_is_help=True,
)

app.add_typer(db_app)
app.add_typer(generate_app)
app.add_typer(cache_app)
app.add_typer(tasks_app)


def version_callback(value: bool) -> None:
    if value:
        from rich import print as rprint

        rprint(f"[bold green]MangoFlow[/bold green] v{__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        "-v",
        help="Show the MangoFlow version and exit.",
        callback=version_callback,
        is_eager=True,
    ),
) -> None:
    """MangoFlow — The Full-Stack SPA Framework Built on Django."""


# -- Register commands from submodules --
from mangoflow.cli.create import create  # noqa: E402
from mangoflow.cli.dev import dev  # noqa: E402
from mangoflow.cli.build import build  # noqa: E402
from mangoflow.cli.check import check  # noqa: E402
from mangoflow.cli.routes import routes  # noqa: E402
from mangoflow.cli.shell import shell  # noqa: E402
from mangoflow.cli.manage import manage  # noqa: E402
from mangoflow.cli.db import migrate, makemigrations, seed, db_shell, backup, restore  # noqa: E402
from mangoflow.cli.workers import workers, tasks_list, tasks_purge  # noqa: E402
from mangoflow.cli.cache import cache_stats, cache_clear  # noqa: E402
from mangoflow.cli.deploy import deploy  # noqa: E402
from mangoflow.cli.generate import (  # noqa: E402
    generate_auth, generate_component, generate_action,
    generate_model, generate_store, generate_plugin, generate_types,
    generate_page,
)
from mangoflow.cli.migrate_project import migrate_project  # noqa: E402
from mangoflow.cli.eject import eject  # noqa: E402
from mangoflow.cli.upgrade import upgrade  # noqa: E402
from mangoflow.cli.benchmark import benchmark  # noqa: E402
from mangoflow.cli.test import test as test_cmd  # noqa: E402
from mangoflow.cli.settings_cmd import settings_app  # noqa: E402

app.command()(create)
app.command()(dev)
app.command()(build)
app.command()(deploy)
app.command()(check)
app.command()(routes)
app.command()(shell)
app.command()(manage)
app.command()(workers)
app.command("migrate-project")(migrate_project)
app.command()(eject)
app.command()(upgrade)
app.command()(benchmark)
app.command("test")(test_cmd)
app.add_typer(settings_app)

db_app.command("migrate")(migrate)
db_app.command("makemigrations")(makemigrations)
db_app.command("seed")(seed)
db_app.command("shell")(db_shell)
db_app.command("backup")(backup)
db_app.command("restore")(restore)

tasks_app.command("list")(tasks_list)
tasks_app.command("purge")(tasks_purge)

cache_app.command("stats")(cache_stats)
cache_app.command("clear")(cache_clear)

generate_app.command("auth")(generate_auth)
generate_app.command("component")(generate_component)
generate_app.command("action")(generate_action)
generate_app.command("model")(generate_model)
generate_app.command("store")(generate_store)
generate_app.command("plugin")(generate_plugin)
generate_app.command("types")(generate_types)
generate_app.command("page")(generate_page)

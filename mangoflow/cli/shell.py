"""mango shell — interactive Python shell with project context."""

import typer
from rich import print as rprint


def shell() -> None:
    """Launch an interactive Python shell (IPython if available)."""
    from mangoflow.cli._django import ensure_django

    ensure_django()

    rprint("[bold green]MangoFlow[/bold green] shell\n")

    try:
        from IPython import start_ipython

        start_ipython(argv=[])
    except ImportError:
        import code

        code.interact(
            banner="MangoFlow shell (install IPython for a better experience)",
            local={"__name__": "__console__"},
        )

"""mango generate — scaffolding for auth, components, etc."""

from pathlib import Path

import typer
from rich import print as rprint


def generate_auth() -> None:
    """Scaffold login, register, logout pages in the current project."""
    cwd = Path.cwd()
    pages_auth = cwd / "pages" / "(auth)"
    pages_auth.mkdir(parents=True, exist_ok=True)

    # Login page
    login = pages_auth / "login.html"
    if not login.exists():
        login.write_text('''<div style="max-width: 400px; margin: 4rem auto; padding: 2rem; background: white; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.05);">
    <h1 style="margin-top: 0;">Sign in</h1>

    {% form 'auth.auth_login' %}
        {% field 'email' type='email' label='Email' required %}
        {% field 'password' type='password' label='Password' required %}
        {% submit 'Sign in' loading='Signing in...' %}
    {% endform %}

    <p style="margin-top: 1rem; text-align: center;">
        <a href="/forgot">Forgot password?</a> · <a href="/register">Create an account</a>
    </p>
</div>
''', encoding="utf-8")
        rprint(f"  [green]Created[/green] pages/(auth)/login.html")

    # Register page
    register = pages_auth / "register.html"
    if not register.exists():
        register.write_text('''<div style="max-width: 400px; margin: 4rem auto; padding: 2rem; background: white; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.05);">
    <h1 style="margin-top: 0;">Create account</h1>

    {% form 'auth.auth_register' %}
        {% field 'name' type='text' label='Name' required %}
        {% field 'email' type='email' label='Email' required %}
        {% field 'password' type='password' label='Password' required %}
        {% submit 'Create account' loading='Creating...' %}
    {% endform %}

    <p style="margin-top: 1rem; text-align: center;">
        Already have an account? <a href="/login">Sign in</a>
    </p>
</div>
''', encoding="utf-8")
        rprint(f"  [green]Created[/green] pages/(auth)/register.html")

    # Logout page (just a button)
    logout = pages_auth / "logout.html"
    if not logout.exists():
        logout.write_text('''<div style="max-width: 400px; margin: 4rem auto; padding: 2rem; text-align: center;">
    <h1>Sign out</h1>
    <p>Click the button below to sign out.</p>

    <button x-action="auth.auth_logout" x-loading="Signing out..." x-confirm="Are you sure?"
            style="padding: 0.75rem 1.5rem; background: #e94560; color: white; border: none; border-radius: 6px; cursor: pointer;">
        Sign out
    </button>
</div>
''', encoding="utf-8")
        rprint(f"  [green]Created[/green] pages/(auth)/logout.html")

    # Forgot password
    forgot = pages_auth / "forgot.html"
    if not forgot.exists():
        forgot.write_text('''<div style="max-width: 400px; margin: 4rem auto; padding: 2rem; background: white; border-radius: 12px;">
    <h1 style="margin-top: 0;">Forgot password</h1>
    <p>Enter your email and we'll send you a reset link.</p>

    {% form 'auth.auth_forgot_password' %}
        {% field 'email' type='email' required %}
        {% submit 'Send reset link' %}
    {% endform %}
</div>
''', encoding="utf-8")
        rprint(f"  [green]Created[/green] pages/(auth)/forgot.html")

    rprint("\n[green]Auth pages created.[/green] Add links to your layout:")
    rprint('  [cyan]<a href="/login">Sign in</a>[/cyan]')
    rprint('  [cyan]<a href="/register">Sign up</a>[/cyan]')


def generate_component(
    name: str = typer.Argument(..., help="Component name (e.g., 'ui/card')."),
    props: str = typer.Option("", "--props", help="Comma-separated prop names."),
) -> None:
    """Scaffold a component file."""
    cwd = Path.cwd()
    target = cwd / "components" / f"{name}.html"
    target.parent.mkdir(parents=True, exist_ok=True)

    if target.exists():
        rprint(f"[yellow]Component already exists: {target}[/yellow]")
        raise typer.Exit(1)

    prop_names = [p.strip() for p in props.split(",") if p.strip()]
    parts: list[str] = []
    for prop in prop_names:
        parts.append(f"{{% prop {prop} %}}")
    parts.append("")
    parts.append(f'<div class="{name.replace("/", "-")}">')
    if prop_names:
        parts.append(f'  <h3>{{{{ {prop_names[0]} }}}}</h3>')
    parts.append("  {% slot %}{% endslot %}")
    parts.append("</div>")

    target.write_text("\n".join(parts) + "\n", encoding="utf-8")
    rprint(f"[green]Created[/green] {target}")


def generate_action(
    name: str = typer.Argument(..., help="Action name (e.g., 'blog/create_post')."),
    auth: bool = typer.Option(False, "--auth", help="Add auth_required=True."),
) -> None:
    """Scaffold a server action."""
    cwd = Path.cwd()
    parts = name.replace("\\", "/").split("/")
    module = parts[0] if len(parts) > 1 else "actions"
    func_name = parts[-1]

    target = cwd / "actions" / f"{module}.py"
    target.parent.mkdir(parents=True, exist_ok=True)

    auth_arg = "(auth_required=True)" if auth else ""

    snippet = (
        f"\n\n@action{auth_arg}\n"
        f"def {func_name}(request, **kwargs):\n"
        f'    """{func_name.replace("_", " ").title()}."""\n'
        f'    return {{"status": "ok"}}\n'
    )

    if target.exists():
        existing = target.read_text(encoding="utf-8")
        target.write_text(existing + snippet, encoding="utf-8")
        rprint(f"[green]Appended action[/green] {func_name} to {target}")
    else:
        target.write_text(
            "from mangoflow import action\n" + snippet,
            encoding="utf-8",
        )
        rprint(f"[green]Created[/green] {target}")


def generate_model(
    name: str = typer.Argument(..., help="Model name (e.g., 'Post')."),
    fields: str = typer.Option("", "--fields", help="Comma-separated field defs (e.g., 'title:char,content:text')."),
) -> None:
    """Scaffold a Django model."""
    cwd = Path.cwd()
    target = cwd / "models" / f"{name.lower()}.py"
    target.parent.mkdir(parents=True, exist_ok=True)

    if target.exists():
        rprint(f"[yellow]Model file already exists: {target}[/yellow]")
        raise typer.Exit(1)

    field_map = {
        "char": "models.CharField(max_length=200)",
        "text": "models.TextField()",
        "int": "models.IntegerField()",
        "bool": "models.BooleanField(default=False)",
        "date": "models.DateField()",
        "datetime": "models.DateTimeField(auto_now_add=True)",
        "email": "models.EmailField()",
        "url": "models.URLField()",
        "slug": "models.SlugField(unique=True)",
    }

    field_lines = []
    for spec in fields.split(","):
        spec = spec.strip()
        if not spec:
            continue
        if ":" in spec:
            fname, ftype = spec.split(":", 1)
            field_lines.append(
                f"    {fname.strip()} = {field_map.get(ftype.strip(), 'models.CharField(max_length=200)')}"
            )
        else:
            field_lines.append(f"    {spec} = models.CharField(max_length=200)")

    if not field_lines:
        field_lines = ["    name = models.CharField(max_length=200)"]

    first_field = field_lines[0].strip().split(" =")[0]

    content = (
        "from django.db import models\n\n\n"
        f"class {name}(models.Model):\n"
        + "\n".join(field_lines)
        + "\n\n"
        "    def __str__(self):\n"
        f"        return self.{first_field}\n"
    )

    target.write_text(content, encoding="utf-8")
    rprint(f"[green]Created[/green] {target}")


def generate_store(
    name: str = typer.Argument(..., help="Store name (e.g., 'cart')."),
) -> None:
    """Scaffold a store."""
    cwd = Path.cwd()
    target = cwd / "stores" / f"{name.lower()}.py"
    target.parent.mkdir(parents=True, exist_ok=True)

    if target.exists():
        rprint(f"[yellow]Store already exists: {target}[/yellow]")
        raise typer.Exit(1)

    class_name = name.title() + "Store"
    target.write_text(
        f"from mangoflow import store, persist, mutations, computed\n\n\n"
        f"@store\n"
        f"@persist\n"
        f"class {class_name}:\n"
        f"    items: list = []\n\n"
        f"    add = mutations.append('items')\n"
        f"    clear = mutations.reset('items')\n"
        f"    count = computed.count('items')\n",
        encoding="utf-8",
    )
    rprint(f"[green]Created[/green] {target}")


def generate_types() -> None:
    """Generate TypeScript type declarations for actions, stores, components."""
    from mangoflow.cli._django import ensure_django

    ensure_django()

    from mangoflow.core.devtools.typegen import generate_all_types

    cwd = Path.cwd()
    output = cwd / "static" / "js" / "mangoflow.d.ts"

    generate_all_types(output)
    rprint(f"[green]Generated[/green] {output}")
    rprint("  Add to your tsconfig.json types array, or import directly in JS files.")


def generate_page(
    name: str = typer.Argument(..., help="Page route (e.g., 'blog/[slug]')."),
) -> None:
    """Scaffold a file-based router page."""
    cwd = Path.cwd()
    target = cwd / "pages" / f"{name}.html"
    target.parent.mkdir(parents=True, exist_ok=True)

    if target.exists():
        rprint(f"[yellow]Page already exists: {target}[/yellow]")
        raise typer.Exit(1)

    title = name.replace("/", " ").replace("[", "").replace("]", "").title()
    target.write_text(
        f'{{# @meta title="{title}" #}}\n\n'
        f'<section>\n'
        f'  <h1>{title}</h1>\n'
        f'  <p>New page scaffolded by <code>mango generate page</code>.</p>\n'
        f'</section>\n',
        encoding="utf-8",
    )
    rprint(f"[green]Created[/green] {target}")


def generate_plugin(
    name: str = typer.Argument(..., help="Plugin package name."),
) -> None:
    """Scaffold a MangoFlow plugin package."""
    cwd = Path.cwd()
    target = cwd / name
    target.mkdir(parents=True, exist_ok=True)

    (target / "__init__.py").write_text(
        f'"""MangoFlow plugin: {name}."""\n\n'
        f"from {name}.plugin import {name.title()}Plugin\n\n"
        f'__all__ = ["{name.title()}Plugin"]\n',
        encoding="utf-8",
    )

    (target / "plugin.py").write_text(
        f"from mangoflow import Plugin\n\n\n"
        f"class {name.title()}Plugin(Plugin):\n"
        f'    name = "{name}"\n\n'
        f"    def on_setup(self, config):\n"
        f"        pass\n\n"
        f"    def get_urlpatterns(self):\n"
        f"        return []\n",
        encoding="utf-8",
    )

    rprint(f"[green]Created plugin[/green] {target}")
    rprint(f"  Add to your config: [cyan]plugins=['{name}.{name.title()}Plugin'][/cyan]")

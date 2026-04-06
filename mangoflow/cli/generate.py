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

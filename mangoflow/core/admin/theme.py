"""MangoFlow custom admin theme.

Provides CSS variables and template overrides for Django admin.
The theme is enabled by adding 'mangoflow.core.admin' before
'django.contrib.admin' in INSTALLED_APPS, or by including
the {% admin_theme %} tag in a base admin template.
"""

from __future__ import annotations

DEFAULT_THEME = {
    "primary": "#f59e0b",       # mango
    "primary_dark": "#d97706",
    "background": "#fafafa",
    "surface": "#ffffff",
    "text": "#1f2937",
    "text_muted": "#6b7280",
    "border": "#e5e7eb",
    "success": "#10b981",
    "danger": "#ef4444",
    "font_family": "system-ui, -apple-system, sans-serif",
    "radius": "8px",
}


def render_theme_css(theme: dict | None = None) -> str:
    """Render the theme as a <style> block with CSS variables."""
    t = {**DEFAULT_THEME, **(theme or {})}
    vars_block = "\n".join(f"  --mango-{k.replace('_', '-')}: {v};" for k, v in t.items())
    return f"""<style>
:root {{
{vars_block}
}}
#header {{ background: var(--mango-primary); color: white; }}
#branding h1 {{ color: white; font-family: var(--mango-font-family); }}
.module h2, .module caption {{ background: var(--mango-primary-dark); color: white; }}
.button, input[type=submit], input[type=button], .submit-row input, a.button {{
  background: var(--mango-primary);
  border-radius: var(--mango-radius);
  border: none;
}}
.button:hover, input[type=submit]:hover {{ background: var(--mango-primary-dark); }}
a:link, a:visited {{ color: var(--mango-primary-dark); }}
.object-tools a {{ background: var(--mango-primary); border-radius: var(--mango-radius); }}
</style>"""

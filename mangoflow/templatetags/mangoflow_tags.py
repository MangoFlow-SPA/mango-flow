"""Built-in MangoFlow template tags.

These tags are registered as builtins — no {% load %} required.
"""

from pathlib import Path

from django import template
from django.conf import settings
from django.utils.safestring import mark_safe

register = template.Library()

# Path to the built runtime files
_RUNTIME_DIR = Path(__file__).parent.parent / "runtime" / "dist"


@register.simple_tag
def framework_head():
    """Inject CSS and meta tags for the MangoFlow runtime into <head>."""
    # Future: inject Vite CSS, preload hints, meta tags
    return mark_safe("")


@register.simple_tag(takes_context=True)
def framework_scripts(context):
    """Inject the MangoFlow runtime JavaScript before </body>.

    In development: serves the full runtime with source maps.
    In production: serves the minified IIFE bundle.
    """
    debug = getattr(settings, "DEBUG", False)
    config = getattr(settings, "MANGOFLOW_CONFIG", None)

    # Build the runtime config JSON for the page
    runtime_config = {
        "prefetch": getattr(config, "build", None) and config.build.prefetch or "viewport",
        "debug": debug,
        "spaEnabled": True,
    }

    import json

    config_json = json.dumps(runtime_config)

    # Choose the right bundle
    if debug:
        # In dev mode, serve the ESM bundle with source maps
        bundle_path = _RUNTIME_DIR / "mangoflow.esm.js"
        script_type = 'type="module"'
    else:
        # In production, serve the minified IIFE bundle
        bundle_path = _RUNTIME_DIR / "mangoflow.min.js"
        script_type = ""

    # Read the bundle content and inline it (simplest approach for now)
    # In Step 8 (Vite integration), this will serve from static files instead
    try:
        bundle_content = bundle_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        if debug:
            return mark_safe(
                "<!-- MangoFlow runtime not built. Run: cd mangoflow/runtime && npm run build -->"
            )
        return mark_safe("")

    parts = [
        f'<script data-mangoflow-config type="application/json">{config_json}</script>',
        f"<script {script_type}>{bundle_content}</script>",
    ]

    return mark_safe("\n".join(parts))


@register.simple_tag(takes_context=True)
def page(context):
    """Insert the child page content within a layout.

    The view factory injects the rendered child content into
    context['__page_content__'], and this tag outputs it.
    """
    content = context.get("__page_content__", "")
    return mark_safe(content)

"""Built-in MangoFlow template tags.

These tags are registered as builtins — no {% load %} required.
"""

from django import template

register = template.Library()


@register.simple_tag
def framework_head():
    """Inject CSS and meta tags for the MangoFlow runtime into <head>."""
    # Placeholder — will be enhanced in Step 7/8 with actual runtime assets
    return ""


@register.simple_tag
def framework_scripts():
    """Inject the MangoFlow runtime JavaScript before </body>."""
    # Placeholder — will inject the actual runtime in Step 7/8
    return ""


@register.simple_tag(takes_context=True)
def page(context):
    """Insert the child page content within a layout.

    The view factory injects the rendered child content into
    context['__page_content__'], and this tag outputs it.
    """
    content = context.get("__page_content__", "")
    from django.utils.safestring import mark_safe

    return mark_safe(content)

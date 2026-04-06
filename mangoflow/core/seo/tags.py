"""SEO template tags.

{% seo title='Page Title' description='...' image='...' type='article' %}
Outputs <title>, meta description, Open Graph, and Twitter Card tags.
"""

from __future__ import annotations

from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

register = template.Library()


class SeoNode(template.Node):
    def __init__(self, kwargs: dict[str, str]):
        self.kwargs = kwargs

    def render(self, context: template.Context) -> str:
        # Resolve variables from context
        resolved: dict[str, str] = {}
        for key, val in self.kwargs.items():
            try:
                resolved[key] = str(template.Variable(val).resolve(context))
            except (template.VariableDoesNotExist, TypeError):
                resolved[key] = val

        title = resolved.get("title", "")
        description = resolved.get("description", "")
        image = resolved.get("image", "")
        page_type = resolved.get("type", "website")
        canonical = resolved.get("canonical", "")

        parts: list[str] = []

        if title:
            parts.append(f"<title>{escape(title)}</title>")
            parts.append(f'<meta property="og:title" content="{escape(title)}">')
            parts.append(f'<meta name="twitter:title" content="{escape(title)}">')

        if description:
            parts.append(f'<meta name="description" content="{escape(description)}">')
            parts.append(f'<meta property="og:description" content="{escape(description)}">')
            parts.append(f'<meta name="twitter:description" content="{escape(description)}">')

        if image:
            parts.append(f'<meta property="og:image" content="{escape(image)}">')
            parts.append(f'<meta name="twitter:image" content="{escape(image)}">')
            parts.append('<meta name="twitter:card" content="summary_large_image">')
        else:
            parts.append('<meta name="twitter:card" content="summary">')

        parts.append(f'<meta property="og:type" content="{escape(page_type)}">')

        if canonical:
            parts.append(f'<link rel="canonical" href="{escape(canonical)}">')

        return mark_safe("\n".join(parts))


@register.tag("seo")
def do_seo(parser: template.base.Parser, token: template.base.Token) -> SeoNode:
    bits = token.split_contents()
    kwargs: dict[str, str] = {}
    for bit in bits[1:]:
        if "=" in bit:
            key, val = bit.split("=", 1)
            kwargs[key.strip()] = val.strip("'\"")
    return SeoNode(kwargs)

"""Layout cascade engine.

Resolves and renders nested __layout.html templates.
The rendering is inside-out: the page is rendered first, then wrapped
by the innermost layout, then by the next, up to the root layout.

Each layout uses {% page %} to mark where child content is injected.
The template tag reads from context['__page_content__'].
"""

from __future__ import annotations

from pathlib import Path

from django.http import HttpRequest
from django.template.loader import render_to_string


def render_with_layouts(
    template_name: str,
    context: dict,
    request: HttpRequest,
    layouts: list[Path],
    pages_dir: Path,
) -> str:
    """Render a page template wrapped in its layout chain.

    Args:
        template_name: Relative path of the page template (e.g., "blog/index.html")
        context: Template context dict
        request: The HTTP request
        layouts: List of __layout.html paths, ordered outermost first
        pages_dir: Absolute path to the pages/ directory

    Returns:
        Fully rendered HTML string with all layouts applied.
    """
    # Step 1: Render the page template itself
    content = render_to_string(template_name, context, request)

    # Step 2: Wrap with layouts from innermost to outermost
    # layouts is [root_layout, ..., innermost_layout], so reverse for wrapping
    for layout_path in reversed(layouts):
        layout_template = str(layout_path.relative_to(pages_dir)).replace("\\", "/")
        layout_context = {**context, "__page_content__": content}
        content = render_to_string(layout_template, layout_context, request)

    return content


def render_page_only(
    template_name: str,
    context: dict,
    request: HttpRequest,
) -> str:
    """Render just the page template without any layout wrapping.

    Used for SPA fragment responses (X-MangoFlow-SPA: true).
    """
    return render_to_string(template_name, context, request)

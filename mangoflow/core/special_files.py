"""Discovery and handling of special files (__error.html, __loading.html).

Error pages:
  __error.html files provide contextual error pages (404, 403, 500).
  They are discovered per-directory and inherit the layout cascade.

Loading pages:
  __loading.html files provide skeleton/loader content shown during
  SPA navigation. They are stored for the client runtime to use.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from django.http import HttpRequest, HttpResponse

from mangoflow.core.layouts import render_with_layouts


def find_error_template(
    pages_dir: Path,
    request_path: str,
) -> tuple[Path, list[Path]] | None:
    """Find the most specific __error.html for a given request path.

    Walks from the deepest matching directory up to root, looking for
    __error.html files. Returns (error_template_path, layout_chain) or None.
    """
    # Convert URL path to directory parts
    parts = [p for p in request_path.strip("/").split("/") if p]

    # Try from deepest to root
    for i in range(len(parts), -1, -1):
        dir_path = pages_dir / Path(*parts[:i]) if parts[:i] else pages_dir
        error_template = dir_path / "__error.html"
        if error_template.is_file():
            # Collect layout chain for this directory
            layouts = _collect_layouts(dir_path, pages_dir)
            return error_template, layouts

    return None


def render_error_page(
    pages_dir: Path,
    request: HttpRequest,
    status_code: int,
    error_message: str = "",
) -> HttpResponse | None:
    """Render a contextual error page if __error.html exists.

    Returns None if no error template is found (let Django's default handle it).
    """
    result = find_error_template(pages_dir, request.path)
    if result is None:
        return None

    error_path, layouts = result
    template_name = str(error_path.relative_to(pages_dir)).replace("\\", "/")

    context: dict[str, Any] = {
        "request": request,
        "error": {
            "status": status_code,
            "message": error_message,
            "path": request.path,
        },
    }

    is_spa = getattr(request, "is_spa_request", False)

    if is_spa or not layouts:
        from mangoflow.core.layouts import render_page_only

        html = render_page_only(template_name, context, request)
    else:
        html = render_with_layouts(template_name, context, request, layouts, pages_dir)

    return HttpResponse(html, status=status_code)


def find_loading_template(pages_dir: Path, request_path: str) -> Path | None:
    """Find the most specific __loading.html for a given request path."""
    parts = [p for p in request_path.strip("/").split("/") if p]

    for i in range(len(parts), -1, -1):
        dir_path = pages_dir / Path(*parts[:i]) if parts[:i] else pages_dir
        loading_template = dir_path / "__loading.html"
        if loading_template.is_file():
            return loading_template

    return None


def _collect_layouts(directory: Path, pages_dir: Path) -> list[Path]:
    """Collect __layout.html files from root to the given directory."""
    layouts: list[Path] = []
    current = pages_dir

    # Always check root first
    root_layout = current / "__layout.html"
    if root_layout.is_file():
        layouts.append(root_layout)

    # Walk down from root to target directory
    if directory != pages_dir:
        rel = directory.relative_to(pages_dir)
        for part in rel.parts:
            current = current / part
            layout = current / "__layout.html"
            if layout.is_file():
                layouts.append(layout)

    return layouts

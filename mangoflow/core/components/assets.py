"""Static assets for built-in components — served at /_mango/a11y.js."""

from __future__ import annotations

from pathlib import Path

from django.http import HttpResponse

_BEHAVIORS_PATH = Path(__file__).parent / "builtin" / "a11y" / "_behaviors.js"


def a11y_behaviors_js(request) -> HttpResponse:
    """Serve the a11y component behaviors (modal, tabs, menu, combobox, toast)."""
    try:
        content = _BEHAVIORS_PATH.read_text(encoding="utf-8")
    except FileNotFoundError:
        return HttpResponse("/* a11y behaviors missing */", content_type="application/javascript", status=404)

    response = HttpResponse(content, content_type="application/javascript; charset=utf-8")
    response["Cache-Control"] = "public, max-age=3600"
    return response

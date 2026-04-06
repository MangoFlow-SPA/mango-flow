"""Public shortcuts for MangoFlow.

Thin wrappers around Django utilities, importable from the top-level.
"""

from __future__ import annotations

from django.http import HttpResponseRedirect
from django.utils.http import urlencode


def redirect(url: str, **query_params: str) -> HttpResponseRedirect:
    """Redirect to a URL, optionally appending query parameters.

    Usage:
        return redirect('/login', next='/dashboard')
        # -> /login?next=%2Fdashboard
    """
    if query_params:
        url = f"{url}?{urlencode(query_params)}"
    return HttpResponseRedirect(url)


def toast(request: Any, message: str, type: str = "info", duration: int = 3000) -> None:
    """Add a toast notification to the current request.

    The toast data is stored on the request and included in the action response.

    Usage in actions:
        toast(request, 'Article created!', type='success')
    """
    if not hasattr(request, "_mango_toasts"):
        request._mango_toasts = []
    request._mango_toasts.append({
        "message": message,
        "type": type,
        "duration": duration,
    })


from typing import Any  # noqa: E402

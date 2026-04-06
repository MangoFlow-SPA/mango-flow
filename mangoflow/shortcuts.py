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

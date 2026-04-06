"""Route-level middleware execution.

Route middlewares are Python functions in __middleware.py files that
process requests/responses around the view. Unlike guards, they don't
block — they transform request/response (add headers, log, etc.).

A middleware function receives (request, response) and returns the response.
For "before" processing, the function receives (request,) and returns None or request.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any, Callable

from django.http import HttpRequest, HttpResponse


def execute_middleware_before(
    middleware_paths: list[Path],
    request: HttpRequest,
) -> HttpRequest:
    """Execute middleware 'before' phase (outermost first).

    Middleware functions that accept only (request) are called before the view.
    They can modify the request object.
    """
    for mw_path in middleware_paths:
        fns = _load_middleware_functions(mw_path)
        for fn in fns:
            if _is_before_middleware(fn):
                result = fn(request)
                if isinstance(result, HttpRequest):
                    request = result
    return request


def execute_middleware_after(
    middleware_paths: list[Path],
    request: HttpRequest,
    response: HttpResponse,
) -> HttpResponse:
    """Execute middleware 'after' phase (innermost first, reversed).

    Middleware functions that accept (request, response) are called after the view.
    They can modify the response.
    """
    for mw_path in reversed(middleware_paths):
        fns = _load_middleware_functions(mw_path)
        for fn in fns:
            if _is_after_middleware(fn):
                result = fn(request, response)
                if isinstance(result, HttpResponse):
                    response = result
    return response


def _load_middleware_functions(mw_path: Path) -> list:
    """Load all middleware functions from a __middleware.py file."""
    spec = importlib.util.spec_from_file_location(
        f"middleware_{mw_path.parent.name}", mw_path
    )
    if spec is None or spec.loader is None:
        return []

    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception:
        return []

    fns = []
    for name in dir(module):
        obj = getattr(module, name)
        if callable(obj) and getattr(obj, "_is_middleware", False):
            fns.append(obj)

    # Fallback: collect non-private callables
    if not fns:
        for name in dir(module):
            obj = getattr(module, name)
            if callable(obj) and not name.startswith("_") and name != "middleware":
                fns.append(obj)

    return fns


def _is_before_middleware(fn) -> bool:
    """Check if this is a 'before' middleware (accepts only request)."""
    import inspect

    sig = inspect.signature(fn)
    params = [p for p in sig.parameters.values() if p.name != "self"]
    return len(params) == 1


def _is_after_middleware(fn) -> bool:
    """Check if this is an 'after' middleware (accepts request + response)."""
    import inspect

    sig = inspect.signature(fn)
    params = [p for p in sig.parameters.values() if p.name != "self"]
    return len(params) >= 2

"""Route guard execution.

Guards are Python functions in __guard.py files that control access
to routes. They are executed in cascade (outermost first).

A guard returns:
  - None: access granted, continue to next guard / view
  - HttpResponse or redirect(): access denied, short-circuit
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

from django.http import HttpRequest, HttpResponse


def execute_guards(
    guard_paths: list[Path],
    request: HttpRequest,
    url_kwargs: dict[str, Any],
) -> HttpResponse | None:
    """Execute a chain of guard files in order (outermost first).

    Returns None if all guards pass, or an HttpResponse if a guard blocks.
    """
    for guard_path in guard_paths:
        guard_fns = _load_guard_functions(guard_path)
        for fn in guard_fns:
            result = fn(request, **url_kwargs) if _accepts_kwargs(fn) else fn(request)
            if result is not None:
                # Guard blocked — return the response
                if isinstance(result, HttpResponse):
                    return result
                # If it's not an HttpResponse, treat it as a signal to block
                # (shouldn't happen with correct usage, but be defensive)
                return HttpResponse("Forbidden", status=403)

    return None


def _load_guard_functions(guard_path: Path) -> list:
    """Load all @guard-decorated functions from a __guard.py file."""
    spec = importlib.util.spec_from_file_location(
        f"guard_{guard_path.parent.name}", guard_path
    )
    if spec is None or spec.loader is None:
        return []

    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception:
        return []

    # Collect all functions decorated with @guard (have _is_guard marker)
    # or all top-level callable functions as a fallback
    guard_fns = []
    for name in dir(module):
        obj = getattr(module, name)
        if callable(obj) and getattr(obj, "_is_guard", False):
            guard_fns.append(obj)

    # Fallback: if no @guard decorated functions, look for any function
    # named with common guard patterns
    if not guard_fns:
        for name in dir(module):
            obj = getattr(module, name)
            if callable(obj) and not name.startswith("_") and name != "guard":
                guard_fns.append(obj)

    return guard_fns


def _accepts_kwargs(fn) -> bool:
    """Check if a function accepts **kwargs or specific keyword args beyond request."""
    import inspect

    sig = inspect.signature(fn)
    params = list(sig.parameters.values())
    if len(params) <= 1:
        return False
    for p in params[1:]:
        if p.kind in (p.VAR_KEYWORD, p.KEYWORD_ONLY, p.POSITIONAL_OR_KEYWORD):
            return True
    return False

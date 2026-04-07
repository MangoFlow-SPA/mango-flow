"""@page_context decorator and discovery.

Co-located Python files (pages/blog/index.py alongside pages/blog/index.html)
can provide additional context via a @page_context decorated function.

The returned dict is merged into the template context, with page_context
taking priority over {% query %} results on key conflicts.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any, Callable

from django.http import HttpRequest


def page_context(fn: Callable) -> Callable:
    """Decorator marking a function as a page context provider.

    Usage in pages/blog/index.py:
        @page_context
        def context(request):
            return {'trending': Post.objects.filter(...)}
    """
    fn._is_page_context = True
    return fn


def load_page_context(
    page_template_path: Path,
    pages_dir: Path,
    request: HttpRequest,
    url_kwargs: dict[str, Any],
) -> dict[str, Any]:
    """Load and execute @page_context from a co-located .py file.

    Given pages/blog/index.html, looks for pages/blog/index.py.
    Returns the dict returned by the @page_context function, or {}
    if no co-located Python file exists.
    """
    # Derive .py path from .html path
    if page_template_path.suffix == ".html":
        py_path = page_template_path.with_suffix(".py")
    else:
        return {}

    if not py_path.is_file():
        return {}

    # Load the module
    module_name = f"page_ctx_{py_path.stem}_{id(py_path)}"
    spec = importlib.util.spec_from_file_location(module_name, py_path)
    if spec is None or spec.loader is None:
        return {}

    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as e:
        from django.conf import settings

        if settings.DEBUG:
            raise RuntimeError(
                f"Error loading page context from {py_path}: {e}"
            ) from e
        return {}

    # Find the @page_context function
    ctx_fn = None
    for name in dir(module):
        obj = getattr(module, name)
        if callable(obj) and getattr(obj, "_is_page_context", False):
            ctx_fn = obj
            break

    # Fallback: look for a function named 'context'
    if ctx_fn is None and hasattr(module, "context") and callable(module.context):
        ctx_fn = module.context

    if ctx_fn is None:
        return {}

    # Call the function (sync or async)
    import inspect

    sig = inspect.signature(ctx_fn)
    params = list(sig.parameters.keys())
    is_async = inspect.iscoroutinefunction(ctx_fn)

    if is_async:
        from asgiref.sync import async_to_sync
        if len(params) >= 2:
            result = async_to_sync(ctx_fn)(request, **url_kwargs)
        else:
            result = async_to_sync(ctx_fn)(request)
    elif len(params) >= 2:
        # context(request, slug=..., id=...)
        result = ctx_fn(request, **url_kwargs)
    else:
        result = ctx_fn(request)

    if isinstance(result, dict):
        return result

    return {}

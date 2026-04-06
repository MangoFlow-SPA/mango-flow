"""Public decorators for MangoFlow.

These are importable from the top-level: from mangoflow import guard, middleware
"""

from __future__ import annotations

from functools import wraps
from typing import Callable, Any


def guard(fn: Callable | None = None, **guard_kwargs: Any) -> Callable:
    """Mark a function as a route guard.

    Supports both @guard and @guard(param=value) syntax.

    Guards control access to routes. Return None to allow,
    or an HttpResponse/redirect() to deny.

    Usage:
        @guard
        def require_auth(request):
            if not request.user.is_authenticated:
                return redirect('/login')

        @guard(role='admin')
        def require_role(request, role='user'):
            if request.user.role != role:
                return redirect('/403')
    """
    def decorator(func: Callable) -> Callable:
        func._is_guard = True
        func._guard_kwargs = guard_kwargs

        if guard_kwargs:
            # Wrap the function to inject the guard kwargs
            @wraps(func)
            def wrapper(request, **url_kwargs):
                merged = {**guard_kwargs, **url_kwargs}
                return func(request, **merged)

            wrapper._is_guard = True
            wrapper._guard_kwargs = guard_kwargs
            return wrapper

        return func

    if fn is not None:
        # Called as @guard without parentheses
        return decorator(fn)

    # Called as @guard(...) with parameters
    return decorator


def middleware(fn: Callable) -> Callable:
    """Mark a function as a route middleware.

    Middlewares process requests/responses around the view.
    They don't block — they transform.

    Usage in __middleware.py:
        from mangoflow import middleware

        @middleware
        def add_headers(request, response):
            response['X-Custom'] = 'value'
            return response
    """
    fn._is_middleware = True
    return fn

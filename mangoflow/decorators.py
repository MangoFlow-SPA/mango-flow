"""Public decorators for MangoFlow.

These are importable from the top-level: from mangoflow import guard, middleware
"""

from __future__ import annotations

from functools import wraps
from typing import Callable


def guard(fn: Callable) -> Callable:
    """Mark a function as a route guard.

    Guards control access to routes. Return None to allow,
    or an HttpResponse/redirect() to deny.

    Usage in __guard.py:
        from mangoflow import guard, redirect

        @guard
        def require_auth(request):
            if not request.user.is_authenticated:
                return redirect('/login')
    """
    fn._is_guard = True
    return fn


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

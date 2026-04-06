"""@action decorator for server actions.

Marks a function as a server action and stores metadata used by
the registry and executor.

Usage:
    @action
    def create_post(request, title: str, content: str):
        ...

    @action(auth_required=True, rate_limit='10/m', atomic=True)
    def delete_post(request, post_id: int):
        ...
"""

from __future__ import annotations

from functools import wraps
from typing import Any, Callable


def action(
    fn: Callable | None = None,
    *,
    auth_required: bool = False,
    rate_limit: str = "",
    atomic: bool = True,
    stream: bool = False,
    public: bool = False,
    timeout: int = 30,
    permissions: list[str] | None = None,
) -> Callable:
    """Decorator to register a function as a server action.

    Supports both @action and @action(options...) syntax.
    """
    def decorator(func: Callable) -> Callable:
        func._is_action = True
        func._action_meta = ActionMeta(
            auth_required=auth_required,
            rate_limit=rate_limit,
            atomic=atomic,
            stream=stream,
            public=public,
            timeout=timeout,
            permissions=permissions or [],
        )
        return func

    if fn is not None:
        # Called as @action without parentheses
        return decorator(fn)

    # Called as @action(...) with options
    return decorator


class ActionMeta:
    """Metadata for a server action."""

    __slots__ = (
        "auth_required", "rate_limit", "atomic", "stream",
        "public", "timeout", "permissions",
    )

    def __init__(
        self,
        auth_required: bool = False,
        rate_limit: str = "",
        atomic: bool = True,
        stream: bool = False,
        public: bool = False,
        timeout: int = 30,
        permissions: list[str] | None = None,
    ):
        self.auth_required = auth_required
        self.rate_limit = rate_limit
        self.atomic = atomic
        self.stream = stream
        self.public = public
        self.timeout = timeout
        self.permissions = permissions or []

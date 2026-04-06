"""Auth context processor — adds user/is_authenticated to all templates."""

from __future__ import annotations

from typing import Any


def auth_context(request) -> dict[str, Any]:
    """Add auth-related variables to the template context."""
    user = getattr(request, "user", None)
    return {
        "user": user,
        "is_authenticated": user.is_authenticated if user else False,
    }

"""Pre-built auth guards for MangoFlow.

Usage in __guard.py:
    from mangoflow.core.auth.guards import require_auth, require_role
"""

from __future__ import annotations

from django.http import HttpResponse

from mangoflow.decorators import guard
from mangoflow.shortcuts import redirect


@guard
def require_auth(request):
    """Require authenticated user. Redirects to login if not."""
    if not request.user.is_authenticated:
        from django.conf import settings

        config = getattr(settings, "MANGOFLOW_CONFIG", None)
        login_url = config.auth.login_url if config else "/login"
        return redirect(login_url, next=request.path)


@guard(role="admin")
def require_admin(request, role="admin"):
    """Require admin role."""
    if not request.user.is_authenticated:
        return HttpResponse("Authentication required", status=401)
    if not request.user.is_staff:
        return HttpResponse("Admin access required", status=403)


def require_role(role: str):
    """Factory for role-based guards.

    Usage:
        # In __guard.py
        from mangoflow.core.auth.guards import require_role
        check = require_role('editor')
    """
    @guard(role=role)
    def _guard(request, role=""):
        if not request.user.is_authenticated:
            return HttpResponse("Authentication required", status=401)
        user_role = getattr(request.user, "role", "")
        if user_role != role:
            return HttpResponse(f"Role '{role}' required", status=403)

    return _guard


def require_permission(perm: str):
    """Factory for permission-based guards.

    Usage:
        check = require_permission('blog.add_post')
    """
    @guard
    def _guard(request):
        if not request.user.is_authenticated:
            return HttpResponse("Authentication required", status=401)
        if not request.user.has_perm(perm):
            return HttpResponse(f"Permission '{perm}' required", status=403)

    return _guard

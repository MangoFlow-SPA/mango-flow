"""Auto-configure django-debug-toolbar when DEBUG is True and the package is installed."""

from __future__ import annotations

from typing import Any


def autoconfigure_debug_toolbar(settings: dict[str, Any]) -> bool:
    """Inject debug-toolbar into INSTALLED_APPS / MIDDLEWARE / INTERNAL_IPS.

    Returns True if installed, False if the package is missing.
    Idempotent — safe to call repeatedly.
    """
    if not settings.get("DEBUG"):
        return False
    try:
        import debug_toolbar  # noqa: F401
    except ImportError:
        return False

    apps = settings.setdefault("INSTALLED_APPS", [])
    if "debug_toolbar" not in apps:
        apps.append("debug_toolbar")

    middleware = settings.setdefault("MIDDLEWARE", [])
    mw_path = "debug_toolbar.middleware.DebugToolbarMiddleware"
    if mw_path not in middleware:
        # Insert after GZip if present, else after first entry
        try:
            idx = next(i for i, m in enumerate(middleware) if "GZip" in m) + 1
        except StopIteration:
            idx = 1 if middleware else 0
        middleware.insert(idx, mw_path)

    internal = settings.setdefault("INTERNAL_IPS", [])
    for ip in ("127.0.0.1", "::1"):
        if ip not in internal:
            internal.append(ip)

    settings.setdefault("DEBUG_TOOLBAR_CONFIG", {
        "SHOW_TOOLBAR_CALLBACK": "mangoflow.core.devtools.debug_toolbar.show_toolbar",
    })
    return True


def show_toolbar(request) -> bool:
    """Default callback — show toolbar if DEBUG is on and request is not from a bot."""
    from django.conf import settings
    if not getattr(settings, "DEBUG", False):
        return False
    ua = request.META.get("HTTP_USER_AGENT", "").lower()
    if "bot" in ua or "spider" in ua:
        return False
    return True

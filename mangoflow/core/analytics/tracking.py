"""Server-side analytics tracking and provider script generation."""

from __future__ import annotations

from typing import Any

from django.utils.html import escape


def track(event: str, props: dict[str, Any] | None = None, request: Any = None) -> None:
    """Track a server-side event. Logs for now; future: send to provider API."""
    import logging

    logger = logging.getLogger("mangoflow.analytics")
    logger.info("track: %s %s", event, props or {})


def get_provider_script(provider: str, tracking_id: str) -> str:
    """Generate the analytics provider script tag for the page head."""
    if provider == "gtag":
        return (
            f'<script async src="https://www.googletagmanager.com/gtag/js?id={escape(tracking_id)}"></script>'
            f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}'
            f'gtag("js",new Date());gtag("config","{escape(tracking_id)}");</script>'
        )
    elif provider == "plausible":
        return f'<script defer data-domain="{escape(tracking_id)}" src="https://plausible.io/js/script.js"></script>'
    elif provider == "matomo":
        return f'<!-- Matomo tracking for {escape(tracking_id)} -->'
    return ""


def should_track(request: Any) -> bool:
    """Check if tracking should be active (respects Do Not Track)."""
    if request is None:
        return True

    from django.conf import settings

    config = getattr(settings, "MANGOFLOW_CONFIG", None)
    if config and hasattr(config, "analytics"):
        if getattr(config.analytics, "respect_dnt", True):
            dnt = request.META.get("HTTP_DNT", "")
            if dnt == "1":
                return False
    return True

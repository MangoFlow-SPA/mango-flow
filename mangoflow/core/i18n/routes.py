"""Localized routes for MangoFlow.

When config.i18n.languages has multiple entries and url_prefix=True,
URL patterns are wrapped with i18n_patterns to prefix them with /<lang>/.
"""

from __future__ import annotations

from typing import Any


def wrap_with_i18n_patterns(urlpatterns: list, config: Any) -> list:
    """Wrap urlpatterns with Django's i18n_patterns when localized routes are enabled.

    Returns a new list with framework endpoints unchanged but page routes
    prefixed with /<lang>/.
    """
    i18n = getattr(config, "i18n", None)
    if i18n is None:
        return urlpatterns

    languages = getattr(i18n, "languages", [])
    url_prefix = getattr(i18n, "url_prefix", False)

    if not url_prefix or len(languages) <= 1:
        return urlpatterns

    from django.conf.urls.i18n import i18n_patterns

    # Separate framework endpoints (no prefix) from page routes (prefix)
    framework_paths: list = []
    page_paths: list = []

    for pattern in urlpatterns:
        # Framework patterns: _mango/, health, robots.txt, sitemap.xml, api/
        pattern_str = str(getattr(pattern, "pattern", ""))
        if any(pattern_str.startswith(p) for p in ("_mango/", "health", "robots", "sitemap", "api/", "manifest", "sw.js", "admin/")):
            framework_paths.append(pattern)
        else:
            page_paths.append(pattern)

    # Wrap page paths with i18n_patterns
    if page_paths:
        wrapped = i18n_patterns(*page_paths, prefix_default_language=False)
        return framework_paths + list(wrapped)

    return framework_paths

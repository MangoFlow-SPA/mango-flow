"""MangoFlow feature flags system.

Usage:
    from mangoflow.core.features import feature_enabled

    if feature_enabled('new_checkout', request):
        ...
"""

from mangoflow.core.features.engine import feature_enabled

__all__ = ["feature_enabled"]

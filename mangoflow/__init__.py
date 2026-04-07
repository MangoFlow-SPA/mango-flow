"""MangoFlow — The Full-Stack SPA Framework Built on Django."""

__version__ = "0.1.0"

default_app_config = "mangoflow.apps.MangoFlowConfig"

# Public API — imported lazily to avoid circular imports at CLI startup
from mangoflow.conf.config import Config
from mangoflow.decorators import guard, middleware
from mangoflow.shortcuts import redirect, toast
from mangoflow.core.page_context import page_context
from mangoflow.core.actions.decorator import action
from mangoflow.core.stores.decorator import store, persist
from mangoflow.core.stores.mutations import mutations
from mangoflow.core.stores.computed import computed
from mangoflow.core.stores.helpers import store_update

from mangoflow.core.features import feature_enabled
from mangoflow.core.analytics import track
from mangoflow.core.plugins import Plugin
from mangoflow.core.actions.streaming import stream
from mangoflow.core.tasks import task
from mangoflow.core.static_gen import static_paths, invalidate_page
from mangoflow.core.notifications import notify

# VersionedModel requires Django setup (it's a Model subclass)
# Import via: from mangoflow.core.concurrency import VersionedModel

__all__ = [
    "Config", "guard", "middleware", "redirect", "toast",
    "page_context", "action", "task",
    "store", "persist", "mutations", "computed", "store_update",
    "feature_enabled", "track", "Plugin", "stream",
    "static_paths", "invalidate_page", "notify",
    "__version__",
]

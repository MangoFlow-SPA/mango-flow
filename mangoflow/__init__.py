"""MangoFlow — The Full-Stack SPA Framework Built on Django."""

__version__ = "0.1.0"

default_app_config = "mangoflow.apps.MangoFlowConfig"

# Public API — imported lazily to avoid circular imports at CLI startup
from mangoflow.conf.config import Config
from mangoflow.decorators import guard, middleware
from mangoflow.shortcuts import redirect
from mangoflow.core.page_context import page_context

__all__ = ["Config", "guard", "middleware", "redirect", "page_context", "__version__"]

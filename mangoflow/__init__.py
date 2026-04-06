"""MangoFlow — The Full-Stack SPA Framework Built on Django."""

__version__ = "0.1.0"

default_app_config = "mangoflow.apps.MangoFlowConfig"

# Public API — imported lazily to avoid circular imports at CLI startup
from mangoflow.conf.config import Config

__all__ = ["Config", "__version__"]

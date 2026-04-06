"""Logging configuration for MangoFlow projects."""

from __future__ import annotations

from typing import Any


def configure_logging(log_config: Any) -> dict[str, Any]:
    """Generate Django LOGGING dict from Config.Logging."""
    level = getattr(log_config, "level", "DEBUG").upper()
    fmt = getattr(log_config, "format", "rich")

    handler_class = {
        "rich": "rich.logging.RichHandler",
        "json": "logging.StreamHandler",
        "simple": "logging.StreamHandler",
    }.get(fmt, "logging.StreamHandler")

    formatter = "json" if fmt == "json" else "verbose"

    return {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "verbose": {
                "format": "[{asctime}] {levelname} {name}: {message}",
                "style": "{",
            },
            "json": {
                "format": '{{"time":"{asctime}","level":"{levelname}","logger":"{name}","message":"{message}"}}',
                "style": "{",
            },
        },
        "handlers": {
            "console": {
                "class": handler_class,
                "level": level,
                **({"formatter": formatter} if fmt != "rich" else {}),
            },
        },
        "loggers": {
            "mangoflow": {
                "handlers": ["console"],
                "level": level,
                "propagate": False,
            },
            "django": {
                "handlers": ["console"],
                "level": "WARNING",
                "propagate": False,
            },
        },
        "root": {
            "handlers": ["console"],
            "level": level,
        },
    }

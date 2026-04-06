"""Apply MANGO_* environment variable overrides to a Config object.

Mapping convention:
  MANGO_DEBUG          -> config.debug
  MANGO_SECRET_KEY     -> config.secret_key
  MANGO_DATABASE_URL   -> config.database.url
  MANGO_DATABASE_ENGINE -> config.database.engine
  MANGO_CACHE_URL      -> config.cache.url
  etc.

For nested fields, the pattern is MANGO_{SECTION}_{FIELD}.
"""

from __future__ import annotations

import os
from dataclasses import fields, is_dataclass
from typing import Any, get_type_hints


# Mapping of MANGO_* env var names to (section, field) paths
# Top-level fields
_TOP_LEVEL_MAP: dict[str, str] = {
    "MANGO_DEBUG": "debug",
    "MANGO_SECRET_KEY": "secret_key",
    "MANGO_NAME": "name",
}

# Nested fields: MANGO_{SECTION}_{FIELD} -> (section_attr, field_attr)
_NESTED_MAP: dict[str, tuple[str, str]] = {
    "MANGO_DATABASE_URL": ("database", "url"),
    "MANGO_DATABASE_ENGINE": ("database", "engine"),
    "MANGO_DATABASE_NAME": ("database", "name"),
    "MANGO_DATABASE_HOST": ("database", "host"),
    "MANGO_DATABASE_PORT": ("database", "port"),
    "MANGO_DATABASE_USER": ("database", "user"),
    "MANGO_DATABASE_PASSWORD": ("database", "password"),
    "MANGO_CACHE_BACKEND": ("cache", "backend"),
    "MANGO_CACHE_URL": ("cache", "url"),
    "MANGO_CACHE_TIMEOUT": ("cache", "timeout"),
    "MANGO_EMAIL_BACKEND": ("email", "backend"),
    "MANGO_EMAIL_HOST": ("email", "host"),
    "MANGO_EMAIL_PORT": ("email", "port"),
    "MANGO_EMAIL_HOST_PASSWORD": ("email", "password"),
    "MANGO_REALTIME_URL": ("realtime", "url"),
    "MANGO_REALTIME_ENGINE": ("realtime", "engine"),
    "MANGO_I18N_DEFAULT_LANGUAGE": ("i18n", "default_language"),
    "MANGO_I18N_TIMEZONE": ("i18n", "timezone"),
    "MANGO_STATIC_URL": ("static", "url"),
    "MANGO_STATIC_CDN": ("static", "cdn"),
    "MANGO_MEDIA_URL": ("media", "url"),
    "MANGO_MEDIA_STORAGE": ("media", "storage"),
    "MANGO_LOGGING_LEVEL": ("logging", "level"),
    "MANGO_LOGGING_FORMAT": ("logging", "format"),
    "MANGO_SECURITY_ALLOWED_HOSTS": ("security", "allowed_hosts"),
    "MANGO_SECURITY_CORS_ORIGINS": ("security", "cors_origins"),
}


def apply_env_overrides(config: Any) -> None:
    """Mutate a Config object by applying MANGO_* env var overrides."""
    # Top-level overrides
    for env_key, attr in _TOP_LEVEL_MAP.items():
        value = os.environ.get(env_key)
        if value is not None:
            _set_typed(config, attr, value)

    # Nested overrides
    for env_key, (section_attr, field_attr) in _NESTED_MAP.items():
        value = os.environ.get(env_key)
        if value is not None:
            section = getattr(config, section_attr)
            _set_typed(section, field_attr, value)


def _set_typed(obj: Any, attr: str, raw_value: str) -> None:
    """Set an attribute on a dataclass, casting the string value to the correct type."""
    current = getattr(obj, attr, None)

    if isinstance(current, bool) or _field_type_is(obj, attr, bool):
        setattr(obj, attr, raw_value.lower() in ("true", "1", "yes", "on"))
    elif isinstance(current, int) or _field_type_is(obj, attr, int):
        setattr(obj, attr, int(raw_value))
    elif isinstance(current, list) or _field_type_is(obj, attr, list):
        # Comma-separated list
        setattr(obj, attr, [v.strip() for v in raw_value.split(",") if v.strip()])
    else:
        setattr(obj, attr, raw_value)


def _field_type_is(obj: Any, attr: str, expected_type: type) -> bool:
    """Check if a dataclass field has the expected type."""
    if not is_dataclass(obj):
        return False
    for f in fields(obj):
        if f.name == attr:
            return f.type is expected_type or (isinstance(f.type, str) and f.type == expected_type.__name__)
    return False

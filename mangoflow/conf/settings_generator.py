"""Generate a Django settings dict from a MangoFlow Config object."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from mangoflow.conf.secret_key import resolve_secret_key


def generate_settings(config: Any, project_dir: Path) -> dict[str, Any]:
    """Convert a MangoFlow Config into a Django-compatible settings dict."""
    settings: dict[str, Any] = {}

    # -- Core --
    settings["DEBUG"] = config.debug
    settings["SECRET_KEY"] = resolve_secret_key(config.secret_key, config.debug, project_dir)
    settings["ROOT_URLCONF"] = "mangoflow.core._urls"
    settings["WSGI_APPLICATION"] = None
    settings["DEFAULT_AUTO_FIELD"] = "django.db.models.BigAutoField"

    # -- Security --
    settings["ALLOWED_HOSTS"] = config.security.allowed_hosts

    # -- Database --
    settings["DATABASES"] = _build_databases(config.database, project_dir)

    # -- Installed apps --
    base_apps = [
        "django.contrib.admin",
        "django.contrib.auth",
        "django.contrib.contenttypes",
        "django.contrib.sessions",
        "django.contrib.messages",
        "django.contrib.staticfiles",
        "django.contrib.humanize",
        "mangoflow",
    ]
    extra_apps = config.django_settings.get("INSTALLED_APPS_EXTRA", [])
    settings["INSTALLED_APPS"] = base_apps + extra_apps

    # -- Middleware --
    base_middleware = [
        "django.middleware.security.SecurityMiddleware",
        "django.middleware.gzip.GZipMiddleware",
        "django.contrib.sessions.middleware.SessionMiddleware",
        "django.middleware.common.CommonMiddleware",
        "django.middleware.csrf.CsrfViewMiddleware",
        "django.contrib.auth.middleware.AuthenticationMiddleware",
        "django.contrib.messages.middleware.MessageMiddleware",
        "django.middleware.clickjacking.XFrameOptionsMiddleware",
        "mangoflow.core.spa.SPAMiddleware",
        "mangoflow.core.logging.middleware.RequestLoggingMiddleware",
    ]
    # CORS middleware — if origins configured
    if config.security.cors_origins:
        base_middleware.insert(2, "mangoflow.core.cors.CORSMiddleware")
    # Timezone middleware — if i18n.use_tz
    if config.i18n.use_tz:
        base_middleware.append("mangoflow.core.i18n.middleware.TimezoneMiddleware")
    # Locale middleware — if multiple languages
    if len(config.i18n.languages) > 1:
        base_middleware.insert(3, "django.middleware.locale.LocaleMiddleware")
    # ETag middleware for API JSON responses
    base_middleware.append("mangoflow.core.concurrency.etag.ETagMiddleware")
    # Dev-only middleware
    if config.debug:
        base_middleware.append("mangoflow.core.compiler.n_plus_one.NPlusOneMiddleware")
        base_middleware.append("mangoflow.core.devtools.error_overlay.ErrorOverlayMiddleware")
    settings["MIDDLEWARE"] = base_middleware

    # -- Templates --
    settings["TEMPLATES"] = [
        {
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "DIRS": [
                str(project_dir / "pages"),
                str(project_dir / "components"),
                str(project_dir / "templates"),
                str(Path(__file__).parent.parent / "core" / "email" / "templates"),
                str(Path(__file__).parent.parent / "core" / "components" / "builtin"),
            ],
            "APP_DIRS": True,
            "OPTIONS": {
                "context_processors": [
                    "django.template.context_processors.debug",
                    "django.template.context_processors.request",
                    "django.contrib.auth.context_processors.auth",
                    "django.contrib.messages.context_processors.messages",
                    "mangoflow.core.auth.context.auth_context",
                ],
                "builtins": [
                    "mangoflow.templatetags.mangoflow_tags",
                    "mangoflow.templatetags.query_tags",
                    "mangoflow.templatetags.form_tags",
                    "mangoflow.templatetags.pagination_tags",
                    "mangoflow.core.seo.tags",
                    "mangoflow.core.i18n.tags",
                    "mangoflow.templatetags.feature_tags",
                    "mangoflow.templatetags.route_tags",
                    "mangoflow.core.i18n.filters",
                    "mangoflow.templatetags.realtime_tags",
                    "mangoflow.templatetags.dataviz_tags",
                ],
            },
        }
    ]

    # -- Cache --
    settings["CACHES"] = _build_caches(config.cache)

    # -- Static files --
    settings["STATIC_URL"] = config.static.url
    settings["STATICFILES_DIRS"] = [str(project_dir / "static")]
    settings["STATIC_ROOT"] = str(project_dir / "dist" / "staticfiles")

    # -- Media --
    settings["MEDIA_URL"] = config.media.url
    settings["MEDIA_ROOT"] = str(project_dir / "media")

    # -- i18n --
    settings["LANGUAGE_CODE"] = config.i18n.default_language
    settings["TIME_ZONE"] = config.i18n.timezone
    settings["USE_I18N"] = config.i18n.use_i18n
    settings["USE_TZ"] = config.i18n.use_tz

    # -- Email --
    settings.update(_build_email(config.email))

    # -- Logging --
    from mangoflow.core.logging.config import configure_logging

    settings["LOGGING"] = configure_logging(config.logging)

    # -- Merge raw django_settings (escape hatch) --
    for key, value in config.django_settings.items():
        if key == "INSTALLED_APPS_EXTRA":
            continue  # Already handled
        settings[key] = value

    # Store config reference for internal use
    settings["MANGOFLOW_CONFIG"] = config
    settings["MANGOFLOW_PROJECT_DIR"] = str(project_dir)

    return settings


def _build_databases(db_config: Any, project_dir: Path) -> dict[str, Any]:
    """Build Django DATABASES dict from Config.Database."""
    if db_config.url:
        # Parse database URL
        return {"default": _parse_db_url(db_config.url)}

    engine_map = {
        "sqlite": "django.db.backends.sqlite3",
        "postgresql": "django.db.backends.postgresql",
        "mysql": "django.db.backends.mysql",
        "oracle": "django.db.backends.oracle",
    }

    engine = engine_map.get(db_config.engine, db_config.engine)
    db_name = db_config.name or str(project_dir / "db.sqlite3")

    db_dict: dict[str, Any] = {
        "ENGINE": engine,
        "NAME": db_name,
    }

    if db_config.engine != "sqlite":
        if db_config.host:
            db_dict["HOST"] = db_config.host
        if db_config.port:
            db_dict["PORT"] = db_config.port
        if db_config.user:
            db_dict["USER"] = db_config.user
        if db_config.password:
            db_dict["PASSWORD"] = db_config.password

    return {"default": db_dict}


def _parse_db_url(url: str) -> dict[str, Any]:
    """Parse a database URL into a Django DATABASES entry. Basic implementation."""
    # For now, support the most common format: engine://user:pass@host:port/dbname
    from urllib.parse import urlparse

    parsed = urlparse(url)

    engine_map = {
        "postgresql": "django.db.backends.postgresql",
        "postgres": "django.db.backends.postgresql",
        "mysql": "django.db.backends.mysql",
        "sqlite": "django.db.backends.sqlite3",
    }

    engine = engine_map.get(parsed.scheme, f"django.db.backends.{parsed.scheme}")

    return {
        "ENGINE": engine,
        "NAME": parsed.path.lstrip("/"),
        "USER": parsed.username or "",
        "PASSWORD": parsed.password or "",
        "HOST": parsed.hostname or "",
        "PORT": parsed.port or "",
    }


def _build_caches(cache_config: Any) -> dict[str, Any]:
    """Build Django CACHES dict from Config.Cache."""
    backend_map = {
        "memory": "django.core.cache.backends.locmem.LocMemCache",
        "redis": "django.core.cache.backends.redis.RedisCache",
        "memcached": "django.core.cache.backends.memcached.PyMemcacheCache",
        "db": "django.core.cache.backends.db.DatabaseCache",
        "file": "django.core.cache.backends.filebased.FileBasedCache",
        "dummy": "django.core.cache.backends.dummy.DummyCache",
    }

    backend = backend_map.get(cache_config.backend, cache_config.backend)
    cache_dict: dict[str, Any] = {
        "BACKEND": backend,
        "TIMEOUT": cache_config.timeout,
    }

    if cache_config.url:
        cache_dict["LOCATION"] = cache_config.url

    return {"default": cache_dict}


def _build_email(email_config: Any) -> dict[str, Any]:
    """Build Django email settings from Config.Email."""
    backend_map = {
        "smtp": "django.core.mail.backends.smtp.EmailBackend",
        "console": "django.core.mail.backends.console.EmailBackend",
        "file": "django.core.mail.backends.filebased.EmailBackend",
        "memory": "django.core.mail.backends.locmem.EmailBackend",
    }

    result: dict[str, Any] = {
        "EMAIL_BACKEND": backend_map.get(email_config.backend, email_config.backend),
    }

    if email_config.host:
        result["EMAIL_HOST"] = email_config.host
    if email_config.port:
        result["EMAIL_PORT"] = email_config.port
    if email_config.use_tls:
        result["EMAIL_USE_TLS"] = email_config.use_tls

    return result

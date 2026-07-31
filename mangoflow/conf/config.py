"""MangoFlow Config class — typed configuration for the entire project."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Config:
    """Central configuration for a MangoFlow project."""

    name: str = "mangoflow_project"
    debug: bool = True
    secret_key: str = "auto"

    database: Config.Database = field(default_factory=lambda: Config.Database())
    build: Config.Build = field(default_factory=lambda: Config.Build())
    auth: Config.Auth = field(default_factory=lambda: Config.Auth())
    cache: Config.Cache = field(default_factory=lambda: Config.Cache())
    email: Config.Email = field(default_factory=lambda: Config.Email())
    realtime: Config.Realtime = field(default_factory=lambda: Config.Realtime())
    i18n: Config.I18n = field(default_factory=lambda: Config.I18n())
    security: Config.Security = field(default_factory=lambda: Config.Security())
    static: Config.Static = field(default_factory=lambda: Config.Static())
    media: Config.Media = field(default_factory=lambda: Config.Media())
    logging: Config.Logging = field(default_factory=lambda: Config.Logging())
    deploy: Config.Deploy = field(default_factory=lambda: Config.Deploy())
    features: Config.Features = field(default_factory=lambda: Config.Features())
    analytics: Config.Analytics = field(default_factory=lambda: Config.Analytics())
    pwa: Config.PWA = field(default_factory=lambda: Config.PWA())

    # Plugins
    plugins: list[str] = field(default_factory=list)

    # Escape hatch for raw Django settings
    django_settings: dict[str, Any] = field(default_factory=dict)

    # Extra URL patterns for coexistence with classic Django
    extra_urlpatterns: list[Any] = field(default_factory=list)

    @dataclass
    class Database:
        engine: str = "sqlite"
        name: str = ""
        host: str = ""
        port: int = 0
        user: str = ""
        password: str = ""
        url: str = ""

    @dataclass
    class Build:
        css: str = "tailwind"
        minify: bool = True
        code_splitting: bool = True
        prefetch: str = "viewport"
        sourcemaps: str = "hidden"
        chart_js_url: str = ""  # Override the Chart.js bundle URL used by {% chart %}

    @dataclass
    class Auth:
        enabled: bool = False
        model: str = "auth.User"
        providers: list[str] = field(default_factory=lambda: ["email"])
        session_engine: str = "db"
        login_url: str = "/login"
        login_redirect: str = "/"
        auth_required_default: bool = False  # Default for @action without explicit auth_required
        jwt_secret: str = ""  # Defaults to SECRET_KEY
        jwt_access_lifetime: int = 300  # 5 minutes
        jwt_refresh_lifetime: int = 604800  # 7 days
        oauth: dict[str, Any] = field(default_factory=dict)  # provider -> {client_id, client_secret}

    @dataclass
    class Cache:
        backend: str = "memory"
        url: str = ""
        timeout: int = 300

    @dataclass
    class Email:
        backend: str = "console"
        host: str = ""
        port: int = 587
        use_tls: bool = True

    @dataclass
    class Realtime:
        enabled: bool = False
        engine: str = "memory"
        url: str = ""

    @dataclass
    class I18n:
        default_language: str = "en"
        languages: list[str] = field(default_factory=lambda: ["en"])
        timezone: str = "UTC"
        use_i18n: bool = True
        use_l10n: bool = True
        use_tz: bool = True
        url_prefix: bool = False  # /fr/blog, /en/blog when True

    @dataclass
    class Security:
        csrf: bool = True
        cors_origins: list[str] = field(default_factory=list)
        allowed_hosts: list[str] = field(default_factory=lambda: ["*"])
        ssl_redirect: bool = False

    @dataclass
    class Static:
        url: str = "/static/"
        cdn: str = ""

    @dataclass
    class Media:
        url: str = "/media/"
        storage: str = "local"
        max_upload_size: str = "10MB"

    @dataclass
    class Logging:
        level: str = "DEBUG"
        format: str = "rich"
        file: str = ""

    @dataclass
    class Deploy:
        target: str = "docker"
        workers: int = 4

    @dataclass
    class Features:
        flags: dict[str, Any] = field(default_factory=dict)
        backend: str = "config"  # config | database

    @dataclass
    class Analytics:
        provider: str = "none"  # none | gtag | plausible | matomo
        tracking_id: str = ""
        respect_dnt: bool = True

    @dataclass
    class PWA:
        enabled: bool = False
        name: str = ""
        short_name: str = ""
        theme_color: str = "#e94560"

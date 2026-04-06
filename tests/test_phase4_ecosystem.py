"""Tests for Phase 4 Steps 4-7: admin, logging, health, SEO, email, i18n."""

import pytest
from django.test import RequestFactory
from django.template import Template, Context


# ── Health Checks ──


@pytest.mark.django_db
class TestHealthChecks:
    def test_health_endpoint(self):
        from mangoflow.core.health import health_check

        rf = RequestFactory()
        response = health_check(rf.get("/health"))
        assert response.status_code == 200
        import json

        data = json.loads(response.content)
        assert data["status"] == "healthy"

    def test_health_ready_ok(self):
        from mangoflow.core.health import health_ready

        rf = RequestFactory()
        response = health_ready(rf.get("/health/ready"))
        assert response.status_code == 200

        import json

        data = json.loads(response.content)
        assert "checks" in data
        assert data["checks"]["database"]["status"] == "up"


# ── Logging ──


class TestLogging:
    def test_configure_logging_rich(self):
        from mangoflow.core.logging.config import configure_logging
        from mangoflow.conf.config import Config

        config = Config.Logging(format="rich", level="DEBUG")
        result = configure_logging(config)
        assert result["version"] == 1
        assert "console" in result["handlers"]
        assert result["handlers"]["console"]["class"] == "rich.logging.RichHandler"

    def test_configure_logging_json(self):
        from mangoflow.core.logging.config import configure_logging
        from mangoflow.conf.config import Config

        config = Config.Logging(format="json", level="INFO")
        result = configure_logging(config)
        assert result["handlers"]["console"]["level"] == "INFO"


# ── SEO ──


class TestSEO:
    def test_seo_tag_title(self):
        tpl = Template('{% seo title="My Page" %}')
        html = tpl.render(Context({}))
        assert "<title>My Page</title>" in html

    def test_seo_tag_og_tags(self):
        tpl = Template('{% seo title="Blog" description="A blog" %}')
        html = tpl.render(Context({}))
        assert 'og:title' in html
        assert 'og:description' in html

    def test_seo_tag_twitter_card(self):
        tpl = Template('{% seo title="Post" image="https://img.jpg" %}')
        html = tpl.render(Context({}))
        assert "twitter:card" in html
        assert "summary_large_image" in html

    def test_seo_tag_canonical(self):
        tpl = Template('{% seo title="X" canonical="/about" %}')
        html = tpl.render(Context({}))
        assert 'rel="canonical"' in html
        assert "/about" in html

    def test_robots_txt(self):
        from mangoflow.core.seo.views import robots_txt

        rf = RequestFactory()
        response = robots_txt(rf.get("/robots.txt"))
        assert response.status_code == 200
        assert "User-agent" in response.content.decode()
        assert "sitemap.xml" in response.content.decode().lower()


# ── Email ──


class TestEmail:
    def test_send_basic(self, settings):
        settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

        from mangoflow.core.email.sender import send
        from django.core import mail

        result = send(to="test@example.com", subject="Hello", body="World")
        assert result == 1
        assert len(mail.outbox) == 1
        assert mail.outbox[0].subject == "Hello"

    def test_email_settings_mapping(self, tmp_path):
        from mangoflow.conf.config import Config
        from mangoflow.conf.settings_generator import generate_settings

        config = Config(
            secret_key="test",
            email=Config.Email(backend="console"),
        )
        s = generate_settings(config, tmp_path)
        assert s["EMAIL_BACKEND"] == "django.core.mail.backends.console.EmailBackend"


# ── i18n ──


class TestI18n:
    def test_trans_tag_without_load(self):
        """{% trans %} should work without {% load i18n %}."""
        tpl = Template('{% trans "Hello" %}')
        html = tpl.render(Context({}))
        assert "Hello" in html

    def test_i18n_settings(self, tmp_path):
        from mangoflow.conf.config import Config
        from mangoflow.conf.settings_generator import generate_settings

        config = Config(
            secret_key="test",
            i18n=Config.I18n(default_language="fr", timezone="Europe/Paris"),
        )
        s = generate_settings(config, tmp_path)
        assert s["LANGUAGE_CODE"] == "fr"
        assert s["TIME_ZONE"] == "Europe/Paris"

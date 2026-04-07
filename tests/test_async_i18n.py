"""Tests for the Async & i18n Complete sprint."""

import pytest
from django.template import Template, Context
from django.test import RequestFactory


# ── Async actions ──


@pytest.mark.django_db
class TestAsyncActions:
    def test_async_action_executes(self):
        from mangoflow.core.actions.decorator import action
        from mangoflow.core.actions.views import action_dispatch
        from mangoflow.core.actions.registry import get_action_registry
        from django.contrib.auth.models import AnonymousUser
        import json

        @action
        async def my_async_action(request, name: str):
            return {"hello": name}

        registry = get_action_registry()
        registry.register("test.my_async_action", my_async_action)

        rf = RequestFactory()
        request = rf.post(
            "/_mango/action/test.my_async_action",
            json.dumps({"params": {"name": "world"}}),
            content_type="application/json",
        )
        request.user = AnonymousUser()

        response = action_dispatch(request, "test.my_async_action")
        assert response.status_code == 200
        data = json.loads(response.content)
        assert data["data"]["hello"] == "world"


# ── Async page_context ──


class TestAsyncPageContext:
    def test_async_context_function(self, tmp_path):
        from mangoflow.core.page_context import load_page_context
        from django.contrib.auth.models import AnonymousUser

        # Create a co-located async page context
        py = tmp_path / "test.py"
        py.write_text(
            "from mangoflow import page_context\n\n"
            "@page_context\n"
            "async def context(request):\n"
            "    return {'data': 'async result'}\n",
            encoding="utf-8",
        )
        # Need a fake .html sibling for the loader
        html = tmp_path / "test.html"
        html.write_text("placeholder", encoding="utf-8")

        rf = RequestFactory()
        request = rf.get("/")
        request.user = AnonymousUser()

        ctx = load_page_context(html, tmp_path, request, {})
        assert ctx == {"data": "async result"}


# ── i18n routes ──


class TestLocalizedRoutes:
    def test_url_prefix_disabled_by_default(self, tmp_path):
        from mangoflow.conf.config import Config
        from mangoflow.core.i18n.routes import wrap_with_i18n_patterns

        config = Config(
            i18n=Config.I18n(languages=["en"], url_prefix=False),
        )

        patterns = ["fake_pattern"]
        result = wrap_with_i18n_patterns(patterns, config)
        assert result == patterns

    def test_url_prefix_with_single_language(self, tmp_path):
        from mangoflow.conf.config import Config
        from mangoflow.core.i18n.routes import wrap_with_i18n_patterns

        config = Config(
            i18n=Config.I18n(languages=["en"], url_prefix=True),
        )

        patterns = ["fake_pattern"]
        # Single language — no wrapping
        result = wrap_with_i18n_patterns(patterns, config)
        assert result == patterns

    def test_config_url_prefix_field(self):
        from mangoflow.conf.config import Config

        config = Config(
            i18n=Config.I18n(
                default_language="fr",
                languages=["fr", "en", "wo"],
                url_prefix=True,
            ),
        )
        assert config.i18n.url_prefix is True
        assert config.i18n.languages == ["fr", "en", "wo"]


# ── Localized filters ──


class TestLocalizedFilters:
    def test_currency_xof(self):
        tpl = Template('{{ amount|currency:"XOF" }}')
        result = tpl.render(Context({"amount": 1500}))
        assert "1 500" in result
        assert "FCFA" in result

    def test_currency_eur(self):
        tpl = Template('{{ amount|currency:"EUR" }}')
        result = tpl.render(Context({"amount": 99.99}))
        assert "€" in result
        assert "99,99" in result or "99.99" in result

    def test_currency_usd(self):
        tpl = Template('{{ amount|currency:"USD" }}')
        result = tpl.render(Context({"amount": 1000}))
        assert "$" in result
        assert "1,000" in result

    def test_intcomma(self):
        tpl = Template('{{ count|intcomma_safe }}')
        result = tpl.render(Context({"count": 1000000}))
        assert result.strip() == "1,000,000"

    def test_filesize_bytes(self):
        tpl = Template('{{ size|filesize }}')
        result = tpl.render(Context({"size": 512}))
        assert "512 B" in result

    def test_filesize_mb(self):
        tpl = Template('{{ size|filesize }}')
        result = tpl.render(Context({"size": 1500000}))
        assert "MB" in result

    def test_timeago_just_now(self):
        from datetime import datetime, timezone
        tpl = Template('{{ when|timeago }}')
        result = tpl.render(Context({"when": datetime.now(timezone.utc)}))
        assert "just now" in result.lower()

    def test_timeago_hours(self):
        from datetime import datetime, timezone, timedelta
        tpl = Template('{{ when|timeago }}')
        when = datetime.now(timezone.utc) - timedelta(hours=3)
        result = tpl.render(Context({"when": when}))
        assert "3 hours ago" in result


# ── Timezone middleware ──


class TestTimezoneMiddleware:
    def test_no_cookie_no_change(self):
        from mangoflow.core.i18n.middleware import TimezoneMiddleware
        from django.http import HttpResponse

        def get_response(request):
            return HttpResponse("OK")

        middleware = TimezoneMiddleware(get_response)
        rf = RequestFactory()
        response = middleware(rf.get("/"))
        assert response.status_code == 200

    def test_valid_timezone_cookie(self):
        from mangoflow.core.i18n.middleware import TimezoneMiddleware
        from django.http import HttpResponse
        from django.utils import timezone

        def get_response(request):
            return HttpResponse("OK")

        middleware = TimezoneMiddleware(get_response)
        rf = RequestFactory()
        request = rf.get("/")
        request.COOKIES["mango_tz"] = "Europe/Paris"
        response = middleware(request)
        assert response.status_code == 200
        # Reset for other tests
        timezone.deactivate()

    def test_invalid_timezone_ignored(self):
        from mangoflow.core.i18n.middleware import TimezoneMiddleware
        from django.http import HttpResponse

        def get_response(request):
            return HttpResponse("OK")

        middleware = TimezoneMiddleware(get_response)
        rf = RequestFactory()
        request = rf.get("/")
        request.COOKIES["mango_tz"] = "Invalid/Timezone"
        response = middleware(request)
        assert response.status_code == 200

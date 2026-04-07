"""Tests for the Polish sprint — flags DB, SMS, PWA sync, a11y panel, HMR, debug-toolbar."""

import pytest


# ── Feature flag backends ──


class TestFeatureFlagBackends:
    def test_memory_backend_set_get(self):
        from mangoflow.core.features.backend import MemoryFlagBackend

        b = MemoryFlagBackend()
        b.set("new_ui", True)
        assert b.get("new_ui") is True
        assert b.get("missing") is None

    def test_memory_backend_delete(self):
        from mangoflow.core.features.backend import MemoryFlagBackend

        b = MemoryFlagBackend()
        b.set("x", 1)
        assert b.delete("x") is True
        assert b.delete("x") is False

    def test_memory_backend_all(self):
        from mangoflow.core.features.backend import MemoryFlagBackend

        b = MemoryFlagBackend()
        b.set("a", True)
        b.set("b", "percentage:50")
        assert b.all() == {"a": True, "b": "percentage:50"}

    def test_db_backend_uses_cache(self):
        from mangoflow.core.features.backend import DBFlagBackend
        from django.core.cache import cache

        cache.clear()
        b = DBFlagBackend()
        b.set("flag1", True)
        assert b.get("flag1") is True
        assert b.delete("flag1") is True
        assert b.get("flag1") is None


# ── SMS providers ──


class TestSMS:
    def setup_method(self):
        from mangoflow.core.notifications.sms import clear_outbox, configure_provider
        clear_outbox()
        configure_provider("memory")

    def test_send_via_memory_provider(self):
        from mangoflow.core.notifications.sms import send_sms, get_outbox

        msg = send_sms("+15551234567", "Hello")
        assert msg.sent is True
        assert msg.provider == "memory"
        assert len(get_outbox()) == 1

    def test_unknown_provider_raises(self):
        from mangoflow.core.notifications.sms import configure_provider

        with pytest.raises(ValueError):
            configure_provider("nonsense")

    def test_twilio_missing_creds(self):
        from mangoflow.core.notifications.sms import configure_provider, send_sms

        configure_provider("twilio")  # no creds
        msg = send_sms("+1", "x")
        assert msg.sent is False
        assert "credentials" in msg.error or "twilio" in msg.error.lower()


# ── PWA Background Sync ──


class TestBackgroundSync:
    def test_render_sync_script(self):
        from mangoflow.core.pwa.background_sync import render_sync_script

        js = render_sync_script("my-queue")
        assert "my-queue" in js
        assert "mangoQueueRequest" in js

    def test_render_sw_handler(self):
        from mangoflow.core.pwa.background_sync import render_sw_handler

        js = render_sw_handler("q1")
        assert "q1" in js
        assert "sync" in js

    def test_replay_view_accepts_batch(self):
        from mangoflow.core.pwa.background_sync import replay_view
        from django.test import RequestFactory
        import json

        rf = RequestFactory()
        request = rf.post(
            "/_mango/sync/replay",
            data=json.dumps({"items": [{"url": "/api/x"}, {"url": "/api/y"}]}),
            content_type="application/json",
        )
        response = replay_view(request)
        data = json.loads(response.content)
        assert data["received"] == 2

    def test_replay_view_invalid_json(self):
        from mangoflow.core.pwa.background_sync import replay_view
        from django.test import RequestFactory

        rf = RequestFactory()
        request = rf.post("/_mango/sync/replay", data="not json", content_type="application/json")
        response = replay_view(request)
        assert response.status_code == 400


# ── a11y panel ──


class TestA11yPanel:
    def test_render_panel_script(self):
        from mangoflow.core.a11y.panel import render_a11y_panel_script

        js = render_a11y_panel_script()
        assert "axe" in js
        assert "violations" in js

    def test_render_panel_html(self):
        from mangoflow.core.a11y.panel import render_a11y_panel_html

        html = render_a11y_panel_html()
        assert html.startswith("<script>")
        assert "</script>" in html


# ── HMR ──


class TestHMR:
    def setup_method(self):
        from mangoflow.core.devtools.hmr import reset_broker
        reset_broker()

    def test_subscribe_and_publish(self):
        from mangoflow.core.devtools.hmr import get_broker

        broker = get_broker()
        q = broker.subscribe()
        count = broker.notify_change("/templates/page.html")
        assert count == 1
        event = q.get(timeout=1)
        assert event["type"] == "change"
        assert "page.html" in event["path"]

    def test_unsubscribe(self):
        from mangoflow.core.devtools.hmr import get_broker

        broker = get_broker()
        q = broker.subscribe()
        broker.unsubscribe(q)
        assert broker.publish({"type": "noop"}) == 0

    def test_stats(self):
        from mangoflow.core.devtools.hmr import get_broker

        broker = get_broker()
        broker.subscribe()
        broker.subscribe()
        assert broker.stats()["subscribers"] == 2


# ── Debug toolbar autoconfig ──


class TestDebugToolbar:
    def test_skipped_when_debug_off(self):
        from mangoflow.core.devtools.debug_toolbar import autoconfigure_debug_toolbar

        settings = {"DEBUG": False}
        result = autoconfigure_debug_toolbar(settings)
        assert result is False

    def test_skipped_when_package_missing(self, monkeypatch):
        import sys
        # Force import failure
        monkeypatch.setitem(sys.modules, "debug_toolbar", None)
        from mangoflow.core.devtools.debug_toolbar import autoconfigure_debug_toolbar

        settings = {"DEBUG": True, "INSTALLED_APPS": [], "MIDDLEWARE": []}
        result = autoconfigure_debug_toolbar(settings)
        assert result is False

    def test_show_toolbar_blocks_bots(self):
        from mangoflow.core.devtools.debug_toolbar import show_toolbar
        from django.test import RequestFactory
        from django.test.utils import override_settings

        rf = RequestFactory()
        request = rf.get("/", HTTP_USER_AGENT="Googlebot/2.1")
        with override_settings(DEBUG=True):
            assert show_toolbar(request) is False

    def test_show_toolbar_allows_browser(self):
        from mangoflow.core.devtools.debug_toolbar import show_toolbar
        from django.test import RequestFactory
        from django.test.utils import override_settings

        rf = RequestFactory()
        request = rf.get("/", HTTP_USER_AGENT="Mozilla/5.0")
        with override_settings(DEBUG=True):
            assert show_toolbar(request) is True

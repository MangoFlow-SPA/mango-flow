"""Tests for the Realtime via SSE sprint."""

import json

import pytest
from django.test import RequestFactory


# ── Subscription Registry ──


class TestSubscriptionRegistry:
    def setup_method(self):
        from mangoflow.core.realtime.registry import clear_all
        clear_all()

    def test_register_and_get(self):
        from mangoflow.core.realtime.registry import (
            register_subscription, get_subscriptions_for_model,
        )

        sub = register_subscription("blog.Post", filter_expr="published=True")
        subs = get_subscriptions_for_model("blog.Post")
        assert len(subs) == 1
        assert subs[0].id == sub.id

    def test_unregister(self):
        from mangoflow.core.realtime.registry import (
            register_subscription, unregister_subscription, get_subscriptions_for_model,
        )

        sub = register_subscription("blog.Post")
        unregister_subscription(sub.id)
        assert len(get_subscriptions_for_model("blog.Post")) == 0

    def test_broadcast_change(self):
        from mangoflow.core.realtime.registry import (
            register_subscription, broadcast_change,
        )

        sub = register_subscription("blog.Post")
        notified = broadcast_change("blog.Post", {"id": 1, "title": "Hello"})

        assert notified == 1
        # The subscriber should have received the event
        event = sub.queue.get(timeout=1)
        assert event["model"] == "blog.Post"
        assert event["data"]["title"] == "Hello"

    def test_broadcast_no_subscribers(self):
        from mangoflow.core.realtime.registry import broadcast_change

        notified = broadcast_change("nobody.Watching", {"id": 1})
        assert notified == 0

    def test_stats(self):
        from mangoflow.core.realtime.registry import register_subscription, stats

        register_subscription("a.Model")
        register_subscription("b.Model")
        register_subscription("a.Model")

        s = stats()
        assert s["subscriptions"] == 3
        assert s["models_observed"] == 2


# ── Signals broadcasting ──


@pytest.mark.django_db
class TestRealtimeSignals:
    def setup_method(self):
        from mangoflow.core.realtime.registry import clear_all
        clear_all()

    def test_post_save_broadcasts(self):
        from mangoflow.core.realtime.registry import register_subscription
        from mangoflow.core.realtime.signals import setup_realtime_signals
        from tests.testapp.models import Article

        setup_realtime_signals()
        sub = register_subscription("testapp.Article")

        Article.objects.create(title="Realtime test", slug="rt", published=True)

        event = sub.queue.get(timeout=1)
        assert event["type"] in ("create", "update")
        assert event["model"] == "testapp.Article"

    def test_post_delete_broadcasts(self):
        from mangoflow.core.realtime.registry import register_subscription
        from mangoflow.core.realtime.signals import setup_realtime_signals
        from tests.testapp.models import Article

        setup_realtime_signals()
        article = Article.objects.create(title="To delete", slug="del-test")

        sub = register_subscription("testapp.Article")
        article.delete()

        event = sub.queue.get(timeout=1)
        assert event["type"] == "delete"


# ── Presence ──


class TestPresence:
    def setup_method(self):
        from mangoflow.core.realtime.presence import clear_all
        clear_all()

    def test_join_and_get(self):
        from mangoflow.core.realtime.presence import join_presence, get_presence

        join_presence("room-1", user_id=42, metadata={"name": "Alice"})
        users = get_presence("room-1")
        assert len(users) == 1
        assert users[0]["name"] == "Alice"

    def test_leave_presence(self):
        from mangoflow.core.realtime.presence import (
            join_presence, leave_presence, get_presence,
        )

        join_presence("room-1", user_id=1)
        leave_presence("room-1", user_id=1)
        assert get_presence("room-1") == []

    def test_multiple_users(self):
        from mangoflow.core.realtime.presence import join_presence, get_presence

        join_presence("room-1", user_id=1)
        join_presence("room-1", user_id=2)
        join_presence("room-1", user_id=3)

        users = get_presence("room-1")
        assert len(users) == 3

    def test_heartbeat_updates(self):
        from mangoflow.core.realtime.presence import (
            join_presence, heartbeat, _presence,
        )
        import time

        join_presence("room-1", user_id=1)
        original = _presence["room-1"][1]["last_seen"]
        time.sleep(0.01)
        heartbeat("room-1", 1)
        assert _presence["room-1"][1]["last_seen"] > original


# ── SSE Endpoint ──


class TestLiveSubscribeEndpoint:
    def setup_method(self):
        from mangoflow.core.realtime.registry import clear_all
        clear_all()

    def test_missing_model_returns_400(self):
        from mangoflow.core.realtime.views import live_subscribe

        rf = RequestFactory()
        request = rf.get("/_mango/live")
        from django.contrib.auth.models import AnonymousUser
        request.user = AnonymousUser()
        response = live_subscribe(request)
        assert response.status_code == 400

    def test_subscribe_creates_subscription(self):
        from mangoflow.core.realtime.views import live_subscribe
        from mangoflow.core.realtime.registry import stats

        rf = RequestFactory()
        request = rf.get("/_mango/live", {"model": "blog.Post"})
        from django.contrib.auth.models import AnonymousUser
        request.user = AnonymousUser()

        response = live_subscribe(request)
        assert response["Content-Type"] == "text/event-stream"
        assert "X-MangoFlow-Subscription" in response

        # Should have created a subscription
        assert stats()["subscriptions"] >= 1


# ── Live presence endpoint ──


class TestLivePresenceEndpoint:
    def test_presence_endpoint(self):
        from mangoflow.core.realtime.views import live_presence
        from mangoflow.core.realtime.presence import join_presence, clear_all

        clear_all()
        join_presence("test-room", user_id=1, metadata={"name": "Bob"})

        rf = RequestFactory()
        response = live_presence(rf.get("/_mango/presence", {"channel": "test-room"}))
        assert response.status_code == 200

        data = json.loads(response.content)
        assert data["channel"] == "test-room"
        assert len(data["users"]) == 1


# ── Template tags ──


@pytest.mark.django_db
class TestLiveQueryTag:
    def test_renders_with_subscription_marker(self):
        from django.template import Template, Context
        from tests.testapp.models import Article

        Article.objects.all().delete()
        Article.objects.create(title="Live", slug="live", published=True)

        tpl = Template(
            '{% live_query "posts" from="testapp.Article" filter="published=True" %}'
            '{% for p in posts %}<p>{{ p.title }}</p>{% endfor %}'
            '{% endlive_query %}'
        )
        html = tpl.render(Context({}))

        assert 'data-mango-live=' in html
        assert 'testapp.Article' in html
        assert "Live" in html


class TestLivePresenceTag:
    def test_renders_presence_wrapper(self):
        from django.template import Template, Context
        from mangoflow.core.realtime.presence import clear_all

        clear_all()
        tpl = Template(
            '{% live_presence channel="lobby" as="users" %}'
            '<p>{{ users|length }} online</p>'
            '{% endlive_presence %}'
        )
        html = tpl.render(Context({}))

        assert 'data-mango-presence="lobby"' in html

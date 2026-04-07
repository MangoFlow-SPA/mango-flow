"""Tests for the Operations & Observability sprint."""

import pytest
from django.test import RequestFactory


# ── Request Logging Middleware ──


class TestRequestLogging:
    def test_middleware_adds_timing_header(self):
        from mangoflow.core.logging.middleware import RequestLoggingMiddleware
        from django.http import HttpResponse

        def get_response(request):
            return HttpResponse("OK")

        middleware = RequestLoggingMiddleware(get_response)
        rf = RequestFactory()
        response = middleware(rf.get("/"))

        assert "X-MangoFlow-Duration" in response
        assert "X-MangoFlow-Queries" in response

    def test_skips_internal_endpoints(self):
        from mangoflow.core.logging.middleware import RequestLoggingMiddleware
        from django.http import HttpResponse

        def get_response(request):
            return HttpResponse("OK")

        middleware = RequestLoggingMiddleware(get_response)
        rf = RequestFactory()
        response = middleware(rf.get("/_mango/action/test"))

        assert "X-MangoFlow-Duration" not in response


# ── Metrics Collector ──


class TestMetrics:
    def setup_method(self):
        from mangoflow.core.metrics.collector import get_registry
        get_registry().clear()

    def test_counter_increment(self):
        from mangoflow.core.metrics import increment
        from mangoflow.core.metrics.collector import get_registry

        increment("requests_total")
        increment("requests_total")
        increment("requests_total")

        m = get_registry()._metrics["requests_total"]
        assert m.values[""] == 3

    def test_counter_with_labels(self):
        from mangoflow.core.metrics import increment
        from mangoflow.core.metrics.collector import get_registry

        increment("requests_total", method="GET")
        increment("requests_total", method="POST")
        increment("requests_total", method="GET")

        m = get_registry()._metrics["requests_total"]
        assert any("GET" in k and m.values[k] == 2 for k in m.values)
        assert any("POST" in k and m.values[k] == 1 for k in m.values)

    def test_gauge_set(self):
        from mangoflow.core.metrics import set_gauge
        from mangoflow.core.metrics.collector import get_registry

        set_gauge("memory_usage", 512.5)
        m = get_registry()._metrics["memory_usage"]
        assert m.values[""] == 512.5

    def test_histogram_observe(self):
        from mangoflow.core.metrics import observe
        from mangoflow.core.metrics.collector import get_registry

        observe("request_duration_ms", 50)
        observe("request_duration_ms", 100)
        observe("request_duration_ms", 200)

        m = get_registry()._metrics["request_duration_ms"]
        assert len(m.samples) == 3
        assert sum(m.samples) == 350

    def test_prometheus_format(self):
        from mangoflow.core.metrics import increment
        from mangoflow.core.metrics.collector import get_registry

        increment("test_counter")
        output = get_registry().to_prometheus()

        assert "# TYPE test_counter counter" in output
        assert "test_counter 1" in output


# ── Metrics View ──


class TestMetricsView:
    def setup_method(self):
        from mangoflow.core.metrics.collector import get_registry
        get_registry().clear()

    def test_metrics_endpoint_returns_text(self):
        from mangoflow.core.metrics.views import metrics_view
        from mangoflow.core.metrics import increment

        increment("test_metric")

        rf = RequestFactory()
        response = metrics_view(rf.get("/_mango/metrics"))

        assert response.status_code == 200
        assert "text/plain" in response["Content-Type"]
        assert b"test_metric" in response.content


# ── Notifications ──


class TestNotifications:
    def setup_method(self):
        from mangoflow.core.notifications.api import clear_all
        clear_all()

    def test_notify_user(self):
        from mangoflow.core.notifications import notify, get_unread

        class FakeUser:
            pk = 42

        user = FakeUser()
        notify(user, "Hello!", type="info")

        unread = get_unread(user)
        assert len(unread) == 1
        assert unread[0].message == "Hello!"
        assert unread[0].read is False

    def test_mark_read(self):
        from mangoflow.core.notifications import notify, get_unread, mark_read

        class FakeUser:
            pk = 1

        user = FakeUser()
        n = notify(user, "Test")

        mark_read(user, n.id)
        assert len(get_unread(user)) == 0

    def test_notify_with_link(self):
        from mangoflow.core.notifications import notify, get_unread

        class FakeUser:
            pk = 1

        notify(FakeUser(), "Click me", link="/blog/post-1")
        unread = get_unread(FakeUser())
        assert unread[0].link == "/blog/post-1"


# ── DB Backup/Restore CLI ──


class TestDbBackup:
    def test_backup_command_exists(self):
        from typer.testing import CliRunner
        from mangoflow.cli import app

        runner = CliRunner()
        result = runner.invoke(app, ["db", "--help"])
        assert "backup" in result.output
        assert "restore" in result.output


# ── Workers / Tasks CLI ──


class TestWorkersCLI:
    def test_workers_command_registered(self):
        from typer.testing import CliRunner
        from mangoflow.cli import app

        runner = CliRunner()
        result = runner.invoke(app, ["--help"])
        assert "workers" in result.output

    def test_tasks_subcommand(self):
        from typer.testing import CliRunner
        from mangoflow.cli import app

        runner = CliRunner()
        result = runner.invoke(app, ["tasks", "--help"])
        assert "list" in result.output
        assert "purge" in result.output


# ── Public API ──


class TestSprintExports:
    def test_notify_exported(self):
        from mangoflow import notify

        assert callable(notify)

    def test_metrics_collector_accessible(self):
        from mangoflow.core.metrics import increment, set_gauge, observe

        assert callable(increment)
        assert callable(set_gauge)
        assert callable(observe)

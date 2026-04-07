"""Tests for the Admin Suite sprint."""

import json

import pytest
from django.test import RequestFactory


# ── Dashboard widgets ──


class TestDashboard:
    def setup_method(self):
        from mangoflow.core.admin.dashboard import clear_widgets
        clear_widgets()

    def test_register_widget(self):
        from mangoflow.core.admin.dashboard import (
            DashboardWidget, register_widget, get_widgets,
        )

        @register_widget
        class MyWidget(DashboardWidget):
            title = "Hello"
            order = 5

            def render(self, request):
                return 42

        widgets = get_widgets()
        assert len(widgets) == 1
        assert widgets[0].title == "Hello"

    def test_widget_to_dict(self):
        from mangoflow.core.admin.dashboard import DashboardWidget

        class W(DashboardWidget):
            title = "Test"

            def render(self, request):
                return {"count": 10}

        rf = RequestFactory()
        data = W().to_dict(rf.get("/"))
        assert data["title"] == "Test"
        assert data["value"] == {"count": 10}

    def test_widgets_sorted_by_order(self):
        from mangoflow.core.admin.dashboard import (
            DashboardWidget, register_widget, get_widgets,
        )

        @register_widget
        class B(DashboardWidget):
            title = "B"
            order = 20

        @register_widget
        class A(DashboardWidget):
            title = "A"
            order = 10

        titles = [w.title for w in get_widgets()]
        assert titles == ["A", "B"]

    def test_dashboard_data_view(self):
        from mangoflow.core.admin.dashboard import (
            DashboardWidget, register_widget,
        )
        from mangoflow.core.admin.views import dashboard_data

        @register_widget
        class W(DashboardWidget):
            title = "Stat"

            def render(self, request):
                return 99

        rf = RequestFactory()
        response = dashboard_data(rf.get("/_mango/admin/dashboard"))
        data = json.loads(response.content)
        assert len(data["widgets"]) == 1
        assert data["widgets"][0]["value"] == 99


# ── Audit log ──


class TestAuditLog:
    def setup_method(self):
        from mangoflow.core.admin.audit import clear_audit_log
        clear_audit_log()

    def test_log_and_retrieve(self):
        from mangoflow.core.admin.audit import log_audit, get_audit_log

        log_audit("alice", "create", "blog.Post:1", title="Hello")
        entries = get_audit_log()
        assert len(entries) == 1
        assert entries[0].user == "alice"
        assert entries[0].action == "create"
        assert entries[0].metadata["title"] == "Hello"

    def test_filter_by_user(self):
        from mangoflow.core.admin.audit import log_audit, get_audit_log

        log_audit("alice", "create", "x")
        log_audit("bob", "delete", "y")
        log_audit("alice", "update", "z")

        alice = get_audit_log(user="alice")
        assert len(alice) == 2

    def test_filter_by_action(self):
        from mangoflow.core.admin.audit import log_audit, get_audit_log

        log_audit("a", "create", "x")
        log_audit("b", "create", "y")
        log_audit("c", "delete", "z")

        creates = get_audit_log(action="create")
        assert len(creates) == 2

    def test_most_recent_first(self):
        from mangoflow.core.admin.audit import log_audit, get_audit_log

        log_audit("first", "create", "x")
        log_audit("second", "create", "y")
        entries = get_audit_log()
        assert entries[0].user == "second"

    def test_audit_panel_view(self):
        from mangoflow.core.admin.audit import log_audit
        from mangoflow.core.admin.views import audit_panel

        log_audit("alice", "create", "blog.Post:1")
        rf = RequestFactory()
        response = audit_panel(rf.get("/_mango/admin/audit"))
        data = json.loads(response.content)
        assert len(data["entries"]) == 1
        assert data["entries"][0]["user"] == "alice"


# ── Tasks panel ──


class TestTasksPanel:
    def test_tasks_panel_view(self):
        from mangoflow.core.tasks.queue import get_queue
        from mangoflow.core.admin.views import tasks_panel

        q = get_queue()
        q.clear()
        q.enqueue(lambda: 1)

        rf = RequestFactory()
        response = tasks_panel(rf.get("/_mango/admin/tasks"))
        data = json.loads(response.content)
        assert "stats" in data
        assert data["stats"]["pending"] >= 1


# ── Theme ──


class TestAdminTheme:
    def test_render_theme_default(self):
        from mangoflow.core.admin.theme import render_theme_css

        css = render_theme_css()
        assert "<style>" in css
        assert "--mango-primary" in css
        assert "#f59e0b" in css

    def test_render_theme_override(self):
        from mangoflow.core.admin.theme import render_theme_css

        css = render_theme_css({"primary": "#3b82f6"})
        assert "#3b82f6" in css
        assert "#f59e0b" not in css


# ── Built-in widgets ──


class TestBuiltinWidgets:
    def test_tasks_widget(self):
        from mangoflow.core.admin.dashboard import TasksWidget
        from mangoflow.core.tasks.queue import get_queue

        get_queue().clear()
        rf = RequestFactory()
        result = TasksWidget().render(rf.get("/"))
        assert "pending" in result
        assert "completed" in result

    def test_audit_widget(self):
        from mangoflow.core.admin.dashboard import AuditWidget
        from mangoflow.core.admin.audit import log_audit, clear_audit_log

        clear_audit_log()
        log_audit("u", "create", "x")
        rf = RequestFactory()
        assert AuditWidget().render(rf.get("/")) == 1

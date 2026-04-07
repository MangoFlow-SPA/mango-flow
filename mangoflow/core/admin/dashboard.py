"""Admin dashboard widget registry.

Widgets are small reusable cards rendered on the admin home page.
Register them at app load time:

    @register_widget
    class ActiveUsers(DashboardWidget):
        title = "Active users"
        def render(self, request):
            return User.objects.filter(is_active=True).count()
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable


class DashboardWidget:
    """Base class for admin dashboard widgets."""

    title: str = "Widget"
    icon: str = ""
    size: str = "small"  # small | medium | large
    order: int = 100

    def render(self, request) -> Any:
        """Return data to display. Can be a number, string, dict, or list."""
        return None

    def to_dict(self, request) -> dict[str, Any]:
        return {
            "title": self.title,
            "icon": self.icon,
            "size": self.size,
            "order": self.order,
            "value": self.render(request),
        }


_widgets: list[DashboardWidget] = []


def register_widget(widget_cls: type[DashboardWidget]) -> type[DashboardWidget]:
    """Class decorator to register a dashboard widget."""
    _widgets.append(widget_cls())
    _widgets.sort(key=lambda w: w.order)
    return widget_cls


def get_widgets() -> list[DashboardWidget]:
    return list(_widgets)


def clear_widgets() -> None:
    _widgets.clear()


# ── Built-in widgets ──


class TasksWidget(DashboardWidget):
    """Show background task queue stats."""

    title = "Background tasks"
    icon = "tasks"
    size = "small"
    order = 10

    def render(self, request) -> dict[str, int]:
        from mangoflow.core.tasks.queue import get_queue
        return get_queue().stats()


class AuditWidget(DashboardWidget):
    """Show recent audit log entries count."""

    title = "Audit log (24h)"
    icon = "shield"
    size = "small"
    order = 20

    def render(self, request) -> int:
        from mangoflow.core.admin.audit import get_audit_log
        return len(get_audit_log(limit=1000))

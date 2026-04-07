"""Admin dashboard and tasks panel views."""

from __future__ import annotations

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods


def dashboard_data(request) -> JsonResponse:
    """JSON endpoint returning all dashboard widget data."""
    from mangoflow.core.admin.dashboard import get_widgets

    widgets = [w.to_dict(request) for w in get_widgets()]
    return JsonResponse({"widgets": widgets})


def tasks_panel(request) -> JsonResponse:
    """JSON endpoint returning background task queue state."""
    from mangoflow.core.tasks.queue import get_queue

    q = get_queue()
    return JsonResponse({
        "stats": q.stats(),
        "completed": [
            {"id": j.id, "function": j.function.__name__, "status": j.status}
            for j in q._completed[-20:]
        ],
        "failed": [
            {"id": j.id, "function": j.function.__name__, "error": j.error}
            for j in q._failed[-20:]
        ],
    })


def audit_panel(request) -> JsonResponse:
    """JSON endpoint returning recent audit entries."""
    from mangoflow.core.admin.audit import get_audit_log

    user = request.GET.get("user")
    action = request.GET.get("action")
    limit = int(request.GET.get("limit", "100"))
    entries = get_audit_log(user=user, action=action, limit=limit)
    return JsonResponse({"entries": [e.to_dict() for e in entries]})

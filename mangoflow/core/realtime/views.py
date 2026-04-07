"""SSE endpoint for live query streaming.

Clients connect to /_mango/live?subscription=<id> and receive events
as the underlying model changes.
"""

from __future__ import annotations

import json
import queue

from django.http import HttpRequest, HttpResponse, StreamingHttpResponse


def live_subscribe(request: HttpRequest) -> HttpResponse:
    """SSE endpoint — clients subscribe to a live query and receive events.

    Query params:
        model: 'app.Model' (required)
        filter: filter expression (optional)
    """
    from mangoflow.core.realtime.registry import (
        register_subscription, unregister_subscription,
    )

    model_label = request.GET.get("model", "")
    filter_expr = request.GET.get("filter", "")

    if not model_label:
        return HttpResponse("Missing 'model' parameter", status=400)

    user_id = getattr(request.user, "pk", None) if hasattr(request, "user") else None

    sub = register_subscription(
        model_label=model_label,
        filter_expr=filter_expr,
        user_id=user_id,
    )

    def event_stream():
        # Initial connection event
        yield f"event: connected\ndata: {json.dumps({'id': sub.id})}\n\n"

        try:
            while True:
                try:
                    event = sub.queue.get(timeout=15)
                    yield f"event: {event['type']}\ndata: {json.dumps(event)}\n\n"
                except queue.Empty:
                    # Heartbeat to keep connection alive
                    yield ": heartbeat\n\n"
        except Exception:
            pass
        finally:
            unregister_subscription(sub.id)

    response = StreamingHttpResponse(event_stream(), content_type="text/event-stream")
    response["Cache-Control"] = "no-cache"
    response["X-Accel-Buffering"] = "no"
    response["X-MangoFlow-Subscription"] = sub.id
    return response


def live_presence(request: HttpRequest) -> HttpResponse:
    """List online users for a presence channel.

    Query params:
        channel: presence channel name (required)
    """
    channel = request.GET.get("channel", "")
    if not channel:
        return HttpResponse("Missing 'channel' parameter", status=400)

    from mangoflow.core.realtime.presence import get_presence

    users = get_presence(channel)
    from django.http import JsonResponse

    return JsonResponse({"channel": channel, "users": users})

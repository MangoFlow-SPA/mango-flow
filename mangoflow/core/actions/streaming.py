"""Server-Sent Events (SSE) streaming for server actions.

@action(stream=True) enables a generator-based streaming response.
Each yield sends an SSE event to the client.

Usage:
    @action(stream=True)
    def generate_report(request, report_type: str):
        yield stream.status('Loading data...')
        yield stream.progress(30, 'Data loaded')
        yield stream.html('<div>Report section</div>')
        yield stream.done({'url': '/reports/final.pdf'})
"""

from __future__ import annotations

import json
from typing import Any, Generator

from django.http import StreamingHttpResponse


class StreamMessage:
    """A single SSE message."""

    def __init__(self, event: str, data: dict[str, Any]):
        self.event = event
        self.data = data

    def to_sse(self, event_id: int = 0) -> str:
        """Format as SSE text."""
        lines = [f"event: {self.event}"]
        if event_id:
            lines.append(f"id: {event_id}")
        lines.append(f"data: {json.dumps(self.data)}")
        lines.append("")
        lines.append("")
        return "\n".join(lines)


class _StreamNamespace:
    """Namespace for stream message constructors."""

    @staticmethod
    def status(text: str) -> StreamMessage:
        return StreamMessage("status", {"text": text})

    @staticmethod
    def progress(percent: int, text: str = "") -> StreamMessage:
        return StreamMessage("progress", {"percent": percent, "text": text})

    @staticmethod
    def html(fragment: str) -> StreamMessage:
        return StreamMessage("html", {"html": fragment})

    @staticmethod
    def data(payload: dict[str, Any]) -> StreamMessage:
        return StreamMessage("data", payload)

    @staticmethod
    def toast(message: str, type: str = "info") -> StreamMessage:
        return StreamMessage("toast", {"message": message, "type": type})

    @staticmethod
    def done(result: dict[str, Any] | None = None) -> StreamMessage:
        return StreamMessage("done", result or {})

    @staticmethod
    def error(message: str) -> StreamMessage:
        return StreamMessage("error", {"message": message})


stream = _StreamNamespace()


def create_sse_response(generator: Generator) -> StreamingHttpResponse:
    """Wrap a generator of StreamMessage objects into an SSE StreamingHttpResponse."""

    def event_stream():
        event_id = 0
        try:
            for message in generator:
                if isinstance(message, StreamMessage):
                    event_id += 1
                    yield message.to_sse(event_id)
        except Exception as e:
            error = StreamMessage("error", {"message": str(e)})
            yield error.to_sse(event_id + 1)

    response = StreamingHttpResponse(
        event_stream(),
        content_type="text/event-stream",
    )
    response["Cache-Control"] = "no-cache"
    response["X-Accel-Buffering"] = "no"
    return response

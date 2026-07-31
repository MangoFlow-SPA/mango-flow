"""Hot Module Reload for templates and Python files (dev only).

Uses watchdog to monitor changes and notifies subscribed clients via SSE.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from queue import Queue, Empty
from threading import Lock
from typing import Iterator


class HMRBroker:
    """In-process pub/sub for HMR notifications."""

    def __init__(self):
        self._subscribers: list[Queue] = []
        self._lock = Lock()

    def subscribe(self) -> Queue:
        q: Queue = Queue()
        with self._lock:
            self._subscribers.append(q)
        return q

    def unsubscribe(self, q: Queue) -> None:
        with self._lock:
            if q in self._subscribers:
                self._subscribers.remove(q)

    def publish(self, event: dict) -> int:
        """Send an event to all subscribers. Returns count."""
        with self._lock:
            subs = list(self._subscribers)
        for q in subs:
            q.put(event)
        return len(subs)

    def notify_change(self, path: str | Path) -> int:
        """Notify subscribers that a file changed."""
        return self.publish({
            "type": "change",
            "path": str(path),
            "timestamp": time.time(),
        })

    def stats(self) -> dict[str, int]:
        return {"subscribers": len(self._subscribers)}


_broker = HMRBroker()


def get_broker() -> HMRBroker:
    return _broker


def reset_broker() -> None:
    """For tests."""
    global _broker
    _broker = HMRBroker()


def event_stream(q: Queue, timeout: float = 30.0) -> Iterator[str]:
    """Yield SSE-formatted events from a subscription queue."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            event = q.get(timeout=1.0)
            yield f"data: {json.dumps(event)}\n\n"
        except Empty:
            yield ": ping\n\n"


# ── SSE endpoint (dev only) ──


#: File extensions that trigger an HMR notification.
WATCHED_EXTENSIONS = {".html", ".py", ".css", ".js"}


def hmr_events(request):
    """SSE endpoint at /_mango/hmr — pushes file-change events to the browser.

    Only available when DEBUG is on; the client reconnects automatically
    (EventSource) when the 30s stream window ends.
    """
    from django.conf import settings
    from django.http import HttpResponseNotFound, StreamingHttpResponse

    if not getattr(settings, "DEBUG", False):
        return HttpResponseNotFound()

    q = _broker.subscribe()

    def stream():
        try:
            yield from event_stream(q)
        finally:
            _broker.unsubscribe(q)

    response = StreamingHttpResponse(stream(), content_type="text/event-stream")
    response["Cache-Control"] = "no-cache"
    response["X-Accel-Buffering"] = "no"
    return response


# ── File watcher (watchdog, optional) ──


def start_watcher(project_dir: Path) -> object | None:
    """Watch pages/, components/, templates/ and static/ for changes.

    Publishes change events to the HMR broker. Requires `watchdog`;
    returns None (with no error) when it isn't installed. Returns the
    started observer, whose .stop() ends the watch.
    """
    try:
        from watchdog.events import FileSystemEventHandler
        from watchdog.observers import Observer
    except ImportError:
        return None

    class _Handler(FileSystemEventHandler):
        def __init__(self):
            self._last: dict[str, float] = {}

        def on_any_event(self, event):
            if getattr(event, "is_directory", False):
                return
            path = getattr(event, "src_path", "") or ""
            if Path(path).suffix not in WATCHED_EXTENSIONS:
                return
            # Debounce: editors fire several events per save
            now = time.time()
            if now - self._last.get(path, 0) < 0.2:
                return
            self._last[path] = now
            _broker.notify_change(path)

    observer = Observer()
    observer.daemon = True
    handler = _Handler()
    watched = False
    for name in ("pages", "components", "templates", "static"):
        directory = Path(project_dir) / name
        if directory.is_dir():
            observer.schedule(handler, str(directory), recursive=True)
            watched = True

    if not watched:
        return None

    observer.start()
    return observer

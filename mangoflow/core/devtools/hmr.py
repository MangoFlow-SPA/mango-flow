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

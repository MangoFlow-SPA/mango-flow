"""Task queue — in-memory backend for development.

For production, this should be backed by django-tasks (Django 5.2+) or Celery.
The decorator API stays the same regardless of backend.
"""

from __future__ import annotations

import logging
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Callable
from uuid import uuid4

logger = logging.getLogger("mangoflow.tasks")


@dataclass
class TaskJob:
    """A queued task job."""
    id: str
    function: Callable
    args: tuple
    kwargs: dict[str, Any]
    queue: str = "default"
    status: str = "pending"  # pending | running | completed | failed
    result: Any = None
    error: str = ""
    retries: int = 0
    max_retries: int = 3


class TaskQueue:
    """In-memory task queue (for dev/testing)."""

    def __init__(self):
        self._queues: dict[str, deque[TaskJob]] = {"default": deque()}
        self._completed: list[TaskJob] = []
        self._failed: list[TaskJob] = []

    def enqueue(self, fn: Callable, *args, queue: str = "default", **kwargs) -> str:
        """Enqueue a task. Returns job ID."""
        job = TaskJob(
            id=str(uuid4())[:8],
            function=fn,
            args=args,
            kwargs=kwargs,
            queue=queue,
        )

        if queue not in self._queues:
            self._queues[queue] = deque()
        self._queues[queue].append(job)

        logger.info(f"enqueued: {fn.__name__} ({job.id}) on {queue}")
        return job.id

    def run_pending(self, queue: str = "default", limit: int = 100) -> int:
        """Process pending jobs. Returns the count processed."""
        if queue not in self._queues:
            return 0

        processed = 0
        q = self._queues[queue]

        while q and processed < limit:
            job = q.popleft()
            self._run_job(job)
            processed += 1

        return processed

    def _run_job(self, job: TaskJob) -> None:
        job.status = "running"
        try:
            job.result = job.function(*job.args, **job.kwargs)
            job.status = "completed"
            self._completed.append(job)
            logger.info(f"completed: {job.function.__name__} ({job.id})")
        except Exception as e:
            job.error = str(e)
            job.retries += 1

            if job.retries < job.max_retries:
                # Re-enqueue for retry
                self._queues[job.queue].append(job)
                logger.warning(f"retry {job.retries}/{job.max_retries}: {job.function.__name__} — {e}")
            else:
                job.status = "failed"
                self._failed.append(job)
                logger.error(f"failed: {job.function.__name__} ({job.id}) — {e}")

    def stats(self) -> dict[str, int]:
        return {
            "pending": sum(len(q) for q in self._queues.values()),
            "completed": len(self._completed),
            "failed": len(self._failed),
        }

    def clear(self) -> None:
        for q in self._queues.values():
            q.clear()
        self._completed.clear()
        self._failed.clear()


_queue = TaskQueue()


def get_queue() -> TaskQueue:
    return _queue


def enqueue(fn: Callable, *args, queue: str = "default", **kwargs) -> str:
    return _queue.enqueue(fn, *args, queue=queue, **kwargs)


def run_pending(queue: str = "default", limit: int = 100) -> int:
    return _queue.run_pending(queue, limit)

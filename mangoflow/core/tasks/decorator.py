"""@task decorator for defining background jobs."""

from __future__ import annotations

from functools import wraps
from typing import Any, Callable


def task(
    fn: Callable | None = None,
    *,
    queue: str = "default",
    schedule: str = "",
    max_retries: int = 3,
    timeout: int = 300,
) -> Callable:
    """Mark a function as a background task.

    Usage:
        @task
        def send_email(user_id: int):
            ...

        @task(queue='emails', max_retries=5)
        def heavy_job(payload: dict):
            ...

        @task(schedule='every 1 hour')
        def cleanup():
            ...

        # Enqueue
        send_email.enqueue(user_id=42)
        # Run synchronously (for testing)
        send_email(user_id=42)
    """
    def decorator(func: Callable) -> Callable:
        func._is_task = True
        func._task_queue = queue
        func._task_schedule = schedule
        func._task_max_retries = max_retries
        func._task_timeout = timeout

        @wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)

        # Attach .enqueue() method
        def _enqueue(*args, **kwargs) -> str:
            from mangoflow.core.tasks.queue import enqueue as _q_enqueue

            return _q_enqueue(func, *args, queue=queue, **kwargs)

        wrapper.enqueue = _enqueue
        wrapper._is_task = True
        wrapper._task_queue = queue
        wrapper._task_schedule = schedule
        wrapper._task_max_retries = max_retries

        return wrapper

    if fn is not None:
        return decorator(fn)
    return decorator

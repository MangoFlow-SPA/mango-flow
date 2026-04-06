"""MangoFlow background tasks system.

Usage:
    from mangoflow import task

    @task
    def send_welcome_email(user_id: int):
        ...

    # Enqueue
    send_welcome_email.enqueue(user_id=42)
"""

from mangoflow.core.tasks.decorator import task
from mangoflow.core.tasks.queue import get_queue, enqueue, run_pending

__all__ = ["task", "get_queue", "enqueue", "run_pending"]

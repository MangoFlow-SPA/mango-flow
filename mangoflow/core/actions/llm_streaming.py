"""LLM-style token streaming — yield tokens that get streamed via SSE.

Distinct from `streaming.py` which handles structured event messages.
This module handles raw token streams for chatbot/LLM use cases.

Usage:
    @action
    async def chat(request, prompt: str):
        async for token in llm.stream(prompt):
            yield token
"""

from __future__ import annotations

import inspect
import json
from typing import Any, AsyncIterator, Callable, Iterator

from django.http import StreamingHttpResponse


def is_token_stream_action(fn: Callable) -> bool:
    """Return True if `fn` is a generator function (sync or async)."""
    return inspect.isasyncgenfunction(fn) or inspect.isgeneratorfunction(fn)


def _format_sse(data: Any) -> bytes:
    if isinstance(data, (dict, list)):
        payload = json.dumps(data)
    else:
        payload = str(data)
    return f"data: {payload}\n\n".encode("utf-8")


def stream_tokens(
    fn: Callable,
    request,
    args: tuple = (),
    kwargs: dict | None = None,
) -> StreamingHttpResponse:
    """Run a token-yielding action and return its output as an SSE stream."""
    kwargs = kwargs or {}

    if inspect.isasyncgenfunction(fn):
        async def aiter_bytes() -> AsyncIterator[bytes]:
            async for chunk in fn(request, *args, **kwargs):
                yield _format_sse(chunk)
            yield b"event: done\ndata: {}\n\n"
        response = StreamingHttpResponse(
            aiter_bytes(), content_type="text/event-stream"
        )
    else:
        def iter_bytes() -> Iterator[bytes]:
            for chunk in fn(request, *args, **kwargs):
                yield _format_sse(chunk)
            yield b"event: done\ndata: {}\n\n"
        response = StreamingHttpResponse(
            iter_bytes(), content_type="text/event-stream"
        )

    response["Cache-Control"] = "no-cache"
    response["X-Accel-Buffering"] = "no"
    return response

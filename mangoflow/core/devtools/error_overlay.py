"""Error overlay middleware — beautiful error page in development.

When DEBUG=True and an exception occurs, renders a styled HTML page
with stack trace, request context, and source snippets.
"""

from __future__ import annotations

import html
import sys
import traceback

from django.conf import settings
from django.http import HttpRequest, HttpResponse


class ErrorOverlayMiddleware:
    """Catch exceptions and render a styled error overlay in dev mode."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        return self.get_response(request)

    def process_exception(self, request: HttpRequest, exception: Exception) -> HttpResponse | None:
        if not settings.DEBUG:
            return None

        # Skip for SPA fragment requests — return JSON instead
        if request.headers.get("X-MangoFlow-SPA") == "true":
            from django.http import JsonResponse
            return JsonResponse({
                "error": type(exception).__name__,
                "message": str(exception),
            }, status=500)

        return _render_overlay(request, exception)


def _render_overlay(request: HttpRequest, exception: Exception) -> HttpResponse:
    """Render the error overlay HTML."""
    exc_type = type(exception).__name__
    exc_message = str(exception)
    tb_lines = traceback.format_exception(type(exception), exception, exception.__traceback__)

    # Extract frame info
    tb = exception.__traceback__
    frames = []
    while tb is not None:
        frame = tb.tb_frame
        frames.append({
            "file": frame.f_code.co_filename,
            "line": tb.tb_lineno,
            "function": frame.f_code.co_name,
            "locals": {k: repr(v)[:100] for k, v in list(frame.f_locals.items())[:10]},
        })
        tb = tb.tb_next

    # Build HTML
    frames_html = ""
    for i, frame in enumerate(reversed(frames)):
        is_user_code = "site-packages" not in frame["file"] and "django" not in frame["file"]
        bg = "#fff5f5" if is_user_code else "#fafafa"
        frames_html += f'''
            <div class="frame" style="background:{bg};border-left:4px solid {'#e94560' if is_user_code else '#ddd'};padding:1rem;margin:0.5rem 0;border-radius:6px;">
                <div style="font-family:monospace;font-size:0.85rem;color:#666;">{html.escape(frame["file"])}:{frame["line"]}</div>
                <div style="font-weight:600;margin-top:0.25rem;">{html.escape(frame["function"])}()</div>
            </div>
        '''

    request_info = f'''
        <h3>Request</h3>
        <table style="font-size:0.9rem;">
            <tr><td><strong>Method</strong></td><td>{html.escape(request.method)}</td></tr>
            <tr><td><strong>Path</strong></td><td>{html.escape(request.path)}</td></tr>
            <tr><td><strong>User</strong></td><td>{html.escape(str(getattr(request, "user", "?")))}</td></tr>
        </table>
    '''

    body = f'''<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>{html.escape(exc_type)}: {html.escape(exc_message)}</title>
<style>
    * {{ box-sizing: border-box; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; margin: 0; padding: 2rem; background: #f5f5f5; color: #1a1a2e; }}
    .container {{ max-width: 900px; margin: 0 auto; }}
    .header {{ background: #e94560; color: white; padding: 2rem; border-radius: 12px; margin-bottom: 2rem; }}
    .header h1 {{ margin: 0 0 0.5rem 0; font-size: 1.5rem; }}
    .header p {{ margin: 0; opacity: 0.9; font-family: monospace; }}
    .section {{ background: white; padding: 1.5rem; border-radius: 12px; margin-bottom: 1rem; }}
    .section h2 {{ margin-top: 0; font-size: 1.1rem; color: #e94560; }}
    table {{ width: 100%; border-collapse: collapse; }}
    table td {{ padding: 0.4rem; }}
    table td:first-child {{ width: 120px; }}
    pre {{ background: #1a1a2e; color: #fff; padding: 1rem; border-radius: 6px; overflow-x: auto; font-size: 0.85rem; }}
</style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{html.escape(exc_type)}</h1>
            <p>{html.escape(exc_message)}</p>
        </div>

        <div class="section">
            <h2>Stack trace</h2>
            {frames_html}
        </div>

        <div class="section">
            <h2>Traceback</h2>
            <pre>{html.escape("".join(tb_lines))}</pre>
        </div>

        <div class="section">
            {request_info}
        </div>
    </div>
</body>
</html>'''

    return HttpResponse(body, status=500)

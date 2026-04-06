"""Health check endpoints for MangoFlow.

/health — basic liveness check
/health/ready — readiness check (DB, cache)
"""

from __future__ import annotations

import time
from typing import Any

from django.http import JsonResponse


def health_check(request) -> JsonResponse:
    """Basic health check — just confirms the process is alive."""
    return JsonResponse({"status": "healthy"})


def health_ready(request) -> JsonResponse:
    """Readiness check — verifies DB and cache connectivity."""
    checks: dict[str, Any] = {}
    all_ok = True

    # Database check
    try:
        from django.db import connection

        start = time.monotonic()
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        latency = (time.monotonic() - start) * 1000
        checks["database"] = {"status": "up", "latency_ms": round(latency, 1)}
    except Exception as e:
        checks["database"] = {"status": "down", "error": str(e)}
        all_ok = False

    # Cache check
    try:
        from django.core.cache import cache

        start = time.monotonic()
        cache.set("_health_check", "ok", 10)
        val = cache.get("_health_check")
        latency = (time.monotonic() - start) * 1000
        checks["cache"] = {"status": "up" if val == "ok" else "degraded", "latency_ms": round(latency, 1)}
    except Exception as e:
        checks["cache"] = {"status": "down", "error": str(e)}
        all_ok = False

    status_code = 200 if all_ok else 503
    return JsonResponse({"status": "healthy" if all_ok else "unhealthy", "checks": checks}, status=status_code)

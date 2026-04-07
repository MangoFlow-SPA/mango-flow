"""Django view for the server action RPC endpoint.

Handles POST /_mango/action/<action_name> requests.
Validates, executes the action, and returns a JSON response.
"""

from __future__ import annotations

import json
import logging
from typing import Any

from django.db import transaction
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_POST

from mangoflow.core.actions.registry import ensure_actions_scanned, get_action_registry
from mangoflow.core.actions.validation import validate_action_params, ValidationError

logger = logging.getLogger("mangoflow.actions")


def action_dispatch(request: HttpRequest, action_name: str) -> HttpResponse:
    """Main RPC endpoint view for server actions.

    URL: POST /_mango/action/<action_name>
    """
    if request.method != "POST":
        return JsonResponse(
            {"status": "error", "message": "Method not allowed. Use POST."},
            status=405,
        )

    # Ensure actions are discovered
    ensure_actions_scanned()
    registry = get_action_registry()

    # Look up the action
    fn = registry.get(action_name)
    if fn is None:
        return JsonResponse(
            {"status": "error", "message": f"Action '{action_name}' not found."},
            status=404,
        )

    meta = getattr(fn, "_action_meta", None)

    # Auth check
    if meta and meta.auth_required:
        if not request.user.is_authenticated:
            return JsonResponse(
                {"status": "error", "message": "Authentication required."},
                status=401,
            )

    # Permission check
    if meta and meta.permissions:
        for perm in meta.permissions:
            if not request.user.has_perm(perm):
                return JsonResponse(
                    {"status": "error", "message": "Permission denied."},
                    status=403,
                )

    # Parse request body
    try:
        if request.content_type and "multipart" in request.content_type:
            # File upload: params in _params field, files in request.FILES
            params_json = request.POST.get("_params", "{}")
            params = json.loads(params_json)
        else:
            body = request.body.decode("utf-8")
            data = json.loads(body) if body else {}
            params = data.get("params", data)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse(
            {"status": "error", "message": "Invalid JSON body."},
            status=400,
        )

    # Validate parameters
    try:
        validated_params = validate_action_params(fn, params)
    except ValidationError as e:
        return JsonResponse(
            {"status": "validation_error", "errors": e.errors},
            status=400,
        )

    # Check for streaming action
    if meta and meta.stream:
        import inspect

        if inspect.isgeneratorfunction(fn):
            from mangoflow.core.actions.streaming import create_sse_response

            try:
                generator = fn(request, **validated_params)
                return create_sse_response(generator)
            except Exception as e:
                logger.exception(f"Stream action '{action_name}' failed: {e}")
                return JsonResponse({"status": "error", "message": str(e)}, status=500)

    # Detect async action
    import inspect

    is_async = inspect.iscoroutinefunction(fn)

    # Execute the action
    try:
        use_atomic = meta.atomic if meta else True

        if is_async:
            # Async action — use asgiref.sync to execute
            from asgiref.sync import async_to_sync

            if use_atomic:
                with transaction.atomic():
                    result = async_to_sync(fn)(request, **validated_params)
            else:
                result = async_to_sync(fn)(request, **validated_params)
        elif use_atomic:
            with transaction.atomic():
                result = fn(request, **validated_params)
        else:
            result = fn(request, **validated_params)

    except Exception as e:
        logger.exception(f"Action '{action_name}' failed: {e}")
        return JsonResponse(
            {"status": "error", "message": str(e)},
            status=500,
        )

    # Format response
    return _format_response(result)


def _format_response(result: Any) -> JsonResponse:
    """Format the action result into a standard JSON response."""
    if isinstance(result, HttpResponse):
        return result

    if isinstance(result, dict):
        # Check for special response keys
        response_data: dict[str, Any] = {"status": "success"}

        # Standard data
        if "redirect" in result:
            response_data["redirect"] = result.pop("redirect")
        if "toast" in result:
            response_data["toast"] = result.pop("toast")
        if "fragment" in result:
            response_data["fragment"] = result.pop("fragment")
        if "store_updates" in result:
            response_data["store_updates"] = result.pop("store_updates")

        # Remaining data
        response_data["data"] = result

        return JsonResponse(response_data)

    # Simple return value
    return JsonResponse({"status": "success", "data": result})

"""JWT API endpoints — token, refresh, revoke, verify."""

from __future__ import annotations

import json

from django.contrib.auth import authenticate
from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST


@csrf_exempt
@require_POST
def jwt_token(request: HttpRequest) -> JsonResponse:
    """POST /api/auth/token — get access + refresh tokens via email/password."""
    from mangoflow.core.auth.jwt.tokens import create_access_token, create_refresh_token

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid JSON"}, status=400)

    email = data.get("email", "")
    password = data.get("password", "")

    user = authenticate(request, username=email, password=password)
    if user is None:
        return JsonResponse({"error": "invalid credentials"}, status=401)

    return JsonResponse({
        "access": create_access_token(user.pk),
        "refresh": create_refresh_token(user.pk),
        "token_type": "Bearer",
    })


@csrf_exempt
@require_POST
def jwt_refresh(request: HttpRequest) -> JsonResponse:
    """POST /api/auth/token/refresh — exchange a refresh token for a new access token."""
    from mangoflow.core.auth.jwt.tokens import create_access_token, decode_token, JWTError

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid JSON"}, status=400)

    refresh_token = data.get("refresh", "")

    try:
        payload = decode_token(refresh_token)
    except JWTError as e:
        return JsonResponse({"error": str(e)}, status=401)

    if payload.get("type") != "refresh":
        return JsonResponse({"error": "not a refresh token"}, status=401)

    user_id = payload.get("sub")
    return JsonResponse({
        "access": create_access_token(user_id),
        "token_type": "Bearer",
    })


@csrf_exempt
@require_POST
def jwt_revoke(request: HttpRequest) -> JsonResponse:
    """POST /api/auth/token/revoke — revoke a token (logout)."""
    from mangoflow.core.auth.jwt.tokens import revoke_token

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid JSON"}, status=400)

    token = data.get("token", "")
    if token:
        revoke_token(token)

    return JsonResponse({"status": "revoked"})


@csrf_exempt
@require_POST
def jwt_verify(request: HttpRequest) -> JsonResponse:
    """POST /api/auth/token/verify — check if a token is valid."""
    from mangoflow.core.auth.jwt.tokens import verify_token

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid JSON"}, status=400)

    token = data.get("token", "")
    payload = verify_token(token)

    if payload is None:
        return JsonResponse({"valid": False}, status=401)

    return JsonResponse({"valid": True, "payload": payload})

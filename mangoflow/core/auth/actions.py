"""Pre-built auth actions for MangoFlow.

These actions are auto-registered and callable as:
    x-action="auth.login"
    x-action="auth.register"
    x-action="auth.logout"
"""

from __future__ import annotations

from typing import Optional

from django.contrib.auth import authenticate, login, logout

from mangoflow.core.actions.decorator import action


@action(public=True)
def auth_login(request, email: str, password: str):
    """Authenticate and log in a user."""
    user = authenticate(request, username=email, password=password)
    if user is None:
        return {"status": "error", "errors": {"email": ["Invalid email or password."]}}

    login(request, user)
    from django.conf import settings

    config = getattr(settings, "MANGOFLOW_CONFIG", None)
    redirect_url = config.auth.login_redirect if config else "/"

    return {"redirect": redirect_url}


@action(public=True)
def auth_register(request, email: str, password: str, name: str = ""):
    """Register a new user."""
    from django.contrib.auth import get_user_model

    User = get_user_model()

    if User.objects.filter(email=email).exists():
        return {"status": "error", "errors": {"email": ["This email is already registered."]}}

    user = User.objects.create_user(
        username=email,
        email=email,
        password=password,
    )
    if name and hasattr(user, "first_name"):
        user.first_name = name
        user.save(update_fields=["first_name"])

    login(request, user)
    return {"redirect": "/"}


@action
def auth_logout(request):
    """Log out the current user."""
    logout(request)
    return {"redirect": "/"}


@action(public=True)
def auth_forgot_password(request, email: str):
    """Initiate password reset (generates token)."""
    from django.contrib.auth import get_user_model
    from django.contrib.auth.tokens import default_token_generator

    User = get_user_model()

    try:
        user = User.objects.get(email=email)
        token = default_token_generator.make_token(user)
        # In production, send email here. For now, return success.
        return {"status": "success", "data": {"message": "Password reset email sent."}}
    except User.DoesNotExist:
        # Don't reveal whether email exists
        return {"status": "success", "data": {"message": "Password reset email sent."}}


@action(public=True)
def auth_reset_password(request, token: str, email: str, password: str):
    """Reset password with a valid token."""
    from django.contrib.auth import get_user_model
    from django.contrib.auth.tokens import default_token_generator

    User = get_user_model()

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return {"status": "error", "errors": {"token": ["Invalid or expired token."]}}

    if not default_token_generator.check_token(user, token):
        return {"status": "error", "errors": {"token": ["Invalid or expired token."]}}

    user.set_password(password)
    user.save()
    return {"redirect": "/login"}

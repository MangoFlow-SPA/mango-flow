"""Email sending with template support."""

from __future__ import annotations

from typing import Any

from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags


def send(
    template: str = "",
    to: str | list[str] = "",
    context: dict[str, Any] | None = None,
    subject: str = "",
    from_email: str = "",
    body: str = "",
) -> int:
    """Send an email, optionally using a template.

    Usage:
        from mangoflow.core import email
        email.send(
            template='emails/welcome',
            to='user@example.com',
            context={'user': user},
            subject='Welcome!',
        )
    """
    recipients = [to] if isinstance(to, str) else to
    ctx = context or {}

    if template:
        # Try HTML template first
        html_body = ""
        try:
            html_body = render_to_string(f"{template}.html", ctx)
        except Exception:
            try:
                html_body = render_to_string(template, ctx)
            except Exception:
                pass

        text_body = body or strip_tags(html_body)

        return send_mail(
            subject=subject,
            message=text_body,
            from_email=from_email or None,
            recipient_list=recipients,
            html_message=html_body if html_body else None,
        )

    return send_mail(
        subject=subject,
        message=body,
        from_email=from_email or None,
        recipient_list=recipients,
    )

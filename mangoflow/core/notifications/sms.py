"""SMS providers — Twilio, Vonage (Nexmo), and a console backend for dev.

Usage:
    from mangoflow.core.notifications.sms import send_sms
    send_sms("+15551234567", "Your code is 123456")

Provider is selected via Config.notifications.sms_provider:
    'console' (default in dev), 'twilio', or 'vonage'.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Callable

logger = logging.getLogger("mangoflow.notifications.sms")


@dataclass
class SMSMessage:
    to: str
    body: str
    sender: str = ""
    provider: str = ""
    sent: bool = False
    error: str = ""


_outbox: list[SMSMessage] = []
_provider: Callable[[SMSMessage], None] | None = None


def send_sms(to: str, body: str, sender: str = "") -> SMSMessage:
    """Send an SMS via the configured provider."""
    msg = SMSMessage(to=to, body=body, sender=sender)
    provider = _provider or _console_provider
    try:
        provider(msg)
        msg.sent = True
    except Exception as e:
        msg.error = str(e)
        logger.error(f"sms send failed: {e}")
    _outbox.append(msg)
    return msg


def get_outbox() -> list[SMSMessage]:
    """Return the in-process outbox (useful for tests)."""
    return list(_outbox)


def clear_outbox() -> None:
    _outbox.clear()


def configure_provider(name: str, **credentials: Any) -> None:
    """Set the active SMS provider by name."""
    global _provider
    name = name.lower()
    if name == "twilio":
        _provider = _make_twilio(**credentials)
    elif name == "vonage":
        _provider = _make_vonage(**credentials)
    elif name == "console":
        _provider = _console_provider
    elif name == "memory":
        _provider = _memory_provider
    else:
        raise ValueError(f"Unknown SMS provider: {name}")


def _console_provider(msg: SMSMessage) -> None:
    msg.provider = "console"
    print(f"[SMS] to={msg.to} from={msg.sender or '<default>'}: {msg.body}")


def _memory_provider(msg: SMSMessage) -> None:
    msg.provider = "memory"


def _make_twilio(account_sid: str = "", auth_token: str = "", from_number: str = "", **_: Any):
    """Build a Twilio sender. Imports twilio lazily."""
    def send(msg: SMSMessage) -> None:
        msg.provider = "twilio"
        if not account_sid or not auth_token:
            raise RuntimeError("twilio credentials missing")
        try:
            from twilio.rest import Client  # type: ignore
        except ImportError as e:
            raise RuntimeError("twilio package not installed") from e
        Client(account_sid, auth_token).messages.create(
            to=msg.to,
            from_=msg.sender or from_number,
            body=msg.body,
        )
    return send


def _make_vonage(api_key: str = "", api_secret: str = "", from_name: str = "", **_: Any):
    """Build a Vonage (Nexmo) sender."""
    def send(msg: SMSMessage) -> None:
        msg.provider = "vonage"
        if not api_key or not api_secret:
            raise RuntimeError("vonage credentials missing")
        try:
            import vonage  # type: ignore
        except ImportError as e:
            raise RuntimeError("vonage package not installed") from e
        client = vonage.Client(key=api_key, secret=api_secret)
        client.sms.send_message({
            "from": msg.sender or from_name,
            "to": msg.to,
            "text": msg.body,
        })
    return send

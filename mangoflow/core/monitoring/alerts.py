"""Alert rules — fire webhooks when thresholds are breached.

Usage:
    register_alert(
        name="high_error_rate",
        metric="http_errors_total",
        threshold=100,
        comparison=">",
        webhook="https://hooks.slack.com/...",
    )
    check_alerts({"http_errors_total": 150})  # triggers it
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from typing import Any, Callable

logger = logging.getLogger("mangoflow.monitoring.alerts")


@dataclass
class AlertRule:
    name: str
    metric: str
    threshold: float
    comparison: str = ">"  # > | >= | < | <= | ==
    webhook: str = ""
    message: str = ""

    def evaluate(self, value: float) -> bool:
        ops = {
            ">": lambda a, b: a > b,
            ">=": lambda a, b: a >= b,
            "<": lambda a, b: a < b,
            "<=": lambda a, b: a <= b,
            "==": lambda a, b: a == b,
        }
        return ops.get(self.comparison, ops[">"])(value, self.threshold)


@dataclass
class Alert:
    rule: AlertRule
    value: float
    message: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule": self.rule.name,
            "metric": self.rule.metric,
            "value": self.value,
            "threshold": self.rule.threshold,
            "message": self.message,
        }


_rules: list[AlertRule] = []
_triggered: list[Alert] = []
# Test hook for webhook delivery
_webhook_sender: Callable[[str, dict], None] | None = None


def register_alert(
    name: str,
    metric: str,
    threshold: float,
    comparison: str = ">",
    webhook: str = "",
    message: str = "",
) -> AlertRule:
    rule = AlertRule(
        name=name,
        metric=metric,
        threshold=threshold,
        comparison=comparison,
        webhook=webhook,
        message=message,
    )
    _rules.append(rule)
    return rule


def check_alerts(metrics: dict[str, float]) -> list[Alert]:
    """Evaluate all rules against the given metrics. Fire webhooks for matches."""
    fired: list[Alert] = []
    for rule in _rules:
        if rule.metric not in metrics:
            continue
        value = metrics[rule.metric]
        if rule.evaluate(value):
            msg = rule.message or (
                f"{rule.metric}={value} {rule.comparison} {rule.threshold}"
            )
            alert = Alert(rule=rule, value=value, message=msg)
            fired.append(alert)
            _triggered.append(alert)
            _send_webhook(rule.webhook, alert.to_dict())
            logger.warning(f"alert fired: {rule.name} — {msg}")
    return fired


def _send_webhook(url: str, payload: dict[str, Any]) -> None:
    if not url:
        return
    if _webhook_sender is not None:
        _webhook_sender(url, payload)
        return
    # Best-effort delivery via stdlib
    try:
        from urllib import request
        req = request.Request(
            url,
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        request.urlopen(req, timeout=5)
    except Exception as e:
        logger.error(f"webhook delivery failed: {e}")


def get_triggered() -> list[Alert]:
    return list(_triggered)


def clear_alerts() -> None:
    _rules.clear()
    _triggered.clear()


def set_webhook_sender(fn: Callable[[str, dict], None] | None) -> None:
    """Override webhook delivery (used in tests)."""
    global _webhook_sender
    _webhook_sender = fn

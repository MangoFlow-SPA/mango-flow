"""Metrics collector — in-memory implementation.

For production with multi-process workers, use prometheus_client with
a multiprocess directory or push to a remote collector.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from threading import Lock
from typing import Any


@dataclass
class Metric:
    """A single metric definition + values."""
    name: str
    type: str  # counter | gauge | histogram
    help: str = ""
    values: dict[str, float] = field(default_factory=dict)
    samples: list[float] = field(default_factory=list)


class MetricsRegistry:
    def __init__(self):
        self._metrics: dict[str, Metric] = {}
        self._lock = Lock()

    def counter(self, name: str, help: str = "") -> Metric:
        with self._lock:
            if name not in self._metrics:
                self._metrics[name] = Metric(name=name, type="counter", help=help)
            return self._metrics[name]

    def gauge(self, name: str, help: str = "") -> Metric:
        with self._lock:
            if name not in self._metrics:
                self._metrics[name] = Metric(name=name, type="gauge", help=help)
            return self._metrics[name]

    def histogram(self, name: str, help: str = "") -> Metric:
        with self._lock:
            if name not in self._metrics:
                self._metrics[name] = Metric(name=name, type="histogram", help=help)
            return self._metrics[name]

    def increment(self, name: str, value: float = 1, **labels: str) -> None:
        m = self.counter(name)
        key = _label_key(labels)
        with self._lock:
            m.values[key] = m.values.get(key, 0) + value

    def set_gauge(self, name: str, value: float, **labels: str) -> None:
        m = self.gauge(name)
        key = _label_key(labels)
        with self._lock:
            m.values[key] = value

    def observe(self, name: str, value: float, **labels: str) -> None:
        m = self.histogram(name)
        with self._lock:
            m.samples.append(value)
            # Keep only last 1000 samples
            if len(m.samples) > 1000:
                m.samples = m.samples[-1000:]

    def to_prometheus(self) -> str:
        """Export all metrics in Prometheus text format."""
        lines: list[str] = []
        with self._lock:
            for name, metric in sorted(self._metrics.items()):
                if metric.help:
                    lines.append(f"# HELP {name} {metric.help}")
                lines.append(f"# TYPE {name} {metric.type}")

                if metric.type == "histogram":
                    if metric.samples:
                        lines.append(f"{name}_sum {sum(metric.samples)}")
                        lines.append(f"{name}_count {len(metric.samples)}")
                else:
                    for label_str, value in metric.values.items():
                        if label_str:
                            lines.append(f"{name}{{{label_str}}} {value}")
                        else:
                            lines.append(f"{name} {value}")

        return "\n".join(lines) + "\n"

    def clear(self) -> None:
        with self._lock:
            self._metrics.clear()


_registry = MetricsRegistry()


def counter(name: str, help: str = "") -> Metric:
    return _registry.counter(name, help)


def gauge(name: str, help: str = "") -> Metric:
    return _registry.gauge(name, help)


def histogram(name: str, help: str = "") -> Metric:
    return _registry.histogram(name, help)


def increment(name: str, value: float = 1, **labels: str) -> None:
    _registry.increment(name, value, **labels)


def set_gauge(name: str, value: float, **labels: str) -> None:
    _registry.set_gauge(name, value, **labels)


def observe(name: str, value: float, **labels: str) -> None:
    _registry.observe(name, value, **labels)


def get_registry() -> MetricsRegistry:
    return _registry


def _label_key(labels: dict[str, str]) -> str:
    if not labels:
        return ""
    return ",".join(f'{k}="{v}"' for k, v in sorted(labels.items()))

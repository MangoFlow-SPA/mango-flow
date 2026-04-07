"""MangoFlow metrics — Prometheus-compatible metrics endpoint."""

from mangoflow.core.metrics.collector import (
    counter, gauge, histogram, increment, set_gauge, observe,
)
from mangoflow.core.metrics.views import metrics_view

__all__ = [
    "counter", "gauge", "histogram", "increment", "set_gauge", "observe",
    "metrics_view",
]

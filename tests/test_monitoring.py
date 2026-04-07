"""Tests for the Prod Hardening sprint."""

import pytest


# ── Alert rules ──


class TestAlerts:
    def setup_method(self):
        from mangoflow.core.monitoring.alerts import clear_alerts, set_webhook_sender
        clear_alerts()
        set_webhook_sender(None)

    def test_register_and_check(self):
        from mangoflow.core.monitoring.alerts import register_alert, check_alerts

        register_alert("high_errors", "errors", threshold=10, comparison=">")
        fired = check_alerts({"errors": 15})
        assert len(fired) == 1
        assert fired[0].rule.name == "high_errors"

    def test_no_fire_under_threshold(self):
        from mangoflow.core.monitoring.alerts import register_alert, check_alerts

        register_alert("high_errors", "errors", threshold=10)
        fired = check_alerts({"errors": 5})
        assert fired == []

    def test_comparisons(self):
        from mangoflow.core.monitoring.alerts import AlertRule

        assert AlertRule("a", "m", 10, ">").evaluate(11) is True
        assert AlertRule("a", "m", 10, ">=").evaluate(10) is True
        assert AlertRule("a", "m", 10, "<").evaluate(9) is True
        assert AlertRule("a", "m", 10, "<=").evaluate(10) is True
        assert AlertRule("a", "m", 10, "==").evaluate(10) is True
        assert AlertRule("a", "m", 10, ">").evaluate(10) is False

    def test_webhook_called(self):
        from mangoflow.core.monitoring.alerts import (
            register_alert, check_alerts, set_webhook_sender,
        )

        captured = []
        set_webhook_sender(lambda url, payload: captured.append((url, payload)))

        register_alert(
            "errs", "errors", threshold=5,
            webhook="https://hooks.example/x",
            message="Too many errors!",
        )
        check_alerts({"errors": 10})

        assert len(captured) == 1
        assert captured[0][0] == "https://hooks.example/x"
        assert captured[0][1]["value"] == 10
        assert captured[0][1]["message"] == "Too many errors!"

    def test_metric_not_present(self):
        from mangoflow.core.monitoring.alerts import register_alert, check_alerts

        register_alert("x", "missing_metric", threshold=1)
        assert check_alerts({"other": 999}) == []

    def test_get_triggered(self):
        from mangoflow.core.monitoring.alerts import (
            register_alert, check_alerts, get_triggered,
        )

        register_alert("a", "m", 1)
        check_alerts({"m": 5})
        check_alerts({"m": 7})
        assert len(get_triggered()) == 2


# ── Memory ──


class TestMemory:
    def test_snapshot_returns_object_count(self):
        from mangoflow.core.monitoring.memory import snapshot_memory

        snap = snapshot_memory()
        assert snap.objects > 0

    def test_detect_growth_above_threshold(self):
        from mangoflow.core.monitoring.memory import MemorySnapshot, detect_growth

        before = MemorySnapshot(objects=1000)
        after = MemorySnapshot(objects=1500)  # 50% growth
        assert detect_growth(before, after, threshold=0.10) is True

    def test_detect_growth_below_threshold(self):
        from mangoflow.core.monitoring.memory import MemorySnapshot, detect_growth

        before = MemorySnapshot(objects=1000)
        after = MemorySnapshot(objects=1050)  # 5%
        assert detect_growth(before, after, threshold=0.10) is False

    def test_detect_growth_zero_baseline(self):
        from mangoflow.core.monitoring.memory import MemorySnapshot, detect_growth

        assert detect_growth(MemorySnapshot(0), MemorySnapshot(100)) is False


# ── Connection pooling ──


class TestPool:
    def test_build_pool_options_defaults(self):
        from mangoflow.core.monitoring.pool import build_pool_options

        opts = build_pool_options()
        assert "pool" in opts
        assert opts["pool"]["min_size"] == 4
        assert opts["pool"]["max_size"] == 20

    def test_build_pool_options_custom(self):
        from mangoflow.core.monitoring.pool import build_pool_options

        opts = build_pool_options(min_size=2, max_size=50)
        assert opts["pool"]["min_size"] == 2
        assert opts["pool"]["max_size"] == 50

    def test_apply_pool_only_to_postgres(self):
        from mangoflow.core.monitoring.pool import apply_pool_to_databases

        databases = {
            "default": {"ENGINE": "django.db.backends.postgresql"},
            "legacy": {"ENGINE": "django.db.backends.sqlite3"},
        }
        apply_pool_to_databases(databases)

        assert "pool" in databases["default"]["OPTIONS"]
        assert "OPTIONS" not in databases["legacy"]


# ── Deploy CLI (already exists) ──


class TestDeployCommand:
    def test_command_registered(self):
        from typer.testing import CliRunner
        from mangoflow.cli import app

        runner = CliRunner()
        result = runner.invoke(app, ["deploy", "--help"])
        assert result.exit_code == 0
        assert "target" in result.output.lower() or "deploy" in result.output.lower()

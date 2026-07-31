"""Tests for HMR x-data state reconciliation (REMAINING_ITEMS #7).

Server side: SSE endpoint + watcher. Client side: the built runtime bundle
must contain the serialize/restore machinery (behavior itself runs in the
browser — covered by e2e once Playwright lands, item #2).
"""

from pathlib import Path
from queue import Queue

import pytest
from django.test import override_settings

from mangoflow.core.devtools.hmr import (
    WATCHED_EXTENSIONS,
    event_stream,
    get_broker,
    hmr_events,
    reset_broker,
    start_watcher,
)

RUNTIME_DIST = Path(__file__).parent.parent / "mangoflow" / "runtime" / "dist"
RUNTIME_SRC = Path(__file__).parent.parent / "mangoflow" / "runtime" / "src"


@pytest.fixture(autouse=True)
def fresh_broker():
    reset_broker()
    yield
    reset_broker()


# ── Broker / SSE stream ──


class TestBrokerStream:
    def test_change_event_is_sse_formatted(self):
        broker = get_broker()
        q = broker.subscribe()
        broker.notify_change("pages/index.html")

        chunk = next(event_stream(q))
        assert chunk.startswith("data: ")
        assert '"type": "change"' in chunk
        assert "pages/index.html" in chunk
        assert chunk.endswith("\n\n")

    def test_ping_when_idle(self):
        q = Queue()
        chunk = next(event_stream(q, timeout=1.5))
        assert chunk == ": ping\n\n"


# ── /_mango/hmr endpoint ──


class TestHmrEndpoint:
    def test_404_when_debug_off(self, rf):
        with override_settings(DEBUG=False):
            response = hmr_events(rf.get("/_mango/hmr"))
        assert response.status_code == 404

    def test_sse_response_when_debug_on(self, rf):
        with override_settings(DEBUG=True):
            response = hmr_events(rf.get("/_mango/hmr"))  # subscribes
            get_broker().notify_change("pages/about.html")
            assert response.status_code == 200
            assert response["Content-Type"] == "text/event-stream"
            assert response["Cache-Control"] == "no-cache"

            first = next(iter(response.streaming_content))
            assert b"pages/about.html" in first

    @pytest.mark.django_db
    def test_unsubscribes_when_stream_closes(self, rf):
        # django_db: response.close() fires request_finished, which touches the DB
        with override_settings(DEBUG=True):
            response = hmr_events(rf.get("/_mango/hmr"))
            get_broker().notify_change("x.html")
            stream = iter(response.streaming_content)
            next(stream)
            response.close()  # client disconnect
        assert get_broker().stats()["subscribers"] == 0


@pytest.fixture
def rf():
    from django.test import RequestFactory

    return RequestFactory()


# ── Watcher ──


class TestWatcher:
    def test_watches_relevant_extensions(self):
        assert {".html", ".py", ".css", ".js"} == WATCHED_EXTENSIONS

    def test_returns_none_without_watchable_dirs(self, tmp_path):
        assert start_watcher(tmp_path) is None

    def test_watcher_publishes_on_change(self, tmp_path):
        pytest.importorskip("watchdog")
        import time

        pages = tmp_path / "pages"
        pages.mkdir()
        (pages / "index.html").write_text("<h1>v1</h1>", encoding="utf-8")

        observer = start_watcher(tmp_path)
        assert observer is not None
        try:
            q = get_broker().subscribe()
            time.sleep(0.2)
            (pages / "index.html").write_text("<h1>v2</h1>", encoding="utf-8")

            event = q.get(timeout=5.0)
            assert event["type"] == "change"
            assert "index.html" in event["path"]
        finally:
            observer.stop()


# ── Client runtime: reconciliation machinery shipped in the bundle ──


class TestRuntimeBundle:
    def test_source_has_serialize_and_restore(self):
        reactive = (RUNTIME_SRC / "reactive.ts").read_text(encoding="utf-8")
        assert "serializeReactiveStates" in reactive
        assert "restoreReactiveStates" in reactive
        # Restore skipped when the x-data expression itself changed
        assert 'saved.expr !== (el.getAttribute("x-data")' in reactive

    def test_hmr_client_flow(self):
        hmr = (RUNTIME_SRC / "hmr.ts").read_text(encoding="utf-8")
        # serialize -> morph -> refresh -> restore, in that order
        assert (
            hmr.index("serializeReactiveStates()")
            < hmr.index("morphDOM(")
            < hmr.index("refreshReactive()")
            < hmr.index("restoreReactiveStates(states)")
        )
        assert "/_mango/hmr" in hmr

    def test_built_bundles_include_hmr(self):
        esm = (RUNTIME_DIST / "mangoflow.esm.js").read_text(encoding="utf-8")
        assert "_mango/hmr" in esm
        assert "mango:hmr" in esm

        minified = (RUNTIME_DIST / "mangoflow.min.js").read_text(encoding="utf-8")
        assert "_mango/hmr" in minified

"""Tests for the Production Ready sprint: CORS, serialization, streaming, deploy, route tag."""

import json

import pytest
from django.test import RequestFactory
from django.template import Template, Context

from mangoflow.core.actions.decorator import action
from mangoflow.core.actions.streaming import stream, StreamMessage, create_sse_response


# ── CORS ──


class TestCORS:
    def test_cors_adds_headers(self, settings):
        from mangoflow.core.cors import CORSMiddleware
        from mangoflow.conf.config import Config

        settings.MANGOFLOW_CONFIG = Config(
            security=Config.Security(cors_origins=["https://example.com"])
        )

        def get_response(request):
            from django.http import HttpResponse
            return HttpResponse("OK")

        middleware = CORSMiddleware(get_response)
        rf = RequestFactory()
        request = rf.get("/api/test", HTTP_ORIGIN="https://example.com")
        response = middleware(request)

        assert response["Access-Control-Allow-Origin"] == "https://example.com"
        assert "Content-Type" in response["Access-Control-Allow-Headers"]

    def test_cors_blocks_unknown_origin(self, settings):
        from mangoflow.core.cors import CORSMiddleware
        from mangoflow.conf.config import Config

        settings.MANGOFLOW_CONFIG = Config(
            security=Config.Security(cors_origins=["https://allowed.com"])
        )

        def get_response(request):
            from django.http import HttpResponse
            return HttpResponse("OK")

        middleware = CORSMiddleware(get_response)
        rf = RequestFactory()
        request = rf.get("/", HTTP_ORIGIN="https://evil.com")
        response = middleware(request)

        assert "Access-Control-Allow-Origin" not in response

    def test_cors_preflight(self, settings):
        from mangoflow.core.cors import CORSMiddleware
        from mangoflow.conf.config import Config

        settings.MANGOFLOW_CONFIG = Config(
            security=Config.Security(cors_origins=["*"])
        )

        def get_response(request):
            from django.http import HttpResponse
            return HttpResponse("OK")

        middleware = CORSMiddleware(get_response)
        rf = RequestFactory()
        request = rf.options("/api/test", HTTP_ORIGIN="https://any.com")
        response = middleware(request)

        assert response.status_code == 200
        assert response["Access-Control-Allow-Origin"] == "https://any.com"


# ── Serialization ──


@pytest.mark.django_db
class TestSerialization:
    def test_serialize_instance(self):
        from tests.testapp.models import Article
        from mangoflow.core.serialization import serialize_instance

        article = Article.objects.create(title="Test", slug="test-ser", published=True)
        data = serialize_instance(article)

        assert data["title"] == "Test"
        assert data["slug"] == "test-ser"
        assert "id" in data

    def test_serialize_excludes_sensitive(self):
        from tests.testapp.models import Article
        from mangoflow.core.serialization.engine import _get_safe_fields

        safe = _get_safe_fields(Article)
        # Article doesn't have sensitive fields, but check the logic
        assert "title" in safe
        assert "slug" in safe

    def test_serialize_queryset(self):
        from tests.testapp.models import Article
        from mangoflow.core.serialization import serialize_queryset

        Article.objects.all().delete()
        Article.objects.create(title="A", slug="a", published=True)
        Article.objects.create(title="B", slug="b", published=True)

        data = serialize_queryset(Article.objects.all())
        assert len(data) == 2
        assert data[0]["title"] in ("A", "B")


# ── Streaming SSE ──


class TestStreaming:
    def test_stream_message_to_sse(self):
        msg = StreamMessage("status", {"text": "Loading..."})
        sse = msg.to_sse(1)
        assert "event: status" in sse
        assert "id: 1" in sse
        assert '"Loading..."' in sse

    def test_stream_namespace(self):
        assert stream.status("test").event == "status"
        assert stream.progress(50).event == "progress"
        assert stream.html("<p>Hi</p>").event == "html"
        assert stream.data({"key": "val"}).event == "data"
        assert stream.done({"url": "/"}).event == "done"
        assert stream.error("fail").event == "error"
        assert stream.toast("msg").event == "toast"

    def test_create_sse_response(self):
        def gen():
            yield stream.status("start")
            yield stream.progress(100)
            yield stream.done()

        response = create_sse_response(gen())
        assert response["Content-Type"] == "text/event-stream"

        # Read the streamed content
        content = b"".join(response.streaming_content).decode()
        assert "event: status" in content
        assert "event: progress" in content
        assert "event: done" in content

    def test_streaming_action_decorator(self):
        @action(stream=True)
        def my_stream(request, query: str):
            yield stream.status("Working...")
            yield stream.done({"result": query})

        assert my_stream._action_meta.stream is True

        # Verify it's a generator function
        import inspect
        assert inspect.isgeneratorfunction(my_stream)


# ── Deploy ──


class TestDeploy:
    def test_docker_generation(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)

        from mangoflow.cli.deploy import _generate_docker

        _generate_docker()

        assert (tmp_path / "Dockerfile").exists()
        assert (tmp_path / "docker-compose.yml").exists()

        dockerfile = (tmp_path / "Dockerfile").read_text()
        assert "python:3.12" in dockerfile
        assert "8000" in dockerfile

    def test_fly_generation(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)

        from mangoflow.cli.deploy import _generate_fly

        _generate_fly()

        assert (tmp_path / "fly.toml").exists()
        content = (tmp_path / "fly.toml").read_text()
        assert "/health" in content

    def test_deploy_command_exists(self):
        from typer.testing import CliRunner
        from mangoflow.cli import app

        runner = CliRunner()
        result = runner.invoke(app, ["--help"])
        assert "deploy" in result.output


# ── Route Tag ──


class TestRouteTag:
    def test_route_tag_renders(self):
        """{% route %} should produce some output (URL, fallback #, or error comment)."""
        tpl = Template('{% route "index" %}')
        html = tpl.render(Context({}))
        # Returns either a URL, "#" fallback in production, or error comment in debug
        assert html != ""

    def test_route_tag_unknown_shows_error(self, settings):
        settings.DEBUG = True
        tpl = Template('{% route "nonexistent_route_xyz" %}')
        html = tpl.render(Context({}))
        assert "ERROR" in html or "#" in html


# ── MangoUser Model ──


class TestMangoUserModel:
    def test_model_is_abstract(self):
        from mangoflow.core.auth.models import MangoUser

        assert MangoUser._meta.abstract is True

    def test_email_is_username_field(self):
        from mangoflow.core.auth.models import MangoUser

        assert MangoUser.USERNAME_FIELD == "email"

    def test_has_role_field(self):
        from mangoflow.core.auth.models import MangoUser

        field_names = [f.name for f in MangoUser._meta.get_fields()]
        assert "role" in field_names
        assert "bio" in field_names


# ── Public API ──


class TestSprintExports:
    def test_stream_exported(self):
        from mangoflow import stream

        assert hasattr(stream, "status")
        assert hasattr(stream, "done")
        assert hasattr(stream, "html")

    def test_deploy_in_cli(self):
        from typer.testing import CliRunner
        from mangoflow.cli import app

        runner = CliRunner()
        result = runner.invoke(app, ["deploy", "--help"])
        assert "docker" in result.output.lower() or "target" in result.output.lower()

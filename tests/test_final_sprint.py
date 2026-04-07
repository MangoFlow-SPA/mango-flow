"""Tests for the final sprint — checks, test cmd, settings cmd, streaming, io, launch.json."""

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner


# ── Custom checks ──


class TestChecksRegistry:
    def setup_method(self):
        from mangoflow.core.checks import clear_checks
        clear_checks()

    def test_register_with_decorator(self):
        from mangoflow.core.checks import check, get_checks, CheckIssue

        @check(name="my_check", severity="error")
        def my_check():
            return CheckIssue("nope")

        entries = get_checks()
        assert len(entries) == 1
        assert entries[0].name == "my_check"
        assert entries[0].severity == "error"

    def test_run_returns_issues(self):
        from mangoflow.core.checks import check, run_all_checks, CheckIssue

        @check
        def ok():
            return None

        @check
        def fail():
            return CheckIssue("bad", hint="fix it")

        results = run_all_checks()
        assert len(results) == 1
        assert results[0][1].message == "bad"
        assert results[0][1].hint == "fix it"

    def test_run_collects_list_of_issues(self):
        from mangoflow.core.checks import check, run_all_checks, CheckIssue

        @check
        def many():
            return [CheckIssue("one"), CheckIssue("two")]

        results = run_all_checks()
        assert len(results) == 2

    def test_exception_becomes_error(self):
        from mangoflow.core.checks import check, run_all_checks

        @check
        def boom():
            raise RuntimeError("kaboom")

        results = run_all_checks()
        assert len(results) == 1
        assert results[0][1].severity == "error"
        assert "kaboom" in results[0][1].message

    def test_autodiscover(self, tmp_path):
        from mangoflow.core.checks import autodiscover_checks, get_checks

        checks_dir = tmp_path / "checks"
        checks_dir.mkdir()
        (checks_dir / "rules.py").write_text(
            "from mangoflow.core.checks import check, CheckIssue\n"
            "@check\n"
            "def discovered(): return CheckIssue('found me')\n"
        )
        loaded = autodiscover_checks(tmp_path)
        assert loaded == 1
        assert any(e.name == "discovered" for e in get_checks())


# ── mango test command ──


class TestTestCommand:
    def test_command_registered(self):
        from mangoflow.cli import app
        runner = CliRunner()
        result = runner.invoke(app, ["test", "--help"])
        assert result.exit_code == 0
        assert "coverage" in result.output


# ── mango settings show / export ──


class TestSettingsCommand:
    def test_show_registered(self):
        from mangoflow.cli import app
        runner = CliRunner()
        result = runner.invoke(app, ["settings", "show", "--help"])
        assert result.exit_code == 0

    def test_export_writes_file(self, tmp_path):
        from mangoflow.cli.settings_cmd import export
        import typer

        out = tmp_path / "exported_settings.py"
        # Call directly bypassing typer wrapper
        try:
            export(output=out)
        except typer.Exit:
            pass
        assert out.is_file()
        content = out.read_text()
        assert "DO NOT EDIT" in content
        assert "DEBUG" in content

    def test_show_runs(self):
        from mangoflow.cli.settings_cmd import show
        # Just verify it doesn't crash
        show(section="")


# ── LLM streaming ──


class TestLLMStreaming:
    def test_is_token_stream_action(self):
        from mangoflow.core.actions.llm_streaming import is_token_stream_action

        def gen():
            yield 1

        async def agen():
            yield 1

        def normal():
            return 1

        assert is_token_stream_action(gen) is True
        assert is_token_stream_action(agen) is True
        assert is_token_stream_action(normal) is False

    def test_sync_stream_response(self):
        from mangoflow.core.actions.llm_streaming import stream_tokens
        from django.test import RequestFactory

        def chat(request, prompt: str):
            for word in prompt.split():
                yield word

        rf = RequestFactory()
        response = stream_tokens(chat, rf.get("/"), kwargs={"prompt": "hello world"})
        assert response["Content-Type"] == "text/event-stream"
        body = b"".join(response.streaming_content)
        assert b"data: hello" in body
        assert b"data: world" in body
        assert b"event: done" in body

    def test_dict_payload_serialized(self):
        from mangoflow.core.actions.llm_streaming import stream_tokens
        from django.test import RequestFactory

        def gen(request):
            yield {"token": "hi"}

        rf = RequestFactory()
        response = stream_tokens(gen, rf.get("/"))
        body = b"".join(response.streaming_content)
        assert b'{"token": "hi"}' in body


# ── Admin io: CSV/XLSX export + CSV import ──


class TestAdminIO:
    def test_export_csv(self):
        from mangoflow.core.admin.io import export_queryset_csv

        class Obj:
            def __init__(self, name, age):
                self.name = name
                self.age = age

        rows = [Obj("Alice", 30), Obj("Bob", 25)]
        csv_text = export_queryset_csv(rows, ["name", "age"])
        assert "name,age" in csv_text
        assert "Alice,30" in csv_text
        assert "Bob,25" in csv_text

    def test_export_csv_dotted_field(self):
        from mangoflow.core.admin.io import export_queryset_csv

        class Author:
            name = "Carol"

        class Post:
            title = "Hello"
            author = Author()

        text = export_queryset_csv([Post()], ["title", "author.name"])
        assert "Hello,Carol" in text

    def test_xlsx_skipped_without_openpyxl(self, monkeypatch):
        from mangoflow.core.admin import io

        monkeypatch.setattr(io, "has_openpyxl", lambda: False)
        with pytest.raises(RuntimeError):
            io.export_queryset_xlsx([], ["x"])

    @pytest.mark.django_db
    def test_import_csv(self):
        from mangoflow.core.admin.io import import_csv
        from tests.testapp.models import Article
        import io as _io

        Article.objects.all().delete()
        csv_text = "title,slug\nFirst,first\nSecond,second\n"
        report = import_csv(Article, _io.StringIO(csv_text))
        assert report["created"] == 2
        assert Article.objects.filter(title="First").exists()

    @pytest.mark.django_db
    def test_import_csv_reports_errors(self):
        from mangoflow.core.admin.io import import_csv
        from tests.testapp.models import Article
        import io as _io

        Article.objects.all().delete()
        # Missing required title -> validation error
        csv_text = "title,slug\nValid,dup\nAnother,dup\n"
        report = import_csv(Article, _io.StringIO(csv_text))
        assert report["created"] == 1
        assert len(report["errors"]) == 1


# ── launch.json template ──


class TestLaunchJson:
    def test_launch_json_exists_and_valid(self):
        from mangoflow import __file__ as mf_file

        path = Path(mf_file).parent / "templates" / "launch.json"
        assert path.is_file()
        data = json.loads(path.read_text())
        assert data["version"] == "0.2.0"
        names = [c["name"] for c in data["configurations"]]
        assert any("dev" in n.lower() for n in names)
        assert any("test" in n.lower() for n in names)

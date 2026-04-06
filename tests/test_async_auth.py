"""Tests for the Async & Auth Complete sprint."""

from pathlib import Path

import pytest


# ── @task decorator ──


class TestTaskDecorator:
    def test_bare_decorator(self):
        from mangoflow.core.tasks import task

        @task
        def my_task(x: int):
            return x * 2

        assert my_task._is_task is True
        assert my_task._task_queue == "default"

    def test_decorator_with_options(self):
        from mangoflow.core.tasks import task

        @task(queue="emails", max_retries=5)
        def send_mail(to: str):
            pass

        assert send_mail._task_queue == "emails"
        assert send_mail._task_max_retries == 5

    def test_task_callable_directly(self):
        from mangoflow.core.tasks import task

        @task
        def add(a, b):
            return a + b

        # Should still be callable as a normal function
        assert add(2, 3) == 5

    def test_task_enqueue(self):
        from mangoflow.core.tasks import task, get_queue

        get_queue().clear()

        @task
        def increment(x):
            return x + 1

        job_id = increment.enqueue(5)
        assert job_id is not None

        stats = get_queue().stats()
        assert stats["pending"] == 1

    def test_task_run_pending(self):
        from mangoflow.core.tasks import task, get_queue, run_pending

        q = get_queue()
        q.clear()

        results = []

        @task
        def collect(value):
            results.append(value)
            return value

        collect.enqueue(1)
        collect.enqueue(2)
        collect.enqueue(3)

        processed = run_pending()
        assert processed == 3
        assert results == [1, 2, 3]

        stats = q.stats()
        assert stats["completed"] == 3

    def test_task_retry_on_failure(self):
        from mangoflow.core.tasks import task, get_queue, run_pending

        q = get_queue()
        q.clear()

        attempts = [0]

        @task
        def failing():
            attempts[0] += 1
            raise ValueError("nope")

        failing.enqueue()
        # Run all retries
        for _ in range(5):
            run_pending()

        # Should have retried max_retries times
        assert attempts[0] == 3
        assert q.stats()["failed"] == 1


# ── Email Templates ──


class TestEmailTemplates:
    def test_welcome_template_exists(self):
        path = Path(__file__).parent.parent / "mangoflow" / "core" / "email" / "templates" / "emails" / "welcome.html"
        assert path.exists()
        content = path.read_text(encoding="utf-8")
        assert "Welcome" in content

    def test_password_reset_template_exists(self):
        path = Path(__file__).parent.parent / "mangoflow" / "core" / "email" / "templates" / "emails" / "password_reset.html"
        assert path.exists()
        assert "reset_url" in path.read_text(encoding="utf-8")

    def test_verify_email_template_exists(self):
        path = Path(__file__).parent.parent / "mangoflow" / "core" / "email" / "templates" / "emails" / "verify_email.html"
        assert path.exists()


# ── Auth context processor ──


class TestAuthContext:
    def test_anonymous_user(self):
        from mangoflow.core.auth.context import auth_context
        from django.test import RequestFactory
        from django.contrib.auth.models import AnonymousUser

        rf = RequestFactory()
        request = rf.get("/")
        request.user = AnonymousUser()

        ctx = auth_context(request)
        assert ctx["is_authenticated"] is False
        assert ctx["user"] == request.user

    def test_authenticated_user(self):
        from mangoflow.core.auth.context import auth_context
        from django.test import RequestFactory

        class FakeUser:
            is_authenticated = True

        rf = RequestFactory()
        request = rf.get("/")
        request.user = FakeUser()

        ctx = auth_context(request)
        assert ctx["is_authenticated"] is True


# ── Form validation Python → JS ──


class TestFormValidation:
    def test_email_field_detection(self):
        from mangoflow.core.forms.validation import python_type_to_html_attrs

        attrs = python_type_to_html_attrs("email", str, has_default=False)
        assert attrs["type"] == "email"
        assert "required" in attrs

    def test_password_field_detection(self):
        from mangoflow.core.forms.validation import python_type_to_html_attrs

        attrs = python_type_to_html_attrs("password", str, has_default=False)
        assert attrs["type"] == "password"

    def test_int_type(self):
        from mangoflow.core.forms.validation import python_type_to_html_attrs

        attrs = python_type_to_html_attrs("count", int, has_default=False)
        assert attrs["type"] == "number"
        assert attrs["step"] == "1"

    def test_optional_not_required(self):
        from typing import Optional
        from mangoflow.core.forms.validation import python_type_to_html_attrs

        attrs = python_type_to_html_attrs("nickname", Optional[str], has_default=True, default=None)
        assert "required" not in attrs

    def test_action_form_schema(self):
        from mangoflow.core.actions.decorator import action
        from mangoflow.core.forms.validation import get_action_form_schema

        @action
        def register(request, email: str, password: str, age: int = 0):
            pass

        schema = get_action_form_schema(register)
        names = [s["name"] for s in schema]
        assert "email" in names
        assert "password" in names
        assert "age" in names

        email_field = next(s for s in schema if s["name"] == "email")
        assert email_field["type"] == "email"


# ── Sitemap ──


class TestSitemap:
    def test_sitemap_xml_generation(self, tmp_path, settings):
        from mangoflow.core.seo.sitemap import sitemap_xml
        from django.test import RequestFactory

        # Create a temp pages dir
        pages = tmp_path / "pages"
        pages.mkdir()
        (pages / "index.html").write_text("Home", encoding="utf-8")
        (pages / "about.html").write_text("About", encoding="utf-8")

        settings.MANGOFLOW_PROJECT_DIR = str(tmp_path)

        rf = RequestFactory()
        response = sitemap_xml(rf.get("/sitemap.xml"))

        assert response.status_code == 200
        assert response["Content-Type"] == "application/xml"

        content = response.content.decode()
        assert "<urlset" in content
        assert "about" in content

    def test_sitemap_excludes_dynamic(self, tmp_path, settings):
        from mangoflow.core.seo.sitemap import sitemap_xml
        from django.test import RequestFactory

        pages = tmp_path / "pages"
        pages.mkdir()
        (pages / "index.html").write_text("Home", encoding="utf-8")
        (pages / "blog").mkdir()
        (pages / "blog" / "[slug].html").write_text("Post", encoding="utf-8")

        settings.MANGOFLOW_PROJECT_DIR = str(tmp_path)

        rf = RequestFactory()
        response = sitemap_xml(rf.get("/sitemap.xml"))
        content = response.content.decode()

        # Static routes only
        assert "blog/<slug" not in content
        assert "[slug]" not in content


# ── mango generate auth ──


class TestGenerateAuth:
    def test_scaffolds_auth_pages(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)

        from mangoflow.cli.generate import generate_auth

        generate_auth()

        auth_dir = tmp_path / "pages" / "(auth)"
        assert (auth_dir / "login.html").exists()
        assert (auth_dir / "register.html").exists()
        assert (auth_dir / "logout.html").exists()
        assert (auth_dir / "forgot.html").exists()

        login = (auth_dir / "login.html").read_text()
        assert "auth.auth_login" in login
        assert "{% form" in login


# ── Public API ──


class TestSprintExports:
    def test_task_exported(self):
        from mangoflow import task

        assert callable(task)

    def test_get_queue_available(self):
        from mangoflow.core.tasks import get_queue

        q = get_queue()
        assert q is not None

"""Tests for the MangoFlow form system."""

import pytest
from django.conf import settings
from django.test import override_settings
from django.template import Template, Context

from mangoflow.core.forms.fields import render_field, render_submit


# ── Field rendering ──


class TestFieldRendering:
    def test_text_field(self):
        html = render_field(name="title", field_type="text", label="Title", required=True)
        assert 'name="title"' in html
        assert "required" in html
        assert "<label" in html
        assert "Title" in html

    def test_email_field(self):
        html = render_field(name="email", field_type="email")
        assert 'type="email"' in html

    def test_password_field(self):
        html = render_field(name="pw", field_type="password", min_length=8)
        assert 'type="password"' in html
        assert 'minlength="8"' in html

    def test_textarea_field(self):
        html = render_field(name="content", field_type="textarea", value="Hello")
        assert "<textarea" in html
        assert "Hello" in html

    def test_select_field(self):
        html = render_field(
            name="category", field_type="select",
            choices=[("tech", "Technology"), ("life", "Lifestyle")],
        )
        assert "<select" in html
        assert '<option value="tech">' in html

    def test_checkbox_field(self):
        html = render_field(name="agree", field_type="checkbox", value=True)
        assert 'type="checkbox"' in html
        assert "checked" in html

    def test_placeholder(self):
        html = render_field(name="search", placeholder="Search...")
        assert 'placeholder="Search..."' in html

    def test_error_container(self):
        html = render_field(name="title")
        assert 'data-error-for="title"' in html
        assert 'aria-live="polite"' in html

    def test_auto_label_from_name(self):
        html = render_field(name="first_name")
        assert "First Name" in html

    def test_help_text(self):
        html = render_field(name="bio", help_text="Tell us about yourself")
        assert "Tell us about yourself" in html


class TestSubmitRendering:
    def test_basic_submit(self):
        html = render_submit(label="Create")
        assert 'type="submit"' in html
        assert "Create" in html

    def test_loading_text(self):
        html = render_submit(label="Save", loading_text="Saving...")
        assert 'x-loading="Saving..."' in html


# ── Template tag integration ──


class TestFormTemplateTags:
    def test_form_tag_renders(self):
        tpl = Template(
            '{% form "blog.create_post" %}'
            '{% field "title" type="text" required %}'
            '{% submit "Create" loading="Creating..." %}'
            '{% endform %}'
        )
        from django.test import RequestFactory
        from django.contrib.sessions.backends.db import SessionStore
        from django.contrib.auth.models import AnonymousUser

        rf = RequestFactory()
        request = rf.get("/")
        request.session = SessionStore()
        request.user = AnonymousUser()

        html = tpl.render(Context({"request": request}))

        assert '<form' in html
        assert 'x-action="blog.create_post"' in html
        assert 'csrfmiddlewaretoken' in html
        assert 'name="title"' in html
        assert 'type="submit"' in html

    def test_field_tag_required(self):
        tpl = Template('{% field "email" type="email" required %}')
        html = tpl.render(Context({}))
        assert 'type="email"' in html
        assert "required" in html

    def test_submit_tag(self):
        tpl = Template('{% submit "Go" loading="Loading..." %}')
        html = tpl.render(Context({}))
        assert "Go" in html
        assert 'x-loading="Loading..."' in html


# ── Model form ──


@pytest.mark.django_db
class TestModelForm:
    def test_model_form_generates_fields(self):
        """{% model_form %} should generate fields from the test Article model."""
        from mangoflow.core.forms.model_forms import generate_model_form_fields

        html = generate_model_form_fields("testapp.Article", exclude=["slug"])
        assert 'name="title"' in html
        assert 'name="content"' in html
        assert 'name="published"' in html
        assert 'name="slug"' not in html  # excluded

    def test_model_form_template_tag(self):
        tpl = Template('{% model_form "testapp.Article" action="blog.create" exclude="slug" %}')

        from django.test import RequestFactory
        from django.contrib.sessions.backends.db import SessionStore
        from django.contrib.auth.models import AnonymousUser

        rf = RequestFactory()
        request = rf.get("/")
        request.session = SessionStore()
        request.user = AnonymousUser()

        html = tpl.render(Context({"request": request}))
        assert '<form' in html
        assert 'x-action="blog.create"' in html
        assert 'name="title"' in html

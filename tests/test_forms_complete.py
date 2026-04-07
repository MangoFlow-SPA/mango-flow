"""Tests for the Forms & Widgets Complete sprint."""

import pytest
from django.template import Template, Context


# ── Date Picker ──


class TestDatePicker:
    def test_basic(self):
        from mangoflow.core.forms.widgets import render_date_picker

        html = render_date_picker("birthdate")
        assert 'type="date"' in html
        assert 'name="birthdate"' in html

    def test_with_min_max(self):
        from mangoflow.core.forms.widgets import render_date_picker

        html = render_date_picker("event_date", min_value="2026-01-01", max_value="2026-12-31")
        assert 'min="2026-01-01"' in html
        assert 'max="2026-12-31"' in html

    def test_template_tag(self):
        tpl = Template('{% date_picker "birthdate" %}')
        html = tpl.render(Context({}))
        assert 'type="date"' in html


# ── Color Picker ──


class TestColorPicker:
    def test_basic(self):
        from mangoflow.core.forms.widgets import render_color_picker

        html = render_color_picker("theme")
        assert 'type="color"' in html
        assert 'value="#000000"' in html

    def test_with_value(self):
        from mangoflow.core.forms.widgets import render_color_picker

        html = render_color_picker("theme", value="#e94560")
        assert "#e94560" in html

    def test_template_tag(self):
        tpl = Template('{% color_picker "color" value="#ff0000" %}')
        html = tpl.render(Context({}))
        assert "#ff0000" in html


# ── Tags Input ──


class TestTagsInput:
    def test_basic(self):
        from mangoflow.core.forms.widgets import render_tags_input

        html = render_tags_input("tags")
        assert "x-data" in html
        assert "tags:" in html
        assert 'name="tags"' in html

    def test_with_initial(self):
        from mangoflow.core.forms.widgets import render_tags_input

        html = render_tags_input("tags", value=["python", "django"])
        assert "python" in html
        assert "django" in html

    def test_template_tag(self):
        tpl = Template('{% tags_input "skills" suggestions="python,go,rust" %}')
        html = tpl.render(Context({}))
        assert "skills" in html
        assert "x-data" in html


# ── Autocomplete ──


class TestAutocomplete:
    def test_basic(self):
        from mangoflow.core.forms.widgets import render_autocomplete

        html = render_autocomplete("user", source_url="/api/search/users")
        assert "x-data" in html
        assert "/api/search/users" in html
        assert "debounce" in html

    def test_template_tag(self):
        tpl = Template('{% autocomplete "user" source_url="/api/users" %}')
        html = tpl.render(Context({}))
        assert "/api/users" in html


# ── File Upload ──


class TestFileUpload:
    def test_basic(self):
        from mangoflow.core.forms.widgets import render_file_upload

        html = render_file_upload("avatar")
        assert 'type="file"' in html
        assert "x-data" in html
        assert "drop" in html.lower()

    def test_with_accept(self):
        from mangoflow.core.forms.widgets import render_file_upload

        html = render_file_upload("photo", accept="image/*")
        assert 'accept="image/*"' in html

    def test_multiple(self):
        from mangoflow.core.forms.widgets import render_file_upload

        html = render_file_upload("docs", multiple=True)
        assert "multiple" in html

    def test_template_tag(self):
        tpl = Template('{% file_upload "cover" accept="image/*" %}')
        html = tpl.render(Context({}))
        assert "image/*" in html


# ── Formsets ──


class TestFormsets:
    def test_basic_formset(self):
        from mangoflow.core.forms.formsets import render_formset

        html = render_formset(
            "items",
            fields=[
                {"name": "product", "type": "text", "required": True},
                {"name": "quantity", "type": "number"},
            ],
            extra=2,
        )

        assert "mango-formset" in html
        assert "items-TOTAL_FORMS" in html
        assert "items-INITIAL_FORMS" in html
        assert "addRow" in html
        assert "removeRow" in html

    def test_formset_max_num(self):
        from mangoflow.core.forms.formsets import render_formset

        html = render_formset(
            "limited",
            fields=[{"name": "x"}],
            max_num=5,
        )
        assert "limited-MAX_NUM_FORMS" in html
        assert "5" in html

    def test_formset_no_delete(self):
        from mangoflow.core.forms.formsets import render_formset

        html = render_formset(
            "fixed",
            fields=[{"name": "x"}],
            can_delete=False,
        )
        assert "removeRow" not in html or "Remove" not in html


# ── Wizards ──


class TestWizards:
    def test_basic_wizard(self):
        from mangoflow.core.forms.wizards import render_wizard

        html = render_wizard(
            "registration",
            action="auth.complete_registration",
            steps=[
                {"key": "account", "title": "Account", "fields": [
                    {"name": "email", "type": "email", "required": True},
                    {"name": "password", "type": "password", "required": True},
                ]},
                {"key": "profile", "title": "Profile", "fields": [
                    {"name": "name", "type": "text"},
                ]},
            ],
        )

        assert "mango-wizard" in html
        assert "Account" in html
        assert "Profile" in html
        assert "auth.complete_registration" in html
        assert "step === 0" in html
        assert "step === 1" in html

    def test_wizard_progress_indicators(self):
        from mangoflow.core.forms.wizards import render_wizard

        html = render_wizard(
            "test",
            action="test.submit",
            steps=[
                {"title": "Step 1", "fields": []},
                {"title": "Step 2", "fields": []},
                {"title": "Step 3", "fields": []},
            ],
        )

        assert html.count("mango-wizard-step-indicator") == 3
        assert "goToStep" in html

    def test_wizard_navigation(self):
        from mangoflow.core.forms.wizards import render_wizard

        html = render_wizard(
            "nav",
            action="test.submit",
            steps=[
                {"title": "A", "fields": []},
                {"title": "B", "fields": []},
            ],
        )

        # First step has Next but no Back
        assert "next()" in html
        assert "prev()" in html
        # Last step has Submit
        assert "Submit" in html

    def test_wizard_session_persistence(self):
        from mangoflow.core.forms.wizards import render_wizard

        html = render_wizard(
            "persisted",
            action="test.submit",
            steps=[{"title": "S1", "fields": [{"name": "x"}]}],
            persist_session=True,
        )

        assert "sessionStorage" in html
        assert "mango_wizard_persisted" in html

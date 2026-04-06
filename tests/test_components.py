"""Tests for the MangoFlow component system."""

from pathlib import Path

import pytest
from django.conf import settings
from django.test import RequestFactory, override_settings

from mangoflow.core.components.registry import ComponentRegistry, get_registry
from mangoflow.core.components.props import PropDef, parse_prop_defs_from_template, validate_props
from mangoflow.core.components.renderer import render_component
from mangoflow.core.components.scoped_css import scope_css


# ── Prop Parsing ──


class TestPropParsing:
    def test_parse_required_prop(self):
        source = "{% prop title required %}"
        props = parse_prop_defs_from_template(source)
        assert len(props) == 1
        assert props[0].name == "title"
        assert props[0].required is True

    def test_parse_default_prop(self):
        source = "{% prop subtitle default='' %}"
        props = parse_prop_defs_from_template(source)
        assert props[0].name == "subtitle"
        assert props[0].default == ""
        assert props[0].required is False

    def test_parse_choices_prop(self):
        source = "{% prop variant default='default' choices='default,primary,danger' %}"
        props = parse_prop_defs_from_template(source)
        assert props[0].choices == ["default", "primary", "danger"]
        assert props[0].default == "default"

    def test_parse_multiple_props(self):
        source = """
        {% prop title required %}
        {% prop subtitle default='None' %}
        {% prop variant default='default' choices='default,primary' %}
        """
        props = parse_prop_defs_from_template(source)
        assert len(props) == 3

    def test_parse_no_props(self):
        source = "<h1>Hello</h1>"
        props = parse_prop_defs_from_template(source)
        assert props == []


# ── Prop Validation ──


class TestPropValidation:
    def test_required_prop_present(self):
        prop_def = PropDef(name="title", required=True)
        result = prop_def.validate("Hello", "card")
        assert result == "Hello"

    def test_required_prop_missing(self):
        prop_def = PropDef(name="title", required=True)
        with pytest.raises(ValueError, match="Missing required prop"):
            prop_def.validate(None, "card")

    def test_default_prop(self):
        prop_def = PropDef(name="variant", default="default")
        result = prop_def.validate(None, "card")
        assert result == "default"

    def test_choices_valid(self):
        prop_def = PropDef(name="variant", choices=["a", "b", "c"])
        result = prop_def.validate("b", "card")
        assert result == "b"

    def test_choices_invalid(self):
        prop_def = PropDef(name="variant", choices=["a", "b", "c"])
        with pytest.raises(ValueError, match="Invalid value"):
            prop_def.validate("x", "card")

    def test_validate_props_dict(self):
        defs = [
            PropDef(name="title", required=True),
            PropDef(name="variant", default="default", choices=["default", "primary"]),
        ]
        result = validate_props(defs, {"title": "Hello"}, "card")
        assert result["title"] == "Hello"
        assert result["variant"] == "default"

    def test_extra_props_passed_through(self):
        defs = [PropDef(name="title", required=True)]
        result = validate_props(defs, {"title": "Hi", "extra": "value"}, "card")
        assert result["extra"] == "value"


# ── Component Registry ──


class TestRegistry:
    def test_scan_finds_components(self, tmp_path):
        comp_dir = tmp_path / "components"
        comp_dir.mkdir()
        (comp_dir / "button.html").write_text("<button>{{ label }}</button>")
        (comp_dir / "ui").mkdir()
        (comp_dir / "ui" / "card.html").write_text("<div>{{ title }}</div>")

        registry = ComponentRegistry()
        registry.scan(comp_dir)

        assert registry.get("button") is not None
        assert registry.get("ui/card") is not None

    def test_scan_ignores_underscored_files(self, tmp_path):
        comp_dir = tmp_path / "components"
        comp_dir.mkdir()
        (comp_dir / "_internal.html").write_text("hidden")
        (comp_dir / "visible.html").write_text("ok")

        registry = ComponentRegistry()
        registry.scan(comp_dir)

        assert registry.get("_internal") is None
        assert registry.get("visible") is not None

    def test_get_or_raise_not_found(self, tmp_path):
        comp_dir = tmp_path / "components"
        comp_dir.mkdir()
        (comp_dir / "button.html").write_text("<button/>")

        registry = ComponentRegistry()
        registry.scan(comp_dir)

        with pytest.raises(ValueError, match="not found"):
            registry.get_or_raise("nonexistent")

    def test_fuzzy_suggestion(self, tmp_path):
        comp_dir = tmp_path / "components"
        comp_dir.mkdir()
        (comp_dir / "button.html").write_text("<button/>")

        registry = ComponentRegistry()
        registry.scan(comp_dir)

        with pytest.raises(ValueError, match="Did you mean 'button'"):
            registry.get_or_raise("buton")

    def test_scan_empty_dir(self, tmp_path):
        comp_dir = tmp_path / "components"
        comp_dir.mkdir()

        registry = ComponentRegistry()
        registry.scan(comp_dir)

        assert registry.all() == {}


# ── Component Rendering ──


class TestRendering:
    @pytest.fixture
    def comp_dir(self, tmp_path):
        comp_dir = tmp_path / "components"
        comp_dir.mkdir()
        return comp_dir

    @pytest.fixture
    def rf(self):
        return RequestFactory()

    def test_basic_render(self, comp_dir, rf):
        (comp_dir / "greeting.html").write_text(
            "{% prop name required %}<h1>Hello {{ name }}</h1>"
        )

        new_templates = settings.TEMPLATES.copy()
        new_templates[0] = {**new_templates[0], "DIRS": [str(comp_dir)]}

        registry = ComponentRegistry()
        registry.scan(comp_dir)

        with override_settings(TEMPLATES=new_templates):
            # Manually patch the global registry
            from mangoflow.core.components import registry as reg_module
            old = reg_module._registry
            reg_module._registry = registry
            try:
                html = render_component("greeting", {"name": "World"}, request=rf.get("/"))
                assert "Hello World" in html
            finally:
                reg_module._registry = old

    def test_missing_required_prop_raises(self, comp_dir, rf):
        (comp_dir / "strict.html").write_text("{% prop title required %}{{ title }}")

        new_templates = settings.TEMPLATES.copy()
        new_templates[0] = {**new_templates[0], "DIRS": [str(comp_dir)]}

        registry = ComponentRegistry()
        registry.scan(comp_dir)

        with override_settings(TEMPLATES=new_templates):
            from mangoflow.core.components import registry as reg_module
            old = reg_module._registry
            reg_module._registry = registry
            try:
                with pytest.raises(ValueError, match="Missing required prop"):
                    render_component("strict", {}, request=rf.get("/"))
            finally:
                reg_module._registry = old

    def test_default_prop_applied(self, comp_dir, rf):
        (comp_dir / "card.html").write_text(
            "{% prop variant default='default' %}<div class='{{ variant }}'>card</div>"
        )

        new_templates = settings.TEMPLATES.copy()
        new_templates[0] = {**new_templates[0], "DIRS": [str(comp_dir)]}

        registry = ComponentRegistry()
        registry.scan(comp_dir)

        with override_settings(TEMPLATES=new_templates):
            from mangoflow.core.components import registry as reg_module
            old = reg_module._registry
            reg_module._registry = registry
            try:
                html = render_component("card", {}, request=rf.get("/"))
                assert "default" in html
            finally:
                reg_module._registry = old


# ── Scoped CSS ──


class TestScopedCSS:
    def test_basic_scoping(self):
        css = ".card { color: red; }"
        result = scope_css(css, "abc1")
        assert "[data-mango-abc1] .card" in result
        assert "color: red" in result

    def test_multiple_selectors(self):
        css = ".card, .box { color: red; }"
        result = scope_css(css, "abc1")
        assert "[data-mango-abc1] .card" in result
        assert "[data-mango-abc1] .box" in result

    def test_deep_selector_bypass(self):
        css = ":deep(.title) { color: blue; }"
        result = scope_css(css, "abc1")
        assert "[data-mango-abc1]" not in result
        assert ".title" in result

    def test_at_rule_passthrough(self):
        css = "@keyframes fade { from { opacity: 0; } to { opacity: 1; } }"
        result = scope_css(css, "abc1")
        assert "@keyframes" in result

    def test_hover_pseudo(self):
        css = ".card:hover { transform: translateY(-2px); }"
        result = scope_css(css, "abc1")
        assert "[data-mango-abc1] .card:hover" in result


# ── Template Tag Integration ──


class TestComponentTemplateTag:
    def test_component_tag_renders(self, tmp_path):
        """{% component 'name' %} should render the component."""
        comp_dir = tmp_path / "components"
        comp_dir.mkdir()
        (comp_dir / "badge.html").write_text(
            "{% prop label required %}<span class='badge'>{{ label }}</span>"
        )

        pages_dir = tmp_path / "pages"
        pages_dir.mkdir()
        (pages_dir / "test.html").write_text(
            "{% component 'badge' label='New' %}{% endcomponent %}"
        )

        new_templates = settings.TEMPLATES.copy()
        new_templates[0] = {**new_templates[0], "DIRS": [str(comp_dir), str(pages_dir)]}

        registry = ComponentRegistry()
        registry.scan(comp_dir)

        from mangoflow.core.components import registry as reg_module
        old = reg_module._registry
        reg_module._registry = registry

        try:
            from django.template.loader import render_to_string

            with override_settings(TEMPLATES=new_templates):
                html = render_to_string("test.html", {})
                assert "badge" in html
                assert "New" in html
        finally:
            reg_module._registry = old

    def test_slot_default_content(self, tmp_path):
        """{% slot %} should render default content or parent-provided content."""
        comp_dir = tmp_path / "components"
        comp_dir.mkdir()
        (comp_dir / "wrapper.html").write_text(
            "<div>{% slot %}Default content{% endslot %}</div>"
        )

        pages_dir = tmp_path / "pages"
        pages_dir.mkdir()

        # Test with content provided
        (pages_dir / "filled.html").write_text(
            "{% component 'wrapper' %}Custom content{% endcomponent %}"
        )

        # Test with no content (should use default)
        (pages_dir / "empty.html").write_text(
            "{% component 'wrapper' %}{% endcomponent %}"
        )

        new_templates = settings.TEMPLATES.copy()
        new_templates[0] = {**new_templates[0], "DIRS": [str(comp_dir), str(pages_dir)]}

        registry = ComponentRegistry()
        registry.scan(comp_dir)

        from mangoflow.core.components import registry as reg_module
        old = reg_module._registry
        reg_module._registry = registry

        try:
            from django.template.loader import render_to_string

            with override_settings(TEMPLATES=new_templates):
                filled = render_to_string("filled.html", {})
                assert "Custom content" in filled

                empty = render_to_string("empty.html", {})
                assert "Default content" in empty
        finally:
            reg_module._registry = old

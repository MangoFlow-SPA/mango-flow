"""Tests for the built-in accessible components (REMAINING_ITEMS #6).

a11y/modal, a11y/tabs, a11y/menu, a11y/combobox, a11y/toast — WAI-ARIA
markup is asserted server-side; keyboard behavior lives in /_mango/a11y.js.
"""


import pytest
from django.template import engines

from mangoflow.core.components.registry import (
    BUILTIN_COMPONENTS_DIR,
    ensure_components_scanned,
    get_registry,
)
from mangoflow.core.components.renderer import render_component


def render(source: str, **context) -> str:
    return engines["django"].from_string(source).render(context)


@pytest.fixture(autouse=True)
def fresh_registry():
    get_registry().clear()
    yield
    get_registry().clear()


# ── Discovery ──


class TestBuiltinDiscovery:
    def test_builtin_components_registered(self):
        ensure_components_scanned()
        names = set(get_registry().all())
        assert {"a11y/modal", "a11y/tabs", "a11y/menu", "a11y/combobox", "a11y/toast"} <= names

    def test_behaviors_file_not_registered_as_component(self):
        ensure_components_scanned()
        assert "a11y/_behaviors" not in get_registry().all()

    def test_project_component_overrides_builtin(self, tmp_path):
        registry = get_registry()
        registry.scan(BUILTIN_COMPONENTS_DIR)

        project_components = tmp_path / "components"
        (project_components / "a11y").mkdir(parents=True)
        (project_components / "a11y" / "modal.html").write_text(
            "<div>custom modal</div>", encoding="utf-8"
        )
        registry.scan(project_components)

        comp = registry.get("a11y/modal")
        assert comp is not None
        assert str(tmp_path) in str(comp.template_path)


# ── Modal ──


class TestModal:
    def test_dialog_aria(self):
        html = render(
            "{% component 'a11y/modal' id='confirm' title='Confirmer' %}"
            "<p>Sûr ?</p>{% endcomponent %}"
        )
        assert 'role="dialog"' in html
        assert 'aria-modal="true"' in html
        assert 'aria-labelledby="confirm-title"' in html
        assert 'id="confirm-title"' in html and "Confirmer" in html
        assert "<p>Sûr ?</p>" in html
        assert "hidden" in html  # closed by default
        assert 'aria-label="Close"' in html

    def test_close_label_prop(self):
        html = render("{% component 'a11y/modal' id='m' close_label='Fermer' %}{% endcomponent %}")
        assert 'aria-label="Fermer"' in html

    def test_behaviors_script_included(self):
        html = render("{% component 'a11y/modal' id='m' %}{% endcomponent %}")
        assert '/_mango/a11y.js' in html

    def test_missing_id_fails(self):
        with pytest.raises(ValueError, match="Missing required prop 'id'"):
            render_component("a11y/modal", {})


# ── Tabs ──


class TestTabs:
    def test_container_and_panels(self):
        html = render(
            "{% component 'a11y/tabs' id='settings' label='Réglages' %}"
            "<section data-tab-label='Général'>G</section>"
            "<section data-tab-label='Avancé'>A</section>"
            "{% endcomponent %}"
        )
        assert 'data-mango-tabs' in html
        assert 'id="settings"' in html
        assert 'data-tabs-label="Réglages"' in html
        assert html.count("data-tab-label=") == 2
        assert '/_mango/a11y.js' in html


# ── Menu ──


class TestMenu:
    def test_menu_button_aria(self):
        html = render(
            "{% component 'a11y/menu' id='actions' label='Actions' %}"
            "<button>Éditer</button><button>Supprimer</button>"
            "{% endcomponent %}"
        )
        assert 'aria-haspopup="true"' in html
        assert 'aria-expanded="false"' in html
        assert 'aria-controls="actions-list"' in html
        assert 'role="menu"' in html
        assert 'id="actions-list"' in html
        assert "hidden" in html  # closed by default

    def test_label_required(self):
        with pytest.raises(ValueError, match="Missing required prop 'label'"):
            render_component("a11y/menu", {"id": "m"})


# ── Combobox ──


class TestCombobox:
    def test_combobox_aria_1_2(self):
        html = render(
            "{% component 'a11y/combobox' id='country' label='Pays' name='country' %}"
            "<li role='option' data-value='fr'>France</li>"
            "<li role='option' data-value='sn'>Sénégal</li>"
            "{% endcomponent %}"
        )
        assert 'role="combobox"' in html
        assert 'aria-expanded="false"' in html
        assert 'aria-controls="country-listbox"' in html
        assert 'aria-autocomplete="list"' in html
        assert 'role="listbox"' in html
        assert 'for="country-input"' in html and "Pays" in html
        assert 'name="country"' in html
        assert html.count("role='option'") == 2


# ── Toast ──


class TestToast:
    def test_live_region(self):
        html = render("{% component 'a11y/toast' %}{% endcomponent %}")
        assert 'role="status"' in html
        assert 'aria-live="polite"' in html
        assert 'data-duration="4000"' in html
        assert "mango-toasts--bottom-right" in html

    def test_position_and_duration_props(self):
        html = render(
            "{% component 'a11y/toast' position='top-left' duration='0' %}{% endcomponent %}"
        )
        assert "mango-toasts--top-left" in html
        assert 'data-duration="0"' in html


# ── Behaviors endpoint + content ──


class TestBehaviors:
    def test_endpoint_serves_js(self, client, settings):
        settings.ROOT_URLCONF = "mangoflow.core._urls"
        response = client.get("/_mango/a11y.js")
        assert response.status_code == 200
        assert "javascript" in response["Content-Type"]
        assert b"__mangoA11y" in response.content
        assert "Cache-Control" in response

    def test_keyboard_patterns_implemented(self):
        js = (BUILTIN_COMPONENTS_DIR / "a11y" / "_behaviors.js").read_text(encoding="utf-8")
        # Modal: focus trap + escape
        assert "Escape" in js and "Tab" in js and "shiftKey" in js
        # Tabs: roving tabindex + arrows + Home/End
        assert "ArrowRight" in js and "ArrowLeft" in js
        assert '"Home"' in js and '"End"' in js
        assert "aria-selected" in js
        # Menu: type-ahead
        assert "menuitem" in js
        # Combobox: activedescendant
        assert "aria-activedescendant" in js
        # Toast API
        assert "MangoFlow.toast" in js and "mango:toast" in js

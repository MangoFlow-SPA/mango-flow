"""Template tags for MangoFlow forms.

{% form 'action_name' %}...{% endform %}
{% field 'name' type='text' %}
{% submit 'Label' loading='Loading...' %}
{% model_form 'app.Model' action='action_name' %}
"""

from __future__ import annotations

from django import template
from django.utils.safestring import mark_safe
from django.utils.html import escape

register = template.Library()


class FormNode(template.Node):
    """{% form 'action_name' method='post' %}...{% endform %}."""

    def __init__(self, action_name: str, kwargs: dict[str, str], nodelist: template.NodeList):
        self.action_name = action_name
        self.kwargs = kwargs
        self.nodelist = nodelist

    def render(self, context: template.Context) -> str:
        method = self.kwargs.get("method", "post")
        css_class = self.kwargs.get("class", "mango-form")

        # Render children
        inner = self.nodelist.render(context)

        # CSRF token
        from django.middleware.csrf import get_token

        request = context.get("request")
        csrf_token = get_token(request) if request else ""

        parts = [
            f'<form x-action="{escape(self.action_name)}" '
            f'method="{escape(method)}" class="{escape(css_class)}" '
            f'data-mango-form="{escape(self.action_name)}">',
            f'  <input type="hidden" name="csrfmiddlewaretoken" value="{csrf_token}">',
            inner,
            '</form>',
        ]

        return mark_safe("\n".join(parts))


class FieldNode(template.Node):
    """{% field 'name' type='text' label='...' required %}."""

    def __init__(self, kwargs: dict[str, str]):
        self.kwargs = kwargs

    def render(self, context: template.Context) -> str:
        from mangoflow.core.forms.fields import render_field

        # Resolve any template variables in kwargs
        resolved: dict = {}
        for key, val in self.kwargs.items():
            try:
                resolved[key] = template.Variable(val).resolve(context)
            except (template.VariableDoesNotExist, TypeError):
                resolved[key] = val

        # Handle 'required' as a boolean flag
        if "required" in resolved:
            val = resolved["required"]
            resolved["required"] = val not in ("False", "false", "0", False)

        # Extract known params and remap
        name = resolved.pop("name", "")
        # Map 'type' -> 'field_type' (template uses type=, Python uses field_type=)
        if "type" in resolved:
            resolved["field_type"] = resolved.pop("type")

        # Convert string numeric values
        for int_key in ("min_length", "max_length", "debounce"):
            if int_key in resolved:
                try:
                    resolved[int_key] = int(resolved[int_key])
                except (ValueError, TypeError):
                    pass

        html = render_field(name=name, **resolved)
        return mark_safe(html)


class SubmitNode(template.Node):
    """{% submit 'Label' loading='Loading...' %}."""

    def __init__(self, label: str, loading: str = ""):
        self.label = label
        self.loading = loading

    def render(self, context: template.Context) -> str:
        from mangoflow.core.forms.fields import render_submit

        html = render_submit(label=self.label, loading_text=self.loading)
        return mark_safe(html)


class ModelFormNode(template.Node):
    """{% model_form 'app.Model' action='action_name' exclude='field1,field2' %}."""

    def __init__(self, model_ref: str, kwargs: dict[str, str]):
        self.model_ref = model_ref
        self.kwargs = kwargs

    def render(self, context: template.Context) -> str:
        from mangoflow.core.forms.model_forms import generate_model_form_fields
        from django.middleware.csrf import get_token

        action_name = self.kwargs.get("action", "")
        exclude_str = self.kwargs.get("exclude", "")
        exclude = [f.strip() for f in exclude_str.split(",") if f.strip()] if exclude_str else []

        request = context.get("request")
        csrf_token = get_token(request) if request else ""

        try:
            fields_html = generate_model_form_fields(self.model_ref, exclude=exclude)
        except Exception as e:
            from django.conf import settings

            if settings.DEBUG:
                return f"<!-- model_form error: {e} -->"
            return ""

        parts = [
            f'<form x-action="{escape(action_name)}" '
            f'method="post" class="mango-form" '
            f'data-mango-form="{escape(action_name)}">',
            f'  <input type="hidden" name="csrfmiddlewaretoken" value="{csrf_token}">',
            fields_html,
            f'  <button type="submit" class="mango-submit">Save</button>',
            '</form>',
        ]

        return mark_safe("\n".join(parts))


# ── Tag parsers ──


def _smart_split(text: str) -> list[str]:
    """Split tag content respecting quoted strings."""
    tokens: list[str] = []
    current: list[str] = []
    in_quote: str | None = None

    for char in text:
        if char in ('"', "'") and in_quote is None:
            in_quote = char
            current.append(char)
        elif char == in_quote:
            in_quote = None
            current.append(char)
        elif char == " " and in_quote is None:
            if current:
                tokens.append("".join(current))
                current = []
        else:
            current.append(char)

    if current:
        tokens.append("".join(current))

    return tokens


@register.tag("form")
def do_form(parser: template.base.Parser, token: template.base.Token) -> FormNode:
    """Parse {% form 'action_name' %}...{% endform %}."""
    parts = _smart_split(token.contents)
    if len(parts) < 2:
        raise template.TemplateSyntaxError("{% form %} requires an action name.")

    action_name = parts[1].strip("'\"")
    kwargs: dict[str, str] = {}
    for part in parts[2:]:
        if "=" in part:
            key, val = part.split("=", 1)
            kwargs[key.strip()] = val.strip("'\"")

    nodelist = parser.parse(("endform",))
    parser.delete_first_token()

    return FormNode(action_name, kwargs, nodelist)


@register.tag("field")
def do_field(parser: template.base.Parser, token: template.base.Token) -> FieldNode:
    """Parse {% field 'name' type='text' label='...' required %}."""
    parts = _smart_split(token.contents)
    kwargs: dict[str, str] = {}

    if len(parts) >= 2:
        # First arg is the field name
        kwargs["name"] = parts[1].strip("'\"")

    for part in parts[2:]:
        if "=" in part:
            key, val = part.split("=", 1)
            kwargs[key.strip()] = val.strip("'\"")
        else:
            # Boolean flag (e.g., 'required')
            kwargs[part.strip()] = "True"

    return FieldNode(kwargs)


@register.tag("submit")
def do_submit(parser: template.base.Parser, token: template.base.Token) -> SubmitNode:
    """Parse {% submit 'Label' loading='Loading...' %}."""
    parts = _smart_split(token.contents)
    label = parts[1].strip("'\"") if len(parts) > 1 else "Submit"
    loading = ""

    for part in parts[2:]:
        if part.startswith("loading="):
            loading = part.split("=", 1)[1].strip("'\"")

    return SubmitNode(label, loading)


@register.tag("model_form")
def do_model_form(parser: template.base.Parser, token: template.base.Token) -> ModelFormNode:
    """Parse {% model_form 'app.Model' action='action_name' %}."""
    parts = _smart_split(token.contents)
    if len(parts) < 2:
        raise template.TemplateSyntaxError("{% model_form %} requires a model reference.")

    model_ref = parts[1].strip("'\"")
    kwargs: dict[str, str] = {}
    for part in parts[2:]:
        if "=" in part:
            key, val = part.split("=", 1)
            kwargs[key.strip()] = val.strip("'\"")

    return ModelFormNode(model_ref, kwargs)


# ── Widget tags ──


@register.simple_tag
def date_picker(name: str, value: str = "", min_value: str = "", max_value: str = ""):
    """{% date_picker 'birthdate' min_value='2000-01-01' %}"""
    from mangoflow.core.forms.widgets import render_date_picker

    return mark_safe(render_date_picker(name, value, min_value, max_value))


@register.simple_tag
def color_picker(name: str, value: str = "#000000"):
    """{% color_picker 'theme_color' value='#e94560' %}"""
    from mangoflow.core.forms.widgets import render_color_picker

    return mark_safe(render_color_picker(name, value))


@register.simple_tag
def tags_input(name: str, value: str = "", suggestions: str = ""):
    """{% tags_input 'tags' suggestions='python,django,react' %}"""
    from mangoflow.core.forms.widgets import render_tags_input

    initial = [t.strip() for t in value.split(",") if t.strip()] if value else []
    sugg = [s.strip() for s in suggestions.split(",") if s.strip()] if suggestions else []
    return mark_safe(render_tags_input(name, initial, sugg))


@register.simple_tag
def autocomplete(name: str, source_url: str, value: str = "", placeholder: str = "Start typing..."):
    """{% autocomplete 'user' source_url='/api/search/users' %}"""
    from mangoflow.core.forms.widgets import render_autocomplete

    return mark_safe(render_autocomplete(name, value, source_url, placeholder))


@register.simple_tag
def file_upload(name: str, accept: str = "", multiple: bool = False, max_size: str = "10MB"):
    """{% file_upload 'cover' accept='image/*' max_size='5MB' %}"""
    from mangoflow.core.forms.widgets import render_file_upload

    return mark_safe(render_file_upload(name, accept, multiple, max_size))

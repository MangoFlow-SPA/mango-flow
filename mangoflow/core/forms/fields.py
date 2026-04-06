"""Form field rendering for MangoFlow.

Each field type generates appropriate HTML with labels, validation
attributes, and error containers.
"""

from __future__ import annotations

from typing import Any

from django.utils.html import escape


# Field type -> HTML input type mapping
_INPUT_TYPES = {
    "text": "text",
    "email": "email",
    "password": "password",
    "number": "number",
    "tel": "tel",
    "url": "url",
    "date": "date",
    "time": "time",
    "datetime": "datetime-local",
    "color": "color",
    "file": "file",
    "image": "file",
    "hidden": "hidden",
    "search": "search",
}


def render_field(
    name: str,
    field_type: str = "text",
    label: str = "",
    placeholder: str = "",
    required: bool = False,
    min_length: int | None = None,
    max_length: int | None = None,
    min_value: str = "",
    max_value: str = "",
    pattern: str = "",
    choices: list[tuple[str, str]] | None = None,
    match: str = "",
    validate_async: str = "",
    debounce: int = 500,
    value: Any = "",
    help_text: str = "",
    **extra_attrs: str,
) -> str:
    """Render a complete form field group (label + input + error container).

    Returns HTML string.
    """
    input_type = _INPUT_TYPES.get(field_type, "text")
    field_id = f"field-{name}"

    # Auto-generate label from name if not provided
    if not label:
        label = name.replace("_", " ").title()

    parts: list[str] = []

    # Field wrapper
    parts.append(f'<div class="mango-field" data-field="{escape(name)}">')

    # Label
    if field_type != "hidden":
        req_mark = ' <span aria-hidden="true">*</span>' if required else ""
        parts.append(
            f'  <label for="{field_id}">{escape(label)}{req_mark}</label>'
        )

    # Input element
    if field_type == "textarea":
        attrs = _build_attrs(
            name=name, id=field_id, placeholder=placeholder,
            required=required, minlength=min_length, maxlength=max_length,
            **extra_attrs,
        )
        parts.append(f'  <textarea {attrs}>{escape(str(value))}</textarea>')

    elif field_type == "select" and choices:
        attrs = _build_attrs(
            name=name, id=field_id, required=required, **extra_attrs,
        )
        parts.append(f'  <select {attrs}>')
        if placeholder:
            parts.append(f'    <option value="">{escape(placeholder)}</option>')
        for val, display in choices:
            selected = ' selected' if str(val) == str(value) else ''
            parts.append(f'    <option value="{escape(val)}"{selected}>{escape(display)}</option>')
        parts.append('  </select>')

    elif field_type == "checkbox":
        checked = ' checked' if value else ''
        attrs = _build_attrs(
            name=name, id=field_id, type="checkbox", **extra_attrs,
        )
        parts.append(f'  <input {attrs}{checked}>')

    else:
        attrs = _build_attrs(
            name=name, id=field_id, type=input_type,
            placeholder=placeholder, required=required,
            minlength=min_length, maxlength=max_length,
            min=min_value or None, max=max_value or None,
            pattern=pattern or None, value=value if value else None,
            **extra_attrs,
        )
        parts.append(f'  <input {attrs}>')

    # Match validation (e.g., password confirmation)
    if match:
        parts.append(
            f'  <input type="hidden" data-mango-match="{escape(match)}" '
            f'data-mango-field="{escape(name)}">'
        )

    # Async validation
    if validate_async:
        parts.append(
            f'  <input type="hidden" data-mango-validate-async="{escape(validate_async)}" '
            f'data-mango-debounce="{debounce}" data-mango-field="{escape(name)}">'
        )

    # Help text
    if help_text:
        parts.append(f'  <small class="mango-help">{escape(help_text)}</small>')

    # Error container
    parts.append(
        f'  <div class="mango-field-error" data-error-for="{escape(name)}" '
        f'aria-live="polite" role="alert"></div>'
    )

    # ARIA attributes
    parts.append('</div>')

    return "\n".join(parts)


def render_submit(
    label: str = "Submit",
    loading_text: str = "",
) -> str:
    """Render a submit button with loading state support."""
    attrs = f'type="submit"'
    if loading_text:
        attrs += f' x-loading="{escape(loading_text)}"'

    return (
        f'<button {attrs} class="mango-submit">'
        f'{escape(label)}'
        f'</button>'
    )


def _build_attrs(**kwargs: Any) -> str:
    """Build HTML attribute string from keyword arguments."""
    parts: list[str] = []
    for key, value in kwargs.items():
        if value is None or value == "":
            continue
        if value is True:
            parts.append(key.replace("_", ""))
        elif value is not False:
            attr_name = key.replace("_", "")
            # Handle special names
            if key == "min_length":
                attr_name = "minlength"
            elif key == "max_length":
                attr_name = "maxlength"
            elif key == "min_value":
                attr_name = "min"
            elif key == "max_value":
                attr_name = "max"
            parts.append(f'{attr_name}="{escape(str(value))}"')

    return " ".join(parts)

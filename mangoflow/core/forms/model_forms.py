"""Auto-generate form fields from Django model definitions.

{% model_form 'app.Model' action='action_name' %} introspects the model
and generates form fields automatically.
"""

from __future__ import annotations

from typing import Any

from django.apps import apps
from django.db import models

from mangoflow.core.forms.fields import render_field


# Django field -> MangoFlow field type mapping
_FIELD_TYPE_MAP = {
    models.CharField: "text",
    models.TextField: "textarea",
    models.EmailField: "email",
    models.URLField: "url",
    models.IntegerField: "number",
    models.FloatField: "number",
    models.DecimalField: "number",
    models.BooleanField: "checkbox",
    models.DateField: "date",
    models.DateTimeField: "datetime",
    models.TimeField: "time",
    models.SlugField: "text",
    models.FileField: "file",
    models.ImageField: "image",
}

# Fields to always exclude
_AUTO_EXCLUDE = {"id", "pk", "created_at", "updated_at", "date_joined", "last_login"}


def generate_model_form_fields(
    model_ref: str,
    exclude: list[str] | None = None,
    fields: list[str] | None = None,
) -> str:
    """Generate HTML form fields from a Django model.

    Args:
        model_ref: 'app_label.ModelName'
        exclude: Field names to exclude
        fields: Field names to include (if specified, only these are shown)

    Returns:
        HTML string of all form fields.
    """
    parts = model_ref.split(".")
    if len(parts) != 2:
        raise ValueError(f"Invalid model reference '{model_ref}'. Expected 'app.Model'.")

    model = apps.get_model(parts[0], parts[1])
    exclude_set = set(exclude or []) | _AUTO_EXCLUDE

    html_parts: list[str] = []

    for field in model._meta.get_fields():
        # Skip relations and auto fields
        if isinstance(field, (models.ManyToManyField, models.ManyToOneRel, models.ManyToManyRel)):
            continue
        if not hasattr(field, "name"):
            continue

        name = field.name

        # Apply include/exclude filters
        if fields and name not in fields:
            continue
        if name in exclude_set:
            continue

        # Skip auto-generated fields
        if getattr(field, "primary_key", False) and name == "id":
            continue
        if getattr(field, "auto_now", False) or getattr(field, "auto_now_add", False):
            continue

        # Map to MangoFlow field type
        field_type = "text"
        for django_cls, mango_type in _FIELD_TYPE_MAP.items():
            if isinstance(field, django_cls):
                field_type = mango_type
                break

        # Build field kwargs
        kwargs: dict[str, Any] = {
            "name": name,
            "field_type": field_type,
            "label": getattr(field, "verbose_name", name).title(),
            "required": not getattr(field, "blank", True),
        }

        max_length = getattr(field, "max_length", None)
        if max_length:
            kwargs["max_length"] = max_length

        # Choices
        choices = getattr(field, "choices", None)
        if choices:
            kwargs["field_type"] = "select"
            kwargs["choices"] = [(str(c[0]), str(c[1])) for c in choices]

        # Help text
        help_text = getattr(field, "help_text", "")
        if help_text:
            kwargs["help_text"] = str(help_text)

        html_parts.append(render_field(**kwargs))

    return "\n".join(html_parts)

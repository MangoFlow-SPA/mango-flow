"""Execute QueryNode and FetchNode objects against the Django ORM.

Transforms parsed AST nodes into actual ORM queries and returns results.
"""

from __future__ import annotations

import importlib
from typing import Any

from django.apps import apps
from django.http import Http404, HttpRequest

from mangoflow.core.compiler.query_node import QueryNode, FetchNode
from mangoflow.core.compiler.expression import (
    FilterCondition,
    FilterValue,
    ValueType,
)
from mangoflow.core.compiler.security import check_query_security


def execute_query_node(
    node: QueryNode,
    request: HttpRequest | None,
    url_params: dict[str, Any],
    template_context: dict[str, Any],
) -> Any:
    """Execute a QueryNode and return the result (queryset or single object)."""
    # Security check
    check_query_security(node)

    # Resolve model
    model = _resolve_model(node.model_ref)
    qs = model.objects.all()

    # Apply filters
    if node.filters:
        filter_kwargs = _resolve_filter_kwargs(node.filters, request, url_params, template_context)
        qs = qs.filter(**filter_kwargs)

    # Apply annotations
    if node.annotations:
        annotate_kwargs = _resolve_annotations(node.annotations)
        qs = qs.annotate(**annotate_kwargs)

    # Apply ordering
    if node.ordering:
        order_args = [o.orm_value for o in node.ordering]
        qs = qs.order_by(*order_args)

    # Apply select_related / prefetch_related
    if node.select_related:
        qs = qs.select_related(*node.select_related)
    if node.prefetch_related:
        qs = qs.prefetch_related(*node.prefetch_related)

    # Single object fetch (get=)
    if node.is_get:
        get_kwargs = _resolve_filter_kwargs(node.get_filters, request, url_params, template_context)
        try:
            return qs.get(**get_kwargs)
        except model.DoesNotExist:
            raise Http404(f"{model.__name__} matching query does not exist.")

    # Apply limit
    if node.limit is not None:
        qs = qs[:node.limit]

    return qs


def execute_fetch_node(
    node: FetchNode,
    request: HttpRequest | None,
) -> Any:
    """Execute a FetchNode by calling the referenced action/function."""
    fn = _resolve_function(node.action_ref)
    if request is not None:
        return fn(request)
    return fn()


def _resolve_model(model_ref: str) -> Any:
    """Resolve a model reference like 'blog.Post' to the Django model class."""
    parts = model_ref.split(".")
    if len(parts) != 2:
        raise ValueError(
            f"Invalid model reference '{model_ref}'. Expected 'app_label.ModelName'."
        )

    app_label, model_name = parts
    try:
        return apps.get_model(app_label, model_name)
    except LookupError:
        raise ValueError(
            f"Model '{model_ref}' not found. Make sure it's defined in your models/ directory "
            f"and that migrations have been created."
        )


def _resolve_function(action_ref: str) -> Any:
    """Resolve a function reference like 'dashboard.get_stats'."""
    parts = action_ref.rsplit(".", 1)
    if len(parts) != 2:
        raise ValueError(
            f"Invalid function reference '{action_ref}'. Expected 'module.function_name'."
        )

    module_path, func_name = parts

    # Try importing from actions/ directory first
    for prefix in ["actions.", ""]:
        try:
            module = importlib.import_module(f"{prefix}{module_path}")
            fn = getattr(module, func_name, None)
            if fn is not None and callable(fn):
                return fn
        except ImportError:
            continue

    raise ValueError(
        f"Function '{action_ref}' not found. "
        f"Make sure it's defined in actions/{module_path}.py"
    )


def _resolve_filter_kwargs(
    conditions: list[FilterCondition],
    request: HttpRequest | None,
    url_params: dict[str, Any],
    template_context: dict[str, Any],
) -> dict[str, Any]:
    """Resolve filter conditions into Django ORM keyword arguments."""
    kwargs: dict[str, Any] = {}

    for condition in conditions:
        value = _resolve_value(condition.value, request, url_params, template_context)
        kwargs[condition.orm_key] = value

    return kwargs


def _resolve_value(
    value: FilterValue,
    request: HttpRequest | None,
    url_params: dict[str, Any],
    template_context: dict[str, Any],
) -> Any:
    """Resolve a FilterValue to its actual Python value."""
    if value.type == ValueType.LITERAL:
        return value.python_literal

    if value.type == ValueType.URL_REF:
        path = value.resolved_path
        if path not in url_params:
            raise ValueError(
                f"URL parameter '{path}' not found. "
                f"Available: {', '.join(url_params.keys()) or 'none'}"
            )
        return url_params[path]

    if value.type == ValueType.REQUEST_REF:
        if request is None:
            raise ValueError("Cannot resolve request.* without an active request.")
        return _resolve_dotted_path(request, value.resolved_path)

    if value.type == ValueType.CONTEXT_REF:
        path = value.resolved_path
        if path in template_context:
            return template_context[path]
        raise ValueError(
            f"Context variable '{path}' not found. "
            f"Make sure it's defined by a previous {{% query %}} or view context."
        )

    return value.raw


def _resolve_dotted_path(obj: Any, path: str) -> Any:
    """Resolve a dotted path like 'user.id' on an object."""
    for attr in path.split("."):
        obj = getattr(obj, attr, None)
        if obj is None:
            return None
    return obj


def _resolve_annotations(annotations: list) -> dict[str, Any]:
    """Resolve annotation specs into Django ORM annotation kwargs."""
    from django.db.models import Count, Sum, Avg, Min, Max, F

    func_map = {
        "Count": Count,
        "Sum": Sum,
        "Avg": Avg,
        "Min": Min,
        "Max": Max,
        "F": F,
    }

    kwargs: dict[str, Any] = {}
    for ann in annotations:
        func_cls = func_map.get(ann.func)
        if func_cls is None:
            raise ValueError(
                f"Unknown annotation function '{ann.func}'. "
                f"Supported: {', '.join(func_map.keys())}"
            )
        kwargs[ann.name] = func_cls(ann.field)

    return kwargs

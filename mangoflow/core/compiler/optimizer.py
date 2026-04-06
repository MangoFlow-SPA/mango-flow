"""Automatic select_related / prefetch_related detection.

Performs static analysis on templates to detect relation access patterns
and inject the appropriate select_related/prefetch_related calls.

Detection levels:
  L1 — Direct access: {{ post.author.name }} -> select_related('author')
  L2 — Loop access: {% for post in posts %}{{ post.author }}{% endfor %}
       -> select_related('author') on the posts queryset

Approach:
  1. Read the template source
  2. Find all {{ var.field.subfield }} expressions
  3. For each {% query %} variable, check which relations are accessed
  4. Cross-reference with the Django model to determine FK vs M2M
  5. Inject select_related (FK/OneToOne) or prefetch_related (M2M/reverse)
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from mangoflow.core.compiler.query_node import QueryNode


@dataclass
class RelationSuggestion:
    """A suggested select_related or prefetch_related optimization."""
    query_variable: str  # The {% query %} variable name
    relation: str  # The relation path (e.g., "author", "author__profile")
    relation_type: str  # "select_related" or "prefetch_related"
    source: str  # Where the access was detected (e.g., "post.author.name")
    level: str  # "L1" or "L2"


# Regex to find {{ var.field... }} template variable access
_VAR_ACCESS_RE = re.compile(
    r"\{\{\s*"
    r"([a-zA-Z_]\w*(?:\.[a-zA-Z_]\w*)+)"  # dotted access like post.author.name
    r"(?:\s*\|[^}]*)?"  # optional filter
    r"\s*\}\}"
)

# Regex to find {% for item in collection %} loops
_FOR_LOOP_RE = re.compile(
    r"\{%\s*for\s+(\w+)\s+in\s+(\w+(?:\.\w+)*)\s*%\}"
)

# Regex to find {% if var.field %} conditions
_IF_ACCESS_RE = re.compile(
    r"\{%\s*if\s+.*?"
    r"([a-zA-Z_]\w*(?:\.[a-zA-Z_]\w*)+)"
    r".*?\s*%\}"
)


def analyze_template_relations(
    template_source: str,
    query_variables: dict[str, QueryNode],
) -> list[RelationSuggestion]:
    """Analyze a template and return relation optimization suggestions.

    Args:
        template_source: The raw template HTML source
        query_variables: Dict of variable_name -> QueryNode for {% query %} tags

    Returns:
        List of RelationSuggestion objects
    """
    suggestions: list[RelationSuggestion] = []

    # Build loop variable mappings: loop_var -> collection_var
    loop_mappings = _find_loop_mappings(template_source)

    # Find all dotted variable accesses
    all_accesses = _find_all_accesses(template_source)

    for access_path in all_accesses:
        parts = access_path.split(".")
        if len(parts) < 2:
            continue

        root_var = parts[0]
        relation_chain = parts[1:-1]  # Everything between root and final field

        if not relation_chain:
            continue

        # L1: Direct access — root_var is a {% query %} variable
        if root_var in query_variables:
            node = query_variables[root_var]
            if not node.is_get and not relation_chain:
                continue
            relation_path = "__".join(relation_chain)
            suggestions.append(RelationSuggestion(
                query_variable=root_var,
                relation=relation_path,
                relation_type="select_related",  # Default; refined by model inspection
                source=access_path,
                level="L1",
            ))

        # L2: Loop access — root_var is a loop variable iterating over a query
        elif root_var in loop_mappings:
            collection_var = loop_mappings[root_var]
            # The collection might be a dotted path like "post.comments.all"
            base_collection = collection_var.split(".")[0]

            if base_collection in query_variables:
                relation_path = "__".join(relation_chain)
                suggestions.append(RelationSuggestion(
                    query_variable=base_collection,
                    relation=relation_path,
                    relation_type="select_related",
                    source=f"{root_var}.{'.'.join(parts[1:])} (in loop over {collection_var})",
                    level="L2",
                ))

    # Deduplicate
    seen: set[tuple[str, str]] = set()
    unique: list[RelationSuggestion] = []
    for s in suggestions:
        key = (s.query_variable, s.relation)
        if key not in seen:
            seen.add(key)
            unique.append(s)

    return unique


def apply_optimizations(
    node: QueryNode,
    suggestions: list[RelationSuggestion],
) -> None:
    """Apply relation suggestions to a QueryNode. Mutates in place.

    Only applies if auto_relations is True and the relation isn't already specified.
    """
    if not node.auto_relations:
        return

    existing_sr = set(node.select_related)
    existing_pr = set(node.prefetch_related)

    for suggestion in suggestions:
        if suggestion.query_variable != node.variable:
            continue

        rel = suggestion.relation
        if suggestion.relation_type == "select_related" and rel not in existing_sr:
            node.select_related.append(rel)
            existing_sr.add(rel)
        elif suggestion.relation_type == "prefetch_related" and rel not in existing_pr:
            node.prefetch_related.append(rel)
            existing_pr.add(rel)


def refine_relation_types(
    suggestions: list[RelationSuggestion],
    model_class: Any,
) -> None:
    """Refine relation_type by inspecting the actual Django model.

    FK/OneToOne -> select_related
    M2M/reverse FK -> prefetch_related
    """
    if model_class is None:
        return

    for suggestion in suggestions:
        first_relation = suggestion.relation.split("__")[0]
        try:
            field = model_class._meta.get_field(first_relation)
            if field.many_to_many or field.one_to_many:
                suggestion.relation_type = "prefetch_related"
            else:
                suggestion.relation_type = "select_related"
        except Exception:
            # Field not found or not a relation — keep default
            pass


def _find_loop_mappings(source: str) -> dict[str, str]:
    """Find {% for item in collection %} and return {item: collection}."""
    mappings: dict[str, str] = {}
    for match in _FOR_LOOP_RE.finditer(source):
        loop_var = match.group(1)
        collection = match.group(2)
        mappings[loop_var] = collection
    return mappings


def _find_all_accesses(source: str) -> list[str]:
    """Find all dotted variable accesses in {{ }} and {% if %}."""
    accesses: list[str] = []

    for match in _VAR_ACCESS_RE.finditer(source):
        accesses.append(match.group(1))

    for match in _IF_ACCESS_RE.finditer(source):
        accesses.append(match.group(1))

    return accesses

"""TypeScript type generation for actions, stores, and components.

Generates static/js/mangoflow.d.ts with typed declarations matching
the project's actions/stores/components — enables IDE autocomplete
for developers writing custom JS.
"""

from __future__ import annotations

import inspect
from pathlib import Path
from typing import Any, Literal, Union, get_args, get_origin


_PY_TO_TS = {
    str: "string",
    int: "number",
    float: "number",
    bool: "boolean",
    list: "any[]",
    dict: "Record<string, any>",
    type(None): "null",
}


def python_type_to_ts(t: Any) -> str:
    """Convert a Python type hint to a TypeScript type string."""
    if t in _PY_TO_TS:
        return _PY_TO_TS[t]

    origin = get_origin(t)

    if origin is Literal:
        args = get_args(t)
        return " | ".join(repr(a) if isinstance(a, str) else str(a) for a in args)

    if origin is Union:
        args = get_args(t)
        return " | ".join(python_type_to_ts(a) for a in args)

    if origin is list:
        args = get_args(t)
        if args:
            return f"{python_type_to_ts(args[0])}[]"
        return "any[]"

    if origin is dict:
        return "Record<string, any>"

    return "any"


def generate_action_types() -> str:
    """Generate TypeScript declarations for all registered actions."""
    from mangoflow.core.actions.registry import ensure_actions_scanned, get_action_registry

    try:
        ensure_actions_scanned()
    except Exception:
        pass

    registry = get_action_registry()
    actions = registry.all()

    if not actions:
        return "// No actions registered\n"

    # Group by module
    by_module: dict[str, list[tuple[str, Any]]] = {}
    for full_name, fn in actions.items():
        parts = full_name.split(".")
        if len(parts) >= 2:
            module = ".".join(parts[:-1])
            func = parts[-1]
        else:
            module = "actions"
            func = parts[0]
        by_module.setdefault(module, []).append((func, fn))

    lines: list[str] = ["declare namespace MangoFlow.Actions {"]

    for module, funcs in sorted(by_module.items()):
        ns_name = module.replace(".", "_")
        lines.append(f"  namespace {ns_name} {{")

        for func_name, fn in funcs:
            params_ts = _get_params_ts(fn)
            lines.append(
                f"    function {func_name}(params: {params_ts}): Promise<any>;"
            )

        lines.append("  }")

    lines.append("}")
    return "\n".join(lines)


def generate_store_types() -> str:
    """Generate TypeScript declarations for stores."""
    from mangoflow.core.stores.registry import ensure_stores_scanned, get_store_registry

    try:
        ensure_stores_scanned()
    except Exception:
        pass

    registry = get_store_registry()
    stores = registry.all()

    if not stores:
        return "// No stores registered\n"

    lines: list[str] = ["declare namespace MangoFlow.Stores {"]

    for name, meta in sorted(stores.items()):
        interface_name = "".join(p.title() for p in name.split("_")) + "Store"
        lines.append(f"  interface {interface_name} {{")

        for field_name, default in meta.state_fields.items():
            ts_type = type(default).__name__ if default is not None else "any"
            ts_type_map = {"str": "string", "int": "number", "float": "number", "bool": "boolean", "list": "any[]", "dict": "Record<string, any>"}
            ts_type = ts_type_map.get(ts_type, ts_type)
            lines.append(f"    {field_name}: {ts_type};")

        for computed in meta.computeds:
            lines.append(f"    readonly {computed.property_name}: any;  // computed.{computed.op}")

        for mutation in meta.mutations:
            lines.append(f"    {mutation.method_name}(value?: any): void;  // mutations.{mutation.op}")

        lines.append("  }")

    lines.append("}")
    return "\n".join(lines)


def generate_component_types() -> str:
    """Generate TypeScript declarations for components."""
    from mangoflow.core.components.registry import ensure_components_scanned, get_registry

    try:
        ensure_components_scanned()
    except Exception:
        pass

    registry = get_registry()
    components = registry.all()

    if not components:
        return "// No components registered\n"

    lines: list[str] = ["declare namespace MangoFlow.Components {"]

    for name, comp_def in sorted(components.items()):
        comp_def.ensure_props_parsed()
        interface_name = "".join(p.title() for p in name.replace("/", "_").split("_"))
        lines.append(f"  interface {interface_name} {{")

        for prop in comp_def.props:
            optional = "" if prop.required else "?"
            ts_type = "string"
            if prop.choices:
                ts_type = " | ".join(repr(c) for c in prop.choices)
            lines.append(f"    {prop.name}{optional}: {ts_type};")

        lines.append("  }")

    lines.append("}")
    return "\n".join(lines)


def generate_all_types(output_path: Path) -> None:
    """Generate all TypeScript declarations to a single file."""
    parts = [
        "// Generated by mango generate types — do not edit",
        "// Run `mango generate types` after changing actions/stores/components",
        "",
        generate_action_types(),
        "",
        generate_store_types(),
        "",
        generate_component_types(),
    ]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(parts), encoding="utf-8")


def _get_params_ts(fn: Any) -> str:
    """Build the TypeScript params object type for an action function."""
    try:
        from typing import get_type_hints
        hints = get_type_hints(fn)
        sig = inspect.signature(fn)
    except Exception:
        return "Record<string, any>"

    fields: list[str] = []
    for name, param in sig.parameters.items():
        if name == "request":
            continue
        ts_type = python_type_to_ts(hints.get(name, str))
        optional = "?" if param.default is not inspect.Parameter.empty else ""
        fields.append(f"{name}{optional}: {ts_type}")

    if not fields:
        return "Record<string, never>"
    return "{ " + "; ".join(fields) + " }"

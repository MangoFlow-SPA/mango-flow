"""Built-in MangoFlow template tags.

These tags are registered as builtins — no {% load %} required.
"""

from pathlib import Path

from django import template
from django.conf import settings
from django.utils.safestring import mark_safe

register = template.Library()

# Path to the built runtime files
_RUNTIME_DIR = Path(__file__).parent.parent / "runtime" / "dist"


@register.filter(name="lazy_img")
def lazy_img(html: str) -> str:
    """Add loading="lazy" to all <img> tags missing it.

    Usage: {{ html_content|lazy_img }}
    """
    import re

    def add_lazy(match: re.Match) -> str:
        tag = match.group(0)
        if "loading=" in tag:
            return tag
        return tag.replace("<img", '<img loading="lazy"', 1)

    return mark_safe(re.sub(r"<img\b[^>]*>", add_lazy, html))


@register.simple_tag
def framework_head():
    """Inject CSS and meta tags for the MangoFlow runtime into <head>."""
    # Future: inject Vite CSS, preload hints, meta tags
    return mark_safe("")


@register.simple_tag(takes_context=True)
def framework_scripts(context):
    """Inject the MangoFlow runtime JavaScript before </body>.

    In development: serves the full runtime with source maps.
    In production: serves the minified IIFE bundle.
    """
    debug = getattr(settings, "DEBUG", False)
    config = getattr(settings, "MANGOFLOW_CONFIG", None)

    # Build the runtime config JSON for the page
    runtime_config = {
        "prefetch": getattr(config, "build", None) and config.build.prefetch or "viewport",
        "debug": debug,
        "spaEnabled": True,
    }

    import json

    config_json = json.dumps(runtime_config)

    # Choose the right bundle
    if debug:
        # In dev mode, serve the ESM bundle with source maps
        bundle_path = _RUNTIME_DIR / "mangoflow.esm.js"
        script_type = 'type="module"'
    else:
        # In production, serve the minified IIFE bundle
        bundle_path = _RUNTIME_DIR / "mangoflow.min.js"
        script_type = ""

    # Read the bundle content and inline it (simplest approach for now)
    # In Step 8 (Vite integration), this will serve from static files instead
    try:
        bundle_content = bundle_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        if debug:
            return mark_safe(
                "<!-- MangoFlow runtime not built. Run: cd mangoflow/runtime && npm run build -->"
            )
        return mark_safe("")

    parts = [
        f'<script data-mangoflow-config type="application/json">{config_json}</script>',
    ]

    # Inject store definitions and initial state
    try:
        from mangoflow.core.stores.registry import ensure_stores_scanned, get_store_registry
        from mangoflow.core.stores.serializer import serialize_all_stores, serialize_store_state

        ensure_stores_scanned()
        registry = get_store_registry()
        all_metas = registry.all()

        if all_metas:
            store_defs_json = json.dumps(serialize_all_stores(all_metas))
            store_state_json = json.dumps(serialize_store_state(all_metas))
            parts.append(
                f'<script data-mango-store-defs type="application/json">{store_defs_json}</script>'
            )
            parts.append(
                f'<script data-mango-stores type="application/json">{store_state_json}</script>'
            )
    except Exception:
        pass  # Stores not configured — skip

    parts.append(f"<script {script_type}>{bundle_content}</script>")

    return mark_safe("\n".join(parts))


@register.simple_tag(takes_context=True)
def page(context):
    """Insert the child page content within a layout.

    The view factory injects the rendered child content into
    context['__page_content__'], and this tag outputs it.
    """
    content = context.get("__page_content__", "")
    return mark_safe(content)


# ── Component tags ──


class ComponentNode(template.Node):
    """Template node for {% component 'name' prop='val' %}...{% endcomponent %}."""

    def __init__(self, name: str, props: dict[str, str], nodelist: template.NodeList | None = None):
        self.component_name = name
        self.prop_exprs = props
        self.nodelist = nodelist  # Content between component/endcomponent (for slots)

    def render(self, context: template.Context) -> str:
        from mangoflow.core.components.renderer import render_component

        # Resolve prop values from context
        props: dict = {}
        for key, val in self.prop_exprs.items():
            # Try resolving as a template variable, fallback to literal string
            try:
                resolved = template.Variable(val).resolve(context)
                props[key] = resolved
            except template.VariableDoesNotExist:
                props[key] = val

        # Render slot content if we have a nodelist (block tag form)
        slot_content = ""
        named_slots: dict[str, str] = {}

        if self.nodelist:
            # Separate fill nodes from default content
            default_parts: list[str] = []
            for node in self.nodelist:
                if isinstance(node, FillNode):
                    named_slots[node.slot_name] = node.render(context)
                else:
                    default_parts.append(node.render(context))
            slot_content = "".join(default_parts)

        request = context.get("request")
        parent_ctx = dict(context.flatten())

        try:
            html = render_component(
                self.component_name,
                props,
                request=request,
                parent_context=parent_ctx,
                slot_content=slot_content,
                named_slots=named_slots,
            )
            return html
        except Exception as e:
            if getattr(settings, "DEBUG", False):
                return f"<!-- Component error ({self.component_name}): {e} -->"
            return ""


class SlotNode(template.Node):
    """Template node for {% slot %} or {% slot 'name' %}...{% endslot %}."""

    def __init__(self, slot_name: str = "", nodelist: template.NodeList | None = None):
        self.slot_name = slot_name
        self.nodelist = nodelist  # Fallback content

    def render(self, context: template.Context) -> str:
        if self.slot_name:
            # Named slot: check if parent provided content via {% fill %}
            named_slots = context.get("__named_slots__", {})
            if self.slot_name in named_slots:
                return named_slots[self.slot_name]
        else:
            # Default slot: use __slot_content__ from parent
            slot_content = context.get("__slot_content__", "")
            if slot_content:
                return str(slot_content)

        # Fallback: render the content between {% slot %}...{% endslot %}
        if self.nodelist:
            return self.nodelist.render(context)
        return ""


class FillNode(template.Node):
    """Template node for {% fill 'name' %}...{% endfill %}."""

    def __init__(self, slot_name: str, nodelist: template.NodeList):
        self.slot_name = slot_name
        self.nodelist = nodelist

    def render(self, context: template.Context) -> str:
        return self.nodelist.render(context)


class StyleScopedNode(template.Node):
    """Template node for {% style scoped %}...{% endstyle %}."""

    def __init__(self, nodelist: template.NodeList):
        self.nodelist = nodelist

    def render(self, context: template.Context) -> str:
        from mangoflow.core.components.scoped_css import scope_css

        raw_css = self.nodelist.render(context)
        # Get or generate a scope ID for this component
        # Use a simple hash of the CSS content for now
        scope_id = f"m-{abs(hash(raw_css)) % 0xFFFF:04x}"
        scoped = scope_css(raw_css, scope_id)
        return mark_safe(f'<style data-mango-scoped="{scope_id}">{scoped}</style>')


class PropNode(template.Node):
    """Template node for {% prop name required %} — no visible output.

    Props are parsed at scan time by the registry, not at render time.
    This node exists only so Django's template parser doesn't choke on {% prop %}.
    """

    def render(self, context: template.Context) -> str:
        return ""


def _parse_component_tag_args(token_contents: str) -> tuple[str, dict[str, str]]:
    """Parse: component 'name' prop1='val1' prop2='val2'."""
    from mangoflow.templatetags.query_tags import _smart_split

    parts = _smart_split(token_contents)
    if len(parts) < 2:
        raise template.TemplateSyntaxError(
            "{% component %} requires a component name."
        )

    name = parts[1].strip("'\"")
    props: dict[str, str] = {}
    for part in parts[2:]:
        if "=" in part:
            key, val = part.split("=", 1)
            props[key.strip()] = val.strip("'\"")
        else:
            # Boolean flag prop
            props[part.strip()] = "True"

    return name, props


@register.tag("component")
def do_component(parser: template.base.Parser, token: template.base.Token) -> ComponentNode:
    """Parse {% component 'name' prop='val' %} or {% component 'name' %}...{% endcomponent %}."""
    name, props = _parse_component_tag_args(token.contents)

    # Check if it's a self-closing tag or a block tag
    # Try to parse until endcomponent — if the next token is endcomponent, it's a block
    try:
        nodelist = parser.parse(("endcomponent",))
        parser.delete_first_token()  # consume {% endcomponent %}
    except template.TemplateSyntaxError:
        nodelist = None

    return ComponentNode(name, props, nodelist)


@register.tag("slot")
def do_slot(parser: template.base.Parser, token: template.base.Token) -> SlotNode:
    """Parse {% slot %} or {% slot 'name' %}...{% endslot %}."""
    bits = token.split_contents()
    slot_name = ""
    if len(bits) > 1:
        slot_name = bits[1].strip("'\"")

    nodelist = parser.parse(("endslot",))
    parser.delete_first_token()

    return SlotNode(slot_name, nodelist)


@register.tag("fill")
def do_fill(parser: template.base.Parser, token: template.base.Token) -> FillNode:
    """Parse {% fill 'slot_name' %}...{% endfill %}."""
    bits = token.split_contents()
    if len(bits) < 2:
        raise template.TemplateSyntaxError("{% fill %} requires a slot name.")
    slot_name = bits[1].strip("'\"")

    nodelist = parser.parse(("endfill",))
    parser.delete_first_token()

    return FillNode(slot_name, nodelist)


@register.tag("style")
def do_style(parser: template.base.Parser, token: template.base.Token) -> StyleScopedNode:
    """Parse {% style scoped %}...{% endstyle %}."""
    nodelist = parser.parse(("endstyle",))
    parser.delete_first_token()
    return StyleScopedNode(nodelist)


@register.tag("prop")
def do_prop(parser: template.base.Parser, token: template.base.Token) -> PropNode:
    """Parse {% prop name required %} — no-op at render time."""
    return PropNode()


@register.tag("component_def")
def do_component_def(parser: template.base.Parser, token: template.base.Token) -> template.Node:
    """Parse {% component_def 'name' %}...{% end_component_def %}.

    Component definitions are parsed from the file by the registry.
    At render time, the content inside is the component's template body.
    """
    nodelist = parser.parse(("end_component_def",))
    parser.delete_first_token()

    class ComponentDefNode(template.Node):
        def __init__(self, nodelist):
            self.nodelist = nodelist

        def render(self, context):
            return self.nodelist.render(context)

    return ComponentDefNode(nodelist)

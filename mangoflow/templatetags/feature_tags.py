"""Feature flag template tags.

{% feature "flag_name" %}...{% else %}...{% endfeature %}
"""

from django import template
from django.utils.safestring import mark_safe

register = template.Library()


class FeatureNode(template.Node):
    def __init__(self, flag_name: str, nodelist_true, nodelist_false):
        self.flag_name = flag_name
        self.nodelist_true = nodelist_true
        self.nodelist_false = nodelist_false

    def render(self, context):
        from mangoflow.core.features import feature_enabled

        request = context.get("request")
        if feature_enabled(self.flag_name, request):
            return self.nodelist_true.render(context)
        elif self.nodelist_false:
            return self.nodelist_false.render(context)
        return ""


@register.tag("feature")
def do_feature(parser, token):
    bits = token.split_contents()
    if len(bits) < 2:
        raise template.TemplateSyntaxError("{% feature %} requires a flag name.")
    flag_name = bits[1].strip("'\"")

    nodelist_true = parser.parse(("else", "endfeature"))
    token = parser.next_token()

    nodelist_false = None
    if token.contents == "else":
        nodelist_false = parser.parse(("endfeature",))
        parser.delete_first_token()

    return FeatureNode(flag_name, nodelist_true, nodelist_false)

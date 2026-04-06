"""i18n template tags registered as builtins.

Makes {% trans %} and {% blocktrans %} available without {% load i18n %}.
"""

from django.templatetags.i18n import (
    do_translate,
    do_block_translate,
    TranslateNode,
    BlockTranslateNode,
)
from django import template

register = template.Library()

# Re-register Django's i18n tags as builtins
register.tag("trans", do_translate)
register.tag("blocktrans", do_block_translate)

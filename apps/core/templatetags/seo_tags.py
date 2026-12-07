from django import template
from django.utils.safestring import mark_safe

from apps.core.seo import BLOG_DETAIL, build_seo

register = template.Library()


class CaptureNode(template.Node):
    def __init__(self, nodelist, var_name):
        self.nodelist = nodelist
        self.var_name = var_name

    def render(self, context):
        rendered = self.nodelist.render(context)
        context[self.var_name] = mark_safe(rendered.strip())
        return ''


@register.tag('capture')
def do_capture(parser, token):
    """{% capture as var %}...{% endcapture %} — render once, including {% block %}."""
    bits = token.split_contents()
    if len(bits) != 3 or bits[1] != 'as':
        raise template.TemplateSyntaxError("Usage: {% capture as variable %}...{% endcapture %}")
    nodelist = parser.parse(('endcapture',))
    parser.delete_first_token()
    return CaptureNode(nodelist, bits[2])


@register.simple_tag(takes_context=True)
def seo_data(context):
    """Central canonical / hreflang / robots / meta overrides (see apps.core.seo)."""
    request = context.get('request')
    if request is None:
        return None
    obj = None
    match = getattr(request, 'resolver_match', None)
    if match is not None and match.view_name == BLOG_DETAIL:
        obj = context.get('post')
    return build_seo(request, obj)


@register.simple_tag
def organization_json_ld():
    """The one Organization node (with @id) for every page."""
    from apps.core.ads_schema import dumps, organization_ld

    return dumps(organization_ld())

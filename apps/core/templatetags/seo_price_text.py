from django import template
from django.utils.safestring import mark_safe

from apps.core import page_prices
from apps.core.fx import format_amount

register = template.Library()


def _price(context, name):
    amount = getattr(page_prices, name, None)
    if amount is None:
        return '[HOLD] €'
    currency = context.get('fx_currency') or 'EUR'
    return format_amount(amount, currency, context.get('fx_rates'))


@register.simple_tag(takes_context=True)
def fx_seo_faq_text(context, text):
    """Підставляє ціни SEO з page_prices: {audit} — аудит, {price} — ведення."""
    text = (text or '').replace('{audit}', _price(context, 'SEO_AUDIT_EUR'))
    return mark_safe(text.replace('{price}', _price(context, 'SEO_MANAGE_EUR')))

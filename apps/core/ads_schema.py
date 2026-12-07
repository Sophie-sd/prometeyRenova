"""JSON-LD builders for ads landings. FAQ text comes from the same Python lists as the visible FAQ."""
import json

from django.utils.safestring import mark_safe

from django.utils.translation import gettext

from .ads_copy import SITE, lang
from .models import MAPS_CID_URL, OFFICE_LOCALITY, OFFICE_POSTAL, OFFICE_STREET
from .seo import ORGANIZATION_ID
from .utils import get_site_contact_settings


def dumps(obj):
    return mark_safe(json.dumps(obj, ensure_ascii=False, separators=(',', ':')))


def breadcrumb_ld(items):
    # Google requires `item` on every ListItem except the last one, so
    # intermediate crumbs without a URL (e.g. «Послуги») stay visible only.
    items = [
        item for pos, item in enumerate(items, start=1)
        if item.get('url') or pos == len(items)
    ]
    elements = []
    for index, item in enumerate(items, start=1):
        entry = {
            '@type': 'ListItem',
            'position': index,
            'name': item['name'],
        }
        if item.get('url'):
            entry['item'] = item['url']
        elements.append(entry)
    return {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        'itemListElement': elements,
    }


def faq_ld(pairs):
    return {
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        'mainEntity': [
            {
                '@type': 'Question',
                'name': item['q'],
                'acceptedAnswer': {'@type': 'Answer', 'text': item['a']},
            }
            for item in pairs
        ],
    }


def _same_as(contact):
    """Maps profile first, then the live footer social URLs (no code defaults)."""
    urls = [MAPS_CID_URL]
    for attr in (
        'instagram_url',
        'facebook_url',
        'linkedin_url',
        'tiktok_url',
        'telegram_url',
    ):
        value = (getattr(contact, attr, None) or '').strip()
        if value:
            urls.append(value)
    return urls


def organization_ld():
    """The single Organization node of the site (rendered once in base.html).

    Every other JSON-LD block references it via {"@id": ORGANIZATION_ID}.
    """
    contact = get_site_contact_settings()
    return {
        '@context': 'https://schema.org',
        '@type': ['Organization', 'ProfessionalService'],
        '@id': ORGANIZATION_ID,
        'name': 'PrometeyLabs',
        'legalName': 'ФОП Дмитренко Софія Дмитрівна',
        'foundingDate': '2025-05',
        'description': gettext(
            'Розробка сайтів, інтернет-магазинів і Telegram-ботів під ключ, налаштування Google Ads. '
            'Київ, працюємо по всій Україні.'
        ),
        'url': SITE + '/',
        'logo': SITE + '/static/images/apple-touch-icon-180.png',
        'image': SITE + '/static/images/og-image.jpg',
        'email': 'info@prometeylabs.com',
        'telephone': '+380639520565',
        'priceRange': '€150–€5000',
        'address': {
            '@type': 'PostalAddress',
            'streetAddress': OFFICE_STREET,
            'addressLocality': OFFICE_LOCALITY,
            'postalCode': OFFICE_POSTAL,
            'addressCountry': 'UA',
        },
        'geo': {
            '@type': 'GeoCoordinates',
            'latitude': 50.4460653,
            'longitude': 30.4994345,
        },
        'hasMap': MAPS_CID_URL,
        'openingHoursSpecification': {
            '@type': 'OpeningHoursSpecification',
            'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
            'opens': '10:00',
            'closes': '18:00',
        },
        'areaServed': {'@type': 'Country', 'name': 'Україна'},
        'contactPoint': {
            '@type': 'ContactPoint',
            'telephone': '+380639520565',
            'email': 'info@prometeylabs.com',
            'contactType': 'customer service',
            'areaServed': 'UA',
            'availableLanguage': ['uk', 'ru', 'en'],
        },
        'sameAs': _same_as(contact),
    }


def organization_ref():
    return {'@id': ORGANIZATION_ID}


def hreflang_urls(uk_path, ru_path, en_path=None):
    uk = SITE + uk_path
    ru = SITE + ru_path
    code = lang()
    if code == 'ru':
        current = ru
    elif code == 'en' and en_path:
        current = SITE + en_path
    else:
        current = uk
    return {
        'canonical': current,
        'uk': uk,
        'ru': ru,
        'x_default': uk,
    }


def schema_scripts(breadcrumbs, faq_pairs=None):
    # Organization is emitted once by base.html (organization_ld); no duplicate node here.
    blocks = [dumps(breadcrumb_ld(breadcrumbs))]
    if faq_pairs:
        blocks.append(dumps(faq_ld(faq_pairs)))
    return blocks

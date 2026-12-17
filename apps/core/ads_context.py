"""Context for ads landings: copy + breadcrumbs + JSON-LD from one source."""
from django.urls import reverse
from django.utils import translation
from django.utils.translation import gettext as _

from .ads_copy import (
    SITE,
    crumbs_copy,
    faq_pairs,
    lang,
    corp_copy,
    process_site_copy,
    rs_copy,
    shop_copy,
)
from .ads_schema import hreflang_urls, schema_scripts


def _abs(path):
    return SITE + path


def _reverse(name, language):
    with translation.override(language):
        return reverse(name)


def hreflang_for(name):
    return hreflang_urls(_reverse(name, 'uk'), _reverse(name, 'ru'), _reverse(name, 'en'))


def _crumbs(last_name, last_url):
    labels = crumbs_copy()
    return [
        {'name': labels['home'], 'url': _abs(_reverse('home', lang()))},
        {'name': labels['services'], 'url': ''},
        {'name': last_name, 'url': last_url},
    ]


def _seo_only(name):
    return {
        'ads_tz': False,
        'ads_copy': {'faq_h2': '', 'types': (), 'types_h2': '', 'guarantee_h2': '', 'guarantee': '',
                     'process_h2': '', 'prices_h2': '', 'include_h3': '', 'include': '', 'exclude_h3': '',
                     'exclude': '', 'line': '',
                     'form_note': '', 'privacy_before': '', 'privacy_link': '', 'trust': '', 'offer_line': '',
                     'crumb': ''},
        'ads_faq': [],
        'ads_crumbs': [],
        'ads_seo': hreflang_for(name),
        'ads_process': {'title': '', 'note': '', 'steps': ()},
        'ads_json_ld': [],
    }


def shop_ads_context():
    seo = hreflang_for('internet_shop_v2')
    if lang() not in ('uk', 'ru', 'en'):
        ctx = _seo_only('internet_shop_v2')
        ctx['ads_seo'] = seo
        return ctx
    copy = shop_copy()
    faq = faq_pairs(copy['faq'])
    crumbs = _crumbs(copy['crumb'], seo['canonical'])
    process = process_site_copy()
    return {
        'ads_tz': True,
        'ads_copy': copy,
        'ads_faq': faq,
        'ads_crumbs': crumbs,
        'ads_seo': seo,
        'ads_process': process,
        'ads_json_ld': schema_scripts(crumbs, faq),
        'page_title': copy['title'],
        'meta_description': copy['description'],
        'og_title': copy['title'],
    }


def rs_ads_context():
    seo = hreflang_for('rozrobka_sajtiv')
    code = (translation.get_language() or 'uk').split('-')[0]
    if code not in ('uk', 'ru', 'en'):
        ctx = _seo_only('rozrobka_sajtiv')
        ctx['ads_seo'] = seo
        return ctx
    copy = rs_copy()
    faq = faq_pairs(copy['faq'])
    if code == 'en':
        crumbs = [
            {'name': 'Home', 'url': _abs(_reverse('home', 'en'))},
            {'name': 'Services', 'url': ''},
            {'name': copy['crumb'], 'url': _abs(_reverse('rozrobka_sajtiv', 'en'))},
        ]
    else:
        crumbs = _crumbs(copy['crumb'], seo['canonical'])
    return {
        'ads_tz': True,
        'ads_copy': copy,
        'ads_faq': faq,
        'ads_crumbs': crumbs,
        'ads_seo': seo,
        'ads_process': process_site_copy(),
        'ads_json_ld': schema_scripts(crumbs, faq),
        'page_title': copy['title'],
        'meta_description': copy['description'],
        'og_title': copy['title'],
    }


def corporate_ads_context():
    seo = hreflang_for('corporate_website_v2')
    last = {
        'uk': 'Корпоративні сайти та лендінги',
        'ru': 'Корпоративные сайты и лендинги',
        'en': 'Corporate websites and landing pages',
    }.get(lang(), 'Корпоративні сайти та лендінги')
    crumbs = _crumbs(last, seo['canonical'])
    copy = corp_copy()
    faq = faq_pairs(copy['faq'])
    return {
        'ads_copy': copy,
        'ads_faq': faq,
        'ads_crumbs': crumbs,
        'ads_seo': seo,
        'ads_json_ld': schema_scripts(crumbs, faq),
    }


def home_hreflang_context():
    return {'ads_seo': hreflang_for('home')}


def kontekstna_ads_context():
    """BreadcrumbList only. FAQ JSON-LD stays in the landing template."""
    code = lang()
    crumbs = [
        {'name': crumbs_copy()['home'], 'url': _abs(_reverse('home', code))},
        {'name': _('Контекстна реклама'), 'url': _abs(_reverse('kontekstna_reklama', code))},
    ]
    return {'ads_json_ld': schema_scripts(crumbs)}


def shopping_ads_context():
    """BreadcrumbList only. FAQ JSON-LD stays in the landing template."""
    code = lang()
    crumbs = [
        {'name': crumbs_copy()['home'], 'url': _abs(_reverse('home', code))},
        {'name': _('Реклама інтернет-магазину'), 'url': _abs(_reverse('reklama_internet_magazynu', code))},
    ]
    return {'ads_json_ld': schema_scripts(crumbs)}


def seo_prosuvannia_ads_context():
    """BreadcrumbList only. FAQ JSON-LD stays in the landing template."""
    code = lang()
    crumbs = [
        {'name': crumbs_copy()['home'], 'url': _abs(_reverse('home', code))},
        {'name': _('SEO-просування'), 'url': _abs(_reverse('seo_prosuvannia', code))},
    ]
    return {'ads_json_ld': schema_scripts(crumbs)}

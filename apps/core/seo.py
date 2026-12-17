"""Central SEO registry: canonical, hreflang, robots, sitemap languages, meta overrides.

One source of truth, rendered once in ``templates/components/seo_head.html``
(included by ``base.html``) and reused by ``apps.core.sitemaps``.

Rules
-----
* Canonical is always self, absolute, on ``SITE`` and without query params
  (exception: ``/blog/?page=N`` keeps ``?page=N`` for N > 1).
* hreflang is emitted only on indexable language versions and lists only
  languages that have a real translation (``PAGE_LANGUAGES``); x-default = uk.
* A registered page opened in a language without a real translation renders
  ``noindex, follow``, gets no hreflang and is left out of the sitemap.
"""
from __future__ import annotations

import datetime

from django.urls import NoReverseMatch, reverse
from django.utils import translation

SITE = 'https://www.prometeylabs.com'
ORGANIZATION_ID = SITE + '/#organization'
X_DEFAULT_LANG = 'uk'
ALL_LANGS = ('uk', 'ru', 'en')

# url name → languages with a real (translated) version.
PAGE_LANGUAGES: dict[str, tuple[str, ...]] = {
    'home': ALL_LANGS,
    'portfolio': ALL_LANGS,
    'calculator': ALL_LANGS,
    'contacts': ALL_LANGS,
    'blog:blog_list': ALL_LANGS,
    'telegram_bot': ALL_LANGS,
    'corporate_website_v2': ALL_LANGS,
    'tz_generator': ALL_LANGS,
    'offer': ALL_LANGS,
    'privacy': ALL_LANGS,
    'cookies': ALL_LANGS,
    'refund': ALL_LANGS,
    'intellectual_property': ALL_LANGS,
    # RU copy of the monobank page is the untranslated UA text.
    'monobank_chastynamy': ('uk', 'en'),
    # EN copies of internet-shop, rozrobka and kontekstna are translated and indexable.
    'internet_shop_v2': ALL_LANGS,
    'rozrobka_sajtiv': ('uk', 'ru', 'en'),
    'kontekstna_reklama': ALL_LANGS,
    'seo_prosuvannia': ALL_LANGS,
    # Shopping landing: ru/en are translated (2026-12-14), all three are indexable.
    'reklama_internet_magazynu': ALL_LANGS,
}

BLOG_DETAIL = 'blog:blog_detail'
BLOG_LIST = 'blog:blog_list'

# Date the static pages' content was last reviewed (sitemap <lastmod>).
STATIC_LASTMOD = datetime.date(2026, 11, 3)

# (url name, lang) → (title, description). None keeps the template value.
# Titles 50–60 chars, keyword first; descriptions 150–160 chars (tests enforce).
META_OVERRIDES: dict[tuple[str, str], tuple[str | None, str | None]] = {
    ('home', 'uk'): (
        'Розробка сайтів під ключ і Telegram-ботів | PrometeyLabs',
        'Сайти під ключ: лендінги, корпоративні сайти, магазини та Telegram-боти. '
        'Ціна і строк у договорі, гарантія на код. 50+ запущених проєктів. Без плагінів.',
    ),
    ('home', 'ru'): (
        'Разработка сайтов под ключ и Telegram-ботов | PrometeyLabs',
        'Сайты под ключ: лендинги, корпоративные сайты, магазины и Telegram-боты. '
        'Цена и срок в договоре, гарантия на код. 50+ запущенных проектов. Без плагинов.',
    ),
    ('home', 'en'): (
        'Turnkey Website Development & Telegram Bots | PrometeyLabs',
        'Turnkey websites: landing pages, corporate sites, online stores and Telegram bots. '
        'Fixed price and deadline, code warranty. The admin panel stays yours.',
    ),
    ('internet_shop_v2', 'uk'): ('Інтернет-магазин під ключ від 650 € — запуск за 3 тижні', None),
    ('internet_shop_v2', 'ru'): ('Интернет-магазин под ключ от 650 € — запуск за 3 недели', None),
    ('internet_shop_v2', 'en'): (
        'Turnkey Online Store Development from €650 | PrometeyLabs',
        'Turnkey online store development from €650: catalog, cart, online payments, Nova Poshta '
        'delivery and admin panel. Fixed price and deadline in the contract.',
    ),
    ('corporate_website_v2', 'uk'): (
        'Корпоративний сайт під ключ від 350 €, лендінг від 150 €',
        'Корпоративні сайти та лендінги під ключ: лендінг 150–300 € за 3–7 днів, сайт 350–500 € '
        'за 7–14 днів. Технічне SEO, швидке завантаження, гарантія на код.',
    ),
    ('corporate_website_v2', 'ru'): (
        'Корпоративный сайт под ключ от 350 €, лендинг от 150 €',
        'Корпоративные сайты и лендинги под ключ: лендинг 150–300 € за 3–7 дней, сайт 350–500 € '
        'за 7–14 дней. Техническое SEO, быстрая загрузка, гарантия на код.',
    ),
    ('corporate_website_v2', 'en'): (
        'Turnkey Corporate Website & Landing Pages | PrometeyLabs',
        'Turnkey corporate websites and landing pages: landing €150–€300 in 3–7 days, website '
        '€350–€500 in 7–14 days. Technical SEO, fast loading and a code warranty.',
    ),
    ('telegram_bot', 'uk'): (
        'Розробка Telegram-бота під ключ від 100 € | PrometeyLabs',
        'Розробка чат-бота в Telegram під ключ від 100 €: заявки, онлайн-запис, CRM і оплата в чаті. '
        'Ціна й строк у договорі, код і токен ваші, гарантія на код.',
    ),
    ('telegram_bot', 'ru'): (
        'Разработка Telegram-бота под ключ от 100 € | PrometeyLabs',
        'Разработка чат-бота в Telegram под ключ от 100 €: заявки, онлайн-запись, CRM и оплата в чате. '
        'Цена и срок в договоре, код и токен ваши, гарантия на код.',
    ),
    ('telegram_bot', 'en'): (
        'Turnkey Telegram Bot Development from €100 | PrometeyLabs',
        'Turnkey Telegram bot development from €100: lead capture, bookings, CRM and in-chat payments. '
        'Fixed price and deadline, your code and token, code warranty.',
    ),
    ('rozrobka_sajtiv', 'uk'): (
        'Розробка сайтів під ключ у Києві від 150 € | PrometeyLabs',
        'Розробка сайтів під ключ у Києві та по всій Україні: лендінг 150–300 €, корпоративний сайт 350–500 €, магазин від 650 €. Ціну й строк фіксуємо в договорі.',
    ),
    ('rozrobka_sajtiv', 'ru'): (
        'Разработка сайтов под ключ в Киеве от 150 € | PrometeyLabs',
        'Разработка сайтов под ключ в Киеве и по всей Украине: лендинг 150–300 €, корпоративный сайт 350–500 €, магазин от 650 €. Цену и срок фиксируем в договоре.',
    ),
    ('rozrobka_sajtiv', 'en'): (
        'Website Development in Kyiv from €150 | PrometeyLabs',
        'Turnkey website development in Kyiv and across Ukraine: landing page €150–300, corporate site €350–500, online store from €650. Price and deadline in contract.',
    ),
    ('kontekstna_reklama', 'uk'): (
        'Налаштування реклами Google Ads від 200 € | PrometeyLabs',
        'Налаштування Google Ads від 200 € і ведення від 150 €/міс. Аналіз ніші та конкурентів, '
        'запуск кампаній і зрозумілі звіти для вашого бізнесу по всій Україні.',
    ),
    ('kontekstna_reklama', 'ru'): (
        'Настройка Google Ads в Украине от 200 € | PrometeyLabs',
        'Настройка контекстной рекламы Google Ads от 200 € и ведение от 150 € в месяц. '
        'Анализ ниши и конкурентов, запуск кампаний и отчёты для бизнеса в Украине.',
    ),
    ('kontekstna_reklama', 'en'): (
        'Google Ads Setup in Ukraine from €200 | PrometeyLabs',
        'Google Ads setup from €200 and management from €150 a month. Niche and competitor '
        'research, campaign launch and clear reports for businesses in Ukraine.',
    ),
    ('seo_prosuvannia', 'uk'): (
        'SEO-просування сайту в Україні: аудит і звіти | PrometeyLabs',
        'Технічний аудит, семантика, контент і посилання для сайтів послуг та інтернет-магазинів. '
        'Щомісяця показуємо звіт зі Search Console і GA4. Без обіцянок «топ-1».',
    ),
    ('seo_prosuvannia', 'ru'): (
        'SEO-продвижение сайта в Украине: аудит | PrometeyLabs',
        'Технический аудит, семантика, контент и ссылки для сайтов услуг и интернет-магазинов. '
        'Каждый месяц — отчёт из Search Console и GA4. Без обещаний «топ-1».',
    ),
    ('seo_prosuvannia', 'en'): (
        'SEO Promotion in Ukraine: Audit and Reports | PrometeyLabs',
        'Technical audit, keyword research, content and links for service websites and online '
        'stores. A monthly Search Console and GA4 report. No “top-1” promises.',
    ),
    ('reklama_internet_magazynu', 'uk'): (
        'Реклама інтернет-магазину в Google Shopping | PrometeyLabs',
        'Налаштовуємо Google Shopping і Performance Max для інтернет-магазину: від 200 €, супровід від 150 €/міс. Merchant Center, товарний фід і запуск за 3 робочі дні.',
    ),
    ('reklama_internet_magazynu', 'ru'): (
        'Реклама интернет-магазина в Google Shopping | PrometeyLabs',
        'Настраиваем Google Shopping и Performance Max для интернет-магазина: от 200 €, ведение от 150 €/мес. Merchant Center, товарный фид и запуск за 3 рабочих дня.',
    ),
    ('reklama_internet_magazynu', 'en'): (
        'Google Shopping Ads for Online Stores | PrometeyLabs',
        'Google Shopping and Performance Max setup for online stores from €200, management from €150/mo. Merchant Center, product feed and launch in 3 business days.',
    ),
    ('portfolio', 'uk'): (
        'Портфоліо PrometeyLabs: сайти під ключ для бізнесу',
        'Портфоліо PrometeyLabs: корпоративні сайти, лендінги та інтернет-магазини під ключ для '
        'бізнесу з України та Європи. Реальні кейси, дизайн і результати проєктів.',
    ),
    ('portfolio', 'ru'): (
        'Портфолио PrometeyLabs: сайты под ключ для бизнеса',
        'Портфолио PrometeyLabs: корпоративные сайты, лендинги и интернет-магазины под ключ для '
        'бизнеса из Украины и Европы. Реальные кейсы, дизайн и результаты работ.',
    ),
    ('portfolio', 'en'): (
        'PrometeyLabs Portfolio: Turnkey Websites for Business',
        'PrometeyLabs portfolio: turnkey corporate websites, landing pages and online stores for '
        'businesses in Ukraine and Europe. Real case studies, design and results.',
    ),
    ('contacts', 'uk'): ('Контакти PrometeyLabs — замовити розробку сайту в Києві', None),
    ('contacts', 'ru'): ('Контакты PrometeyLabs — заказать разработку сайта в Киеве', None),
    ('contacts', 'en'): ('Contact PrometeyLabs — Order Website Development in Kyiv', None),
    ('blog:blog_list', 'uk'): (
        'Блог про розробку сайтів, SEO і Telegram-боти — PrometeyLabs',
        'Блог PrometeyLabs: практичні статті про розробку сайтів під ключ, SEO, інтернет-магазини, '
        'Telegram-ботів і AI для бізнесу. Реальні кейси, ціни та поради.',
    ),
    ('blog:blog_list', 'ru'): (
        'Блог: разработка сайтов, SEO и Telegram-боты — PrometeyLabs',
        'Блог PrometeyLabs: практические статьи о разработке сайтов под ключ, SEO, '
        'интернет-магазинах, Telegram-ботах и AI для бизнеса. Реальные кейсы, цены и советы.',
    ),
    ('blog:blog_list', 'en'): (
        'Blog: Web Development, SEO & Telegram Bots | PrometeyLabs',
        'PrometeyLabs blog: practical articles on turnkey website development, SEO, online stores, '
        'Telegram bots and AI for business. Real case studies, prices and tips.',
    ),
    ('monobank_chastynamy', 'uk'): (
        None,
        'Оплата розробки сайту частинами через monobank | Universal Bank: умови послуги «Покупка '
        'частинами», кількість платежів, оформлення та юридична інформація.',
    ),
    ('monobank_chastynamy', 'en'): (
        None,
        'Pay for website development in instalments with monobank | Universal Bank: Pay in Parts '
        'terms, number of payments, how to apply and legal information.',
    ),
    ('refund', 'uk'): (
        None,
        'Політика повернення коштів PrometeyLabs: умови, строки та порядок повернення оплати за '
        'розробку сайтів, Telegram-ботів і рекламу. Як подати заявку онлайн.',
    ),
    ('refund', 'ru'): (
        None,
        'Политика возврата средств PrometeyLabs: условия, сроки и порядок возврата оплаты за '
        'разработку сайтов, Telegram-ботов и рекламу. Как подать заявку на возврат.',
    ),
}


def current_lang() -> str:
    code = (translation.get_language() or X_DEFAULT_LANG).split('-')[0]
    return code if code in ALL_LANGS else X_DEFAULT_LANG


def localized_path(name: str, lang: str, kwargs: dict | None = None) -> str | None:
    try:
        with translation.override(lang):
            return reverse(name, kwargs=kwargs or None)
    except NoReverseMatch:
        return None


def blog_post_languages(post) -> tuple[str, ...]:
    """uk always; ru/en only when that language has its own title and body."""
    langs = ['uk']
    if (getattr(post, 'title_ru', '') or '').strip() and (getattr(post, 'content_ru', '') or '').strip():
        langs.append('ru')
    if (getattr(post, 'title_en', '') or '').strip() and (getattr(post, 'content_en', '') or '').strip():
        langs.append('en')
    return tuple(langs)


def languages_for(name: str, obj=None) -> tuple[str, ...]:
    if name == BLOG_DETAIL:
        return blog_post_languages(obj) if obj is not None else ('uk',)
    return PAGE_LANGUAGES.get(name, ())


def is_registered(name: str | None) -> bool:
    return bool(name) and (name in PAGE_LANGUAGES or name == BLOG_DETAIL)


def _page_suffix(request, name: str) -> str:
    if name != BLOG_LIST:
        return ''
    raw = request.GET.get('page', '')
    try:
        number = int(raw)
    except (TypeError, ValueError):
        return ''
    return f'?page={number}' if number > 1 else ''


def build_seo(request, obj=None) -> dict | None:
    """SEO head data for the current request, or None for unregistered pages."""
    if getattr(request, 'urlconf', None):
        return None  # proposal console (k/<key>) — own urlconf, never indexed
    match = getattr(request, 'resolver_match', None)
    if match is None:
        return None
    name = match.view_name
    if not is_registered(name):
        return None
    lang = current_lang()
    kwargs = match.kwargs or None
    langs = languages_for(name, obj)
    suffix = _page_suffix(request, name)

    path = localized_path(name, lang, kwargs) or request.path
    canonical = SITE + path + suffix
    indexable = lang in langs
    alternates = []
    if indexable:
        for code in ALL_LANGS:
            if code not in langs:
                continue
            alt_path = localized_path(name, code, kwargs)
            if alt_path:
                alternates.append((code, SITE + alt_path + suffix))
        x_default = localized_path(name, X_DEFAULT_LANG, kwargs)
        if x_default and X_DEFAULT_LANG in langs:
            alternates.append(('x-default', SITE + x_default + suffix))
    title, description = META_OVERRIDES.get((name, lang), (None, None))
    return {
        'name': name,
        'lang': lang,
        'canonical': canonical,
        'robots': 'index, follow' if indexable else 'noindex, follow',
        'indexable': indexable,
        'alternates': alternates,
        'title': title,
        'description': description,
    }


def sitemap_entries():
    """(lang, url name) for every indexable static page version."""
    out = []
    for name, langs in PAGE_LANGUAGES.items():
        for lang in langs:
            if localized_path(name, lang):
                out.append((lang, name))
    return out

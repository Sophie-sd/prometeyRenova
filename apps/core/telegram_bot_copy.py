"""FAQ and JSON-LD for /telegram-bot/.

Visible FAQ and FAQPage JSON-LD are built from the same ``faq_pairs()`` list.
msgid is the Ukrainian string; ru/en live in the django.po catalogs.
"""
from django.urls import reverse
from django.utils.translation import gettext

from .ads_context import hreflang_for
from .ads_copy import SITE
from .ads_schema import breadcrumb_ld, dumps, faq_ld
from .seo import META_OVERRIDES, ORGANIZATION_ID, current_lang

# Canonical warranty answer. The msgid already exists (uk/ru/en); do not rephrase.
_WARRANTY_ANSWER = (
    'На всі наші сайти й продукти діє гарантія на код. Якщо після запуску виявиться помилка в коді '
    'або функція з ТЗ працює не так, як погоджено, ми безкоштовно її виправимо. Нові функції та зміни '
    'дизайну обговорюємо окремо.'
)


def faq_pairs():
    return [
        {
            'q': gettext('Скільки коштує Telegram-бот під ключ?'),
            'a': gettext(
                'Простий бот для заявок — від 100 €. Вартість залежить від функціоналу: сценаріїв, мов, '
                'інтеграцій із CRM чи оплатою, Mini App, ШІ. Точну суму називаємо після брифу й фіксуємо в договорі.'
            ),
        },
        {
            'q': gettext('Що входить у вартість від 100 €?'),
            'a': gettext(
                "Діалог із меню й кнопками, збір заявки (ім'я, телефон, повідомлення), сповіщення вам у Telegram, "
                'тестування, запуск і передача доступів. Гарантія на код.'
            ),
        },
        {
            'q': gettext('Які боти ви робите?'),
            'a': gettext(
                'Будь-які під задачу бізнесу: для заявок, запису, продажів, підтримки, внутрішні боти, боти з ШІ, '
                'боти з Mini App та інтеграціями з CRM і оплатою.'
            ),
        },
        {
            'q': gettext('Чи можете ви зробити Telegram-бота зі штучним інтелектом?'),
            'a': gettext(
                'Так. Підключаємо мовну модель, налаштовуємо базу знань, межі відповідей і передачу людині. '
                'Платні токени ШІ оплачуються окремо за використання.'
            ),
        },
        {
            'q': gettext('Бот не вигадуватиме відповіді?'),
            'a': gettext(
                'Ми обмежуємо бота вашою базою знань і правилами. Якщо відповіді в базі немає, він каже про це й передає '
                'питання менеджеру. Повністю виключити помилки ШІ неможливо, тому перед запуском ми тестуємо складні й '
                'провокаційні питання.'
            ),
        },
        {
            'q': gettext('Скільки триває розробка?'),
            'a': gettext(
                'Простий бот — від 7 днів. Для складніших сценаріїв, інтеграцій і ШІ строк називаємо після брифу й '
                'фіксуємо в договорі.'
            ),
        },
        {
            'q': gettext('Чи можна підключити CRM, таблиці та оплату?'),
            'a': gettext(
                'Так. Підключаємо бота до будь-якої CRM (KeyCRM, Bitrix24, HubSpot, Pipedrive тощо), а також до '
                'Google Таблиць, платежів, сайту та інших сервісів. Обсяг нестандартного API оцінюємо окремо.'
            ),
        },
        {
            'q': gettext('Хто володіє ботом і кодом?'),
            'a': gettext('Ви. Після повної оплати передаємо токен, код і доступи, як в оферті.'),
        },
        {
            'q': gettext('Скільки коштує хостинг бота?'),
            'a': gettext('Зазвичай приблизно 7–8 $ на місяць. Бота можна розмістити й на вашому сервері.'),
        },
        {
            'q': gettext('Що буде після запуску?'),
            'a': gettext(_WARRANTY_ANSWER),
        },
        {
            'q': gettext('Як оплатити?'),
            'a': gettext('Етапами за договором. Також можна купити частинами через monobank.'),
        },
    ]


def json_ld_blocks():
    _title, description = META_OVERRIDES[('telegram_bot', current_lang())]
    canonical = hreflang_for('telegram_bot')['canonical']
    service = {
        '@context': 'https://schema.org',
        '@type': 'Service',
        'name': gettext('Розробка Telegram-ботів під ключ'),
        'provider': {'@id': ORGANIZATION_ID},
        'areaServed': 'UA',
        'url': canonical,
        'description': description,
        'offers': {
            '@type': 'Offer',
            'price': '100',
            'priceCurrency': 'EUR',
            'description': gettext(
                'Простий Telegram-бот для заявок, ціна від; вартість залежить від функціоналу'
            ),
        },
    }
    crumbs = breadcrumb_ld([
        {'name': gettext('Головна'), 'url': SITE + reverse('home')},
        {'name': gettext('Telegram-боти'), 'url': canonical},
    ])
    return [
        dumps(service),
        dumps(faq_ld(faq_pairs())),
        dumps(crumbs),
    ]

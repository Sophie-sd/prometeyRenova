"""Ціна старту магазину 650 €, дропшиппінг від 1 500 €. Публічні сторінки й оферта (п. 8.1): гарантія на код без строку."""
from decimal import Decimal

from django.test import TestCase

from apps.core.fx_models import ExchangeRateSettings

NBSP = '\u00a0'
WARRANTY_BAD = (
    '5 років', '5 лет', '5-річна', '5-летняя', '5-year',
    'Річна гарантія', 'Годовая гарантия',
)
# Owner ruling 16.10: canon applies everywhere (UA/RU/EN), offer included.
ONE_YEAR_WARRANTY_BAD = ('1 рік гарант', '1 год гарант', '1-year warranty', 'year warranty', '1-year code',
                         'багфікс', 'багфикс')
ONE_YEAR_CLEAN_PAGES = (
    '/', '/ru/', '/en/',
    '/rozrobka-sajtiv/', '/ru/rozrobka-sajtiv/', '/en/rozrobka-sajtiv/',
    '/internet-shop-v2/', '/ru/internet-shop-v2/', '/en/internet-shop-v2/',
    '/corporate-website-v2/', '/ru/corporate-website-v2/', '/en/corporate-website-v2/',
    '/calculator/', '/ru/calculator/', '/en/calculator/',
    '/telegram-bot/', '/ru/telegram-bot/', '/en/telegram-bot/',
    '/offer/', '/ru/offer/',
)
PAGES = (
    '/', '/ru/',
    '/rozrobka-sajtiv/', '/ru/rozrobka-sajtiv/',
    '/internet-shop-v2/', '/ru/internet-shop-v2/',
)
PAGES = (
    '/', '/ru/', '/en/',
    '/rozrobka-sajtiv/', '/ru/rozrobka-sajtiv/', '/en/rozrobka-sajtiv/',
    '/corporate-website-v2/', '/ru/corporate-website-v2/', '/en/corporate-website-v2/',
    '/internet-shop-v2/', '/ru/internet-shop-v2/', '/en/internet-shop-v2/',
    '/calculator/', '/ru/calculator/',
)


class ShopPriceTests(TestCase):
    def setUp(self):
        ExchangeRateSettings.objects.update_or_create(pk=1, defaults={
            'uah_per_eur': Decimal('51.45'),
            'usd_per_eur': Decimal('1.085'),
            'czk_per_eur': Decimal('25'),
        })

    def test_shop_v2_start_650_and_dropshipping_1500_eur(self):
        for url, word in (('/internet-shop-v2/', 'від'), ('/ru/internet-shop-v2/', 'от')):
            html = self.client.get(url).content.decode()
            self.assertIn(f'id="fx-pkg-base" class="pl-shop__pkg-price">{word} 650 €', html)
            self.assertIn(f'id="fx-drop-from" class="pl-shop__accent">{word} 1{NBSP}500 €', html)
            self.assertIn(f'data-fx-price-base="{word} 650 €"', html)
            self.assertNotIn('700&nbsp;€', html)
            self.assertNotIn(f'{word} 700 €', html)

    def test_uah_swap_shop_start_and_dropshipping(self):
        response = self.client.post('/i18n/set_currency/', {
            'currency': 'UAH', 'region': 'shop', 'next': '/internet-shop-v2/',
        }, HTTP_HX_REQUEST='true')
        body = response.content.decode()
        self.assertEqual(response.status_code, 200)
        self.assertIn(f'id="fx-pkg-base" class="pl-shop__pkg-price" hx-swap-oob="outerHTML">від 33{NBSP}443 ₴', body)
        self.assertIn(f'id="fx-drop-from" class="pl-shop__accent" hx-swap-oob="outerHTML">від 77{NBSP}175 ₴', body)

    def test_htmx_shop_fragment_uses_language_of_next(self):
        cases = (
            ('/en/internet-shop-v2/', ('from 33', 'Currency')),
            ('/ru/internet-shop-v2/', ('от 33',)),
            ('/internet-shop-v2/', (f'від 33{NBSP}443', 'Валюта')),
        )
        for next_url, needles in cases:
            with self.subTest(next=next_url):
                response = self.client.post('/i18n/set_currency/', {
                    'currency': 'UAH', 'region': 'shop', 'next': next_url,
                }, HTTP_HX_REQUEST='true')
                body = response.content.decode()
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.cookies['pl_currency'].value, 'UAH')
                for needle in needles:
                    self.assertIn(needle, body)
        # No next: language comes from the page that issued the request.
        response = self.client.post('/i18n/set_currency/', {
            'currency': 'UAH', 'region': 'shop',
        }, HTTP_HX_REQUEST='true', HTTP_HX_CURRENT_URL='https://www.prometeylabs.com/en/internet-shop-v2/')
        body = response.content.decode()
        self.assertIn('from 33', body)
        self.assertIn('Currency', body)

    def test_uah_cookie_page_render(self):
        self.client.cookies['pl_currency'] = 'UAH'
        html = self.client.get('/internet-shop-v2/').content.decode()
        self.assertIn(f'від 33{NBSP}443 ₴', html)
        self.assertIn(f'від 77{NBSP}175 ₴', html)


class WarrantyLifetimeTests(TestCase):
    def test_no_five_year_or_annual_warranty_claims(self):
        for url in PAGES:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, url)
            html = response.content.decode()
            for bad in WARRANTY_BAD:
                self.assertNotIn(bad, html, f'{url}: {bad}')

    def test_no_one_year_warranty_phrase(self):
        for url in ONE_YEAR_CLEAN_PAGES:
            html = self.client.get(url).content.decode()
            for bad in ONE_YEAR_WARRANTY_BAD:
                self.assertNotIn(bad, html, f'{url}: {bad}')

    def test_lifetime_and_support_claims_present(self):
        checks = {
            '/rozrobka-sajtiv/': ('Гарантія <span class="pl-rs__acc">на код</span>',
                                  'Гарантія на код'),
            '/ru/rozrobka-sajtiv/': ('Гарантия <span class="pl-rs__acc">на код</span>',
                                     'Гарантия на код'),
            '/en/rozrobka-sajtiv/': ('<span class="pl-rs__acc">Code</span> warranty.',
                                     'Code warranty'),
            '/corporate-website-v2/': ('Гарантія на код', 'Безкоштовно виправляємо помилки коду після запуску.'),
            '/ru/corporate-website-v2/': ('Гарантия на код', 'Бесплатно исправляем ошибки кода после запуска.'),
            '/en/corporate-website-v2/': ('Code warranty', 'We fix code errors free of charge after launch.'),
            '/internet-shop-v2/': ('Гарантія на код', 'Безкоштовно виправляємо помилки коду після запуску.'),
            '/ru/internet-shop-v2/': ('Гарантия на код', 'Бесплатно исправляем ошибки кода после запуска.'),
            '/en/internet-shop-v2/': ('Code warranty', 'We fix code errors free of charge after launch.'),
            '/': (
                'Гарантія на код',
                'Гарантія включає',
                'Виправлення технічних помилок',
                'Підтримку працездатності коду',
                'Реакцію на критичні технічні збої',
                'Допомога з веденням',
                'Не включає: нові функції, оновлення дизайну, інтеграції з новими сервісами',
            ),
            '/ru/': (
                'Гарантия на код',
                'Гарантия включает',
                'Исправление технических ошибок',
                'Поддержку работоспособности кода',
                'Реакцию на критические технические сбои',
                'Помощь с ведением',
                'Не включает: новые функции, обновление дизайна, интеграции с новыми сервисами',
            ),
            '/en/': (
                'Code warranty',
                'The warranty includes',
                'Technical bug fixes',
                'Code functionality support',
                'Response to critical technical failures',
                'Help with site management',
                'Not included: new features, design updates, integrations with new services',
            ),
        }
        for url, texts in checks.items():
            html = self.client.get(url).content.decode()
            for text in texts:
                self.assertIn(text, html, f'{url}: {text}')

    def test_telegram_bot_and_offer_follow_canon(self):
        html = self.client.get('/telegram-bot/').content.decode()
        self.assertIn('На всі наші сайти й продукти діє гарантія на код.', html)
        self.assertNotIn('пожиттєва', html.lower())
        self.assertNotIn('1 рік безкоштовної підтримки', html)
        for url, phrase, banned in (
            ('/offer/', 'гарантію на код', (
                'пожиттєв', '1 (один) рік безкоштовної підтримки', 'без обмеження строку',
            )),
            ('/ru/offer/', 'гарантию на код', (
                'пожизнен', '1 (один) год бесплатной поддержки', 'без ограничения срока',
            )),
        ):
            html = self.client.get(url).content.decode()
            self.assertIn(phrase, html, url)
            lowered = html.lower()
            for bad in banned:
                self.assertNotIn(bad, lowered, url)


class OldInternetShopRedirectTests(TestCase):
    def test_old_shop_urls_redirect_to_v2(self):
        cases = {
            '/internet-shop/': '/internet-shop-v2/',
            '/ru/internet-shop/': '/ru/internet-shop-v2/',
            '/en/internet-shop/': '/en/internet-shop-v2/',
            '/internet-shop-ru/': '/ru/internet-shop-v2/',
            '/internet-shop/?utm_source=x': '/internet-shop-v2/?utm_source=x',
        }
        for src, dst in cases.items():
            r = self.client.get(src)
            self.assertEqual(r.status_code, 301, src)
            self.assertEqual(r['Location'], dst, src)

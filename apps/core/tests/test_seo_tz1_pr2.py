"""SEO TZ1 PR2: /rozrobka-sajtiv/ meta, price table, Kyiv block, footer legal line."""
import json
import re
from decimal import Decimal
from pathlib import Path

from django.test import TestCase
from django.utils import translation

from apps.core.ads_copy import RS
from apps.core.fx import format_from, format_range
from apps.core.fx_models import ExchangeRateSettings
from apps.core.seo import META_OVERRIDES

ARTICLE = 'skilky-koshtuye-zrobyty-sajt-v-ukrayini-realni-tsiny'
NEW_FAQ = {
    'uk': (
        (
            'Ви працюєте лише з Києвом?',
            'Ні. Ми з Києва, але робимо сайти по всій Україні й за кордоном. Зустрічі — в офісі або онлайн, а бриф, договір і запуск можна провести дистанційно.',
        ),
        (
            'Чи робите сайти для державних установ і за тендерами?',
            'Так. Ми працюємо з державними установами й беремо участь у тендерах. Наприклад, розробили офіційний портал Федерації профспілок України.',
        ),
    ),
    'ru': (
        (
            'Вы работаете только с Киевом?',
            'Нет. Мы из Киева, но делаем сайты по всей Украине и за рубежом. Встречи — в офисе или онлайн, а бриф, договор и запуск можно провести дистанционно.',
        ),
        (
            'Делаете ли вы сайты для государственных учреждений и по тендерам?',
            'Да. Мы работаем с государственными учреждениями и участвуем в тендерах. Например, разработали официальный портал Федерации профсоюзов Украины.',
        ),
    ),
    'en': (
        (
            'Do you only work with Kyiv?',
            'No. We are based in Kyiv, but we build websites across Ukraine and abroad. Meetings take place at our office or online, and the brief, contract and launch can be handled remotely.',
        ),
        (
            'Do you build websites for government bodies and through tenders?',
            'Yes. We work with government bodies and take part in tenders. For example, we built the official portal of the Federation of Trade Unions of Ukraine.',
        ),
    ),
}


def _ld_blocks(html):
    return [
        json.loads(chunk)
        for chunk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    ]


def _section(html, sid):
    start = html.index(f'id="{sid}"')
    start = html.rindex('<section', 0, start)
    return html[start:html.index('</section>', start)]


class SeoTz1MetaTests(TestCase):
    def test_title_and_description_lengths_match_copy(self):
        for lang in ('uk', 'ru', 'en'):
            with self.subTest(lang=lang):
                title, description = META_OVERRIDES[('rozrobka_sajtiv', lang)]
                self.assertEqual(title, RS[lang]['title'])
                self.assertEqual(description, RS[lang]['description'])
                self.assertTrue(50 <= len(title) <= 60, (title, len(title)))
                self.assertTrue(150 <= len(description) <= 160, (description, len(description)))


class SeoTz1PageTests(TestCase):
    def setUp(self):
        ExchangeRateSettings.objects.update_or_create(
            pk=1,
            defaults={
                'uah_per_eur': Decimal('40'),
                'usd_per_eur': Decimal('1.085'),
                'czk_per_eur': Decimal('25'),
            },
        )

    def test_one_price_table_matches_fx(self):
        html = self.client.get('/rozrobka-sajtiv/').content.decode()
        self.assertEqual(html.count('<table'), 1)
        table = html[html.index('<table id="fx-rs-prices"'):]
        table = table[:table.index('</table>')]
        self.assertEqual(table.count('<caption'), 1)
        self.assertEqual(table.count('scope="col"'), 3)
        self.assertEqual(table.count('scope="row"'), 4)
        tbody = table[table.index('<tbody>'):table.index('</tbody>')]
        self.assertEqual(tbody.count('<tr'), 4)
        with translation.override('uk'):
            prices = (
                format_range(150, 300, 'EUR', None),
                format_range(350, 500, 'EUR', None),
                format_from(650, 'EUR', None),
                format_range(1500, 5000, 'EUR', None),
            )
        for price in prices:
            self.assertEqual(table.count(price), 1, price)

    def test_kyiv_block_before_reviews_one_h1_and_links(self):
        pages = {
            'uk': '/rozrobka-sajtiv/',
            'ru': '/ru/rozrobka-sajtiv/',
            'en': '/en/rozrobka-sajtiv/',
        }
        for lang, path in pages.items():
            with self.subTest(lang=lang):
                html = self.client.get(path).content.decode()
                self.assertEqual(html.count('<h1'), 1)
                self.assertLess(html.index('id="rs-kyiv"'), html.index('id="rs-reviews"'))
                block = _section(html, 'rs-kyiv')
                addresses = {
                    'uk': 'Київ, бульвар Тараса Шевченка, 46А',
                    'ru': 'Киев, бульвар Тараса Шевченко, 46А',
                    'en': 'Kyiv, Taras Shevchenko Blvd, 46A',
                }
                self.assertIn(addresses[lang], block)
                self.assertIn('+38 (063) 952-05-65', block)
                self.assertIn('tel:+380639520565', block)
                self.assertNotIn('60+', block)
                self.assertNotIn('#', block)
                hrefs = re.findall(r'href="([^"]+)"', block)
                self.assertEqual(sum('maps.google.com' in href for href in hrefs), 2)
                self.assertIn('tel:+380639520565', hrefs)
                self.assertIn('/internet-shop-v2/', ''.join(hrefs))
                self.assertIn('/telegram-bot/', ''.join(hrefs))
                if lang == 'uk':
                    self.assertEqual(len(hrefs), 6)
                    self.assertTrue(any(ARTICLE in href for href in hrefs))
                else:
                    self.assertEqual(len(hrefs), 5)
                    self.assertFalse(any(ARTICLE in href for href in hrefs))
                maps = re.search(r'<a [^>]*href="(https://maps\.google\.com/maps\?cid=14470082583700063662)"[^>]*>', block)
                self.assertIsNotNone(maps)
                tag = maps.group(0)
                self.assertIn('target="_blank"', tag)
                self.assertIn('rel="noopener"', tag)

    def test_new_faq_is_visible_and_in_json_ld(self):
        pages = {
            'uk': '/rozrobka-sajtiv/',
            'ru': '/ru/rozrobka-sajtiv/',
            'en': '/en/rozrobka-sajtiv/',
        }
        for lang, path in pages.items():
            with self.subTest(lang=lang):
                self.assertEqual(RS[lang]['faq'][-2:], list(NEW_FAQ[lang]))
                html = self.client.get(path).content.decode()
                faq = next(block for block in _ld_blocks(html) if block.get('@type') == 'FAQPage')
                pairs = [
                    (item['name'], item['acceptedAnswer']['text'])
                    for item in faq['mainEntity']
                ]
                self.assertEqual(pairs[-2:], list(NEW_FAQ[lang]))
                for question, answer in NEW_FAQ[lang]:
                    self.assertIn(question, html)
                    self.assertIn(answer, html)

    def test_soft_htmx_returns_price_table_oob(self):
        response = self.client.post(
            '/i18n/set_currency/',
            {'currency': 'UAH', 'region': 'soft', 'next': '/rozrobka-sajtiv/'},
            HTTP_HX_REQUEST='true',
        )
        body = response.content.decode()
        self.assertEqual(response.status_code, 200)
        self.assertIn('id="fx-rs-prices"', body)
        self.assertIn('hx-swap-oob="outerHTML"', body)
        self.assertNotIn('id="fx-home-prices"', body)
        self.assertIn('6\u00a0000–12\u00a0000 ₴', body)

    def test_footer_legal_has_new_address(self):
        cases = (
            ('/', 'Київ, бульвар Тараса Шевченка, 46А', 'Цілодобово'),
            ('/ru/', 'Киев, бульвар Тараса Шевченко, 46А', 'Круглосуточно'),
            ('/en/', 'Kyiv, Taras Shevchenko Blvd, 46A', '24/7'),
        )
        for path, address, hours in cases:
            with self.subTest(path=path):
                html = self.client.get(path).content.decode()
                legal = re.search(r'<p class="plf__legal">(.*?)</p>', html, re.S).group(1)
                self.assertIn(address, legal)
                self.assertIn(hours, legal)
                if path != '/en/':
                    self.assertIn('46А', legal)

    def test_home_keeps_its_price_card(self):
        for path in ('/', '/ru/', '/en/'):
            with self.subTest(path=path):
                html = self.client.get(path).content.decode()
                self.assertNotIn('fx-rs-prices', html)
                self.assertNotIn('id="rs-kyiv"', html)
                self.assertIn('id="fx-home-prices"', html)

    def test_new_files_have_no_inline_hooks(self):
        paths = (
            Path('templates/components/rozrobka_sajtiv/kyiv.html'),
            Path('templates/fx/rs_prices_table.html'),
            Path('static/css/pages/rozrobka-sajtiv.css'),
        )
        for path in paths:
            text = path.read_text(encoding='utf-8')
            self.assertNotIn('!important', text, path)
            self.assertNotIn('style=', text, path)
            self.assertNotIn('onclick', text, path)

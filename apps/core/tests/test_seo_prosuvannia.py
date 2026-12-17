"""/seo-prosuvannia/ — посадкова SEO-просування (uk, ru, en)."""
import json
import re
from unittest import mock

from django.test import TestCase

from apps.core import page_prices

HOST = 'www.prometeylabs.com'
SITE = 'https://www.prometeylabs.com'


class SeoProsuvanniaPageTests(TestCase):
    url = '/seo-prosuvannia/'

    def _html(self, url):
        resp = self.client.get(url, secure=True, HTTP_HOST=HOST)
        self.assertEqual(resp.status_code, 200, url)
        return resp.content.decode()

    def test_page_ok_with_h1(self):
        html = self._html(self.url)
        self.assertRegex(html, r'<h1[^>]*>\s*SEO-просування сайту\s*</h1>')
        self.assertIn('name="source_page" value="seo-prosuvannia"', html)
        self.assertIn('data-modal="call-request-modal"', html)
        self.assertIn('Часті питання про SEO-просування', html)
        self.assertNotIn('Google Shopping</h2>', html)
        self.assertNotIn('Скрін кабінету', html)

    def test_ru_en_are_translated(self):
        cases = (
            ('/ru/seo-prosuvannia/', 'SEO-продвижение сайта', 'от 150 €'),
            ('/en/seo-prosuvannia/', 'Website SEO', 'from €150'),
        )
        for url, h1, price in cases:
            with self.subTest(url=url):
                html = self._html(url)
                self.assertRegex(html, r'<h1[^>]*>\s*' + re.escape(h1) + r'\s*</h1>')
                self.assertIn(price, html)
                main = html[html.index('<main'):html.index('</main>')] if '<main' in html else html
                for uk in ('Кому підходить', 'Звіти й гарантії', 'Часті питання про SEO', 'від [HOLD]'):  # ціни SEO задані, [HOLD] на сторінці немає
                    self.assertNotIn(uk, main)

    def test_canonical_and_hreflang_per_language(self):
        for url in ('/seo-prosuvannia/', '/ru/seo-prosuvannia/', '/en/seo-prosuvannia/'):
            with self.subTest(url=url):
                html = self._html(url)
                self.assertIn(f'<link rel="canonical" href="{SITE}{url}">', html)
                self.assertNotIn('noindex', re.findall(r'<meta name="robots"[^>]*>', html)[0])
                for lang, path in (('uk', '/seo-prosuvannia/'), ('ru', '/ru/seo-prosuvannia/'), ('en', '/en/seo-prosuvannia/')):
                    self.assertRegex(html, r'<link rel="alternate" hreflang="' + lang + r'[^"]*" href="' + re.escape(SITE + path) + '"')

    def test_faq_schema_has_only_answered_questions(self):
        for url in ('/seo-prosuvannia/', '/ru/seo-prosuvannia/', '/en/seo-prosuvannia/'):
            with self.subTest(url=url):
                html = self._html(url)
                blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
                faq = [json.loads(b) for b in blocks if '"FAQPage"' in b]
                self.assertEqual(len(faq), 1)
                for q in faq[0]['mainEntity']:
                    self.assertNotIn('[HOLD]', q['acceptedAnswer']['text'])

    def test_kontekstna_and_menu_link_in_all_languages(self):
        for prefix in ('', '/ru', '/en'):
            with self.subTest(prefix=prefix):
                html = self._html(f'{prefix}/kontekstna-reklama/')
                self.assertGreaterEqual(html.count(f'href="{prefix}/seo-prosuvannia/"'), 3)

    def test_mobile_order_wrapper(self):
        html = self._html(self.url)
        swap = html[html.index('class="pl-seo-swap"'):]
        self.assertLess(swap.index('pl-seo-clear'), swap.index('seo-price-title'))

    def test_in_sitemap_all_languages(self):
        xml = self._html('/sitemap.xml')
        for path in ('/seo-prosuvannia/', '/ru/seo-prosuvannia/', '/en/seo-prosuvannia/'):
            self.assertIn(SITE + path, xml)


class SeoProsuvanniaTzTests(TestCase):
    """Правки за ТЗ: квіз, FAQ, ціни в одному місці, перемикач валюти."""

    url = '/seo-prosuvannia/'

    def _html(self, url):
        resp = self.client.get(url, secure=True, HTTP_HOST=HOST)
        self.assertEqual(resp.status_code, 200, url)
        return resp.content.decode()

    def test_quiz_has_tz_questions_and_site_note(self):
        html = self._html(self.url)
        for text in ('Який у вас сайт?', 'Де ваші клієнти?', 'Що вже робили з SEO?',
                     'Що для вас найважливіше?', 'Коли вам потрібен результат?', 'Заявки потрібні якнайшвидше', 'Поки що порівнюємо варіанти',
                     'Займалися, але позиції впали'):
            self.assertIn(text, html)
        self.assertNotIn('Що потрібно рекламувати?', html)
        self.assertEqual(html.count('data-step="'), 6)
        self.assertIn('data-kr-prefix="SEO-просування"', html)
        self.assertRegex(html, r'data-kr-site-note data-kr-note-name="q1" data-kr-note-values="none" hidden>Можемо створити сайт одразу з урахуванням SEO\.')

    def test_faq_answers_from_tz(self):
        html = self._html(self.url)
        self.assertEqual(html.count('[HOLD]'), 0)  # ціни SEO задані в apps/core/page_prices.py
        self.assertIn('Ні. Ніхто не може гарантувати перше місце в Google', html)
        self.assertIn('Гарантій потрапляння у відповіді ШІ немає', html)
        self.assertIn('Ведення SEO коштує від 200 € на місяць', html)

    def test_faq_schema_excludes_hold_question_until_price_set(self):
        def schema(html):
            blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
            return json.loads([b for b in blocks if '"FAQPage"' in b][0])['mainEntity']

        html = self._html(self.url)
        self.assertEqual(len(schema(html)), 9)  # ціна ведення задана — питання з ціною в schema
        self.assertIn('Ведення SEO коштує від 200 € на місяць', html)
        with mock.patch.object(page_prices, 'SEO_MANAGE_EUR', 250), mock.patch.object(page_prices, 'SEO_AUDIT_EUR', 300):
            html = self._html(self.url)
            self.assertEqual(len(schema(html)), 9)
            self.assertIn('Ведення SEO коштує від 250 € на місяць', html)
            self.assertNotIn('[HOLD]', html[html.index('<main'):html.index('</main>')])

        with mock.patch.object(page_prices, 'SEO_MANAGE_EUR', None):
            self.assertEqual(len(schema(self._html(self.url))), 8)

    def test_prices_live_in_one_place_and_switch_currency(self):
        html = self._html(self.url)
        self.assertIn('id="fx-seo-audit"', html)
        self.assertIn('id="fx-seo-manage"', html)
        self.assertIn('id="fx-switch-seo"', html)
        with mock.patch.object(page_prices, 'SEO_AUDIT_EUR', 300):
            self.assertIn('від 300 €', self._html(self.url))
        resp = self.client.post('/i18n/set_currency/', {'currency': 'EUR', 'region': 'seo', 'next': self.url},
                                HTTP_HX_REQUEST='true', secure=True, HTTP_HOST=HOST)
        self.assertEqual(resp.status_code, 200)
        body = resp.content.decode()
        for token in ('id="fx-seo-audit"', 'id="fx-seo-manage"', 'id="fx-seo-faq-q1"', 'id="fx-switch-seo"'):
            self.assertIn(token, body)

    def test_mix_block_matches_tz(self):
        html = self._html(self.url)
        mix = html[html.index('id="seo-mix-title"'):]
        mix = mix[:mix.index('</section>')]
        self.assertIn('Поєднуємо обидва канали й показуємо заявки в одному звіті', mix)
        self.assertNotIn('Детальніше', mix)
        self.assertIn('Контекстна реклама', mix)

    def test_hero_theses_in_tz_order(self):
        html = self._html(self.url)
        hero = html[html.index('id="seo-hero-title"'):]
        order = [hero.index(s) for s in ('Звіт зі Search Console і GA4', 'Лише чесні прогнози', 'Безкоштовна консультація перед стартом')]
        self.assertEqual(order, sorted(order))

    def test_no_dead_classes_and_balanced_scripts(self):
        for url in ('/seo-prosuvannia/', '/ru/seo-prosuvannia/', '/en/seo-prosuvannia/'):
            html = self._html(url)
            for dead in ('pl-seo-body', 'pl-seo-price"', 'pl-kr-price__sum'):
                self.assertNotIn(dead, html)
            self.assertEqual(len(re.findall(r'<script\b', html)), html.count('</script>'), url)

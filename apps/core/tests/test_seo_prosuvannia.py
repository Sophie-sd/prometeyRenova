"""/seo-prosuvannia/ — посадкова SEO-просування (uk, ru, en)."""
import json
import re

from django.test import TestCase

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
        self.assertRegex(html, r'<h1[^>]*>\s*SEO-просування сайту в Україні\s*</h1>')
        self.assertIn('name="source_page" value="seo-prosuvannia"', html)
        self.assertIn('data-modal="call-request-modal"', html)
        self.assertIn('Часті питання про SEO-просування', html)
        self.assertNotIn('Google Shopping</h2>', html)
        self.assertNotIn('Скрін кабінету', html)

    def test_ru_en_are_translated(self):
        cases = (
            ('/ru/seo-prosuvannia/', 'SEO-продвижение сайта в Украине', 'от [HOLD] €'),
            ('/en/seo-prosuvannia/', 'SEO promotion for websites in Ukraine', 'from [HOLD] €'),
        )
        for url, h1, price in cases:
            with self.subTest(url=url):
                html = self._html(url)
                self.assertRegex(html, r'<h1[^>]*>\s*' + re.escape(h1) + r'\s*</h1>')
                self.assertIn(price, html)
                main = html[html.index('<main'):html.index('</main>')] if '<main' in html else html
                for uk in ('Кому підходить', 'Звіти й гарантії', 'Часті питання про SEO', 'від [HOLD]'):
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
        self.assertLess(swap.index('pl-seo-clear'), swap.index('pl-seo-price'))

    def test_in_sitemap_all_languages(self):
        xml = self._html('/sitemap.xml')
        for path in ('/seo-prosuvannia/', '/ru/seo-prosuvannia/', '/en/seo-prosuvannia/'):
            self.assertIn(SITE + path, xml)

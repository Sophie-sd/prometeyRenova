"""/seo-prosuvannia/ — посадкова SEO-просування (лише uk)."""
import json
import re

from django.test import TestCase


class SeoProsuvanniaPageTests(TestCase):
    url = '/seo-prosuvannia/'

    def test_page_ok_with_h1(self):
        resp = self.client.get(self.url, secure=True, HTTP_HOST='www.prometeylabs.com')
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode()
        self.assertRegex(html, r'<h1[^>]*>\s*SEO-просування сайту в Україні\s*</h1>')
        self.assertIn('name="source_page" value="seo-prosuvannia"', html)
        self.assertIn('data-modal="call-request-modal"', html)
        self.assertIn('Часті питання про SEO-просування', html)
        self.assertNotIn('Google Shopping</h2>', html)
        self.assertNotIn('Скрін кабінету', html)

    def test_faq_schema_has_only_answered_questions(self):
        resp = self.client.get(self.url, secure=True, HTTP_HOST='www.prometeylabs.com')
        html = resp.content.decode()
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        faq = [json.loads(b) for b in blocks if '"FAQPage"' in b]
        self.assertEqual(len(faq), 1)
        for q in faq[0]['mainEntity']:
            self.assertNotIn('[HOLD]', q['acceptedAnswer']['text'])

    def test_kontekstna_links_to_seo_only_in_uk(self):
        uk = self.client.get('/kontekstna-reklama/', secure=True, HTTP_HOST='www.prometeylabs.com').content.decode()
        self.assertIn('href="/seo-prosuvannia/"', uk)
        ru = self.client.get('/ru/kontekstna-reklama/', secure=True, HTTP_HOST='www.prometeylabs.com').content.decode()
        self.assertNotIn('seo-prosuvannia', ru)

    def test_in_sitemap_uk_only(self):
        xml = self.client.get('/sitemap.xml', secure=True, HTTP_HOST='www.prometeylabs.com').content.decode()
        self.assertIn('https://www.prometeylabs.com/seo-prosuvannia/', xml)
        self.assertNotIn('/ru/seo-prosuvannia/', xml)
        self.assertNotIn('/en/seo-prosuvannia/', xml)

import importlib
import json

from django.test import SimpleTestCase
from django.utils import translation
from django.utils.translation import gettext

from apps.blog.faq import extract_faq_pairs
from apps.blog.models import BlogPost
from apps.blog.views import blog_breadcrumb_ld, blog_faq_ld

_MIG = importlib.import_module('apps.blog.migrations.0006_article_cost_2026')


class FaqExtractTests(SimpleTestCase):
    def test_ignores_questions_outside_the_faq_heading(self):
        html = (
            '<h3>Не питання</h3><p>Ні.</p>'
            '<h2>Часті питання</h2>'
            '<h3>Одне?</h3><p>А.</p>'
            '<h3>Два?</h3><ul><li>Бета</li><li>Гама</li></ul>'
            '<h2>Інше</h2><h3>Чуже?</h3><p>Ні.</p>'
        )
        pairs = extract_faq_pairs(html)
        self.assertEqual([item['q'] for item in pairs], ['Одне?', 'Два?'])
        self.assertEqual(pairs[0]['a'], 'А.')
        self.assertEqual(pairs[1]['a'], 'Бета Гама')

    def test_three_languages_and_link_text(self):
        expected = {
            _MIG.HTML_UK: 'Скільки коштує найпростіший сайт?',
            _MIG.HTML_RU: 'Сколько стоит самый простой сайт?',
            _MIG.HTML_EN: 'How much does the simplest website cost?',
        }
        for html, first in expected.items():
            pairs = extract_faq_pairs(html)
            self.assertEqual(len(pairs), 4)
            self.assertEqual(pairs[0]['q'], first)
            self.assertNotIn('<', pairs[1]['a'])
        self.assertIn('створення інтернет-магазину.', extract_faq_pairs(_MIG.HTML_UK)[1]['a'])

    def test_faq_json_ld_needs_two_questions(self):
        post = BlogPost(
            title='T', slug='t', excerpt='e',
            content='<h2>Часті питання</h2><h3>Одне?</h3><p>Так.</p>',
            seo_title='s', seo_description='d', keywords='k',
        )
        self.assertEqual(blog_faq_ld(post), '')
        post.content = _MIG.HTML_UK
        data = json.loads(blog_faq_ld(post))
        self.assertEqual(data['@type'], 'FAQPage')
        self.assertEqual(len(data['mainEntity']), 4)
        self.assertEqual(data['mainEntity'][0]['name'], 'Скільки коштує найпростіший сайт?')
        self.assertNotIn('<', data['mainEntity'][1]['acceptedAnswer']['text'])

    def test_breadcrumb_uses_current_language_urls(self):
        post = BlogPost(
            title=_MIG.UK_H1, title_ru=_MIG.RU_H1, title_en=_MIG.EN_H1,
            slug=_MIG.SLUG, excerpt='e', content='<p>c</p>',
            seo_title='s', seo_description='d', keywords='k',
        )
        expected = {
            'uk': ('https://www.prometeylabs.com/', 'https://www.prometeylabs.com/blog/'),
            'ru': ('https://www.prometeylabs.com/ru/', 'https://www.prometeylabs.com/ru/blog/'),
            'en': ('https://www.prometeylabs.com/en/', 'https://www.prometeylabs.com/en/blog/'),
        }
        for lang, (home, blog) in expected.items():
            with translation.override(lang):
                data = json.loads(blog_breadcrumb_ld(post))
                items = data['itemListElement']
                self.assertEqual(data['@type'], 'BreadcrumbList')
                self.assertEqual(len(items), 3)
                self.assertEqual(items[0]['name'], gettext('Головна'))
                self.assertEqual(items[1]['name'], gettext('Блог'))
                self.assertEqual(items[0]['item'], home)
                self.assertEqual(items[1]['item'], blog)
                self.assertTrue(items[2]['item'].endswith('/' + _MIG.SLUG + '/'))
                self.assertTrue(items[2]['name'])

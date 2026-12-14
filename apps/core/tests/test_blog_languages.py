"""EN blog copies are indexable only when title_en and content_en are both filled."""
import re

from django.test import TestCase

from apps.blog.models import BlogPost
from apps.core.seo import blog_post_languages

SITE = 'https://www.prometeylabs.com'


def _post(slug, **kw):
    data = dict(
        title='Тест', slug=slug, excerpt='e', content='<p>c</p>',
        seo_title='s', seo_description='d', keywords='k', is_published=True,
    )
    data.update(kw)
    return BlogPost.objects.create(**data)


class BlogPostLanguagesTests(TestCase):
    def test_languages_require_both_title_and_body(self):
        bare = type('P', (), {})()
        self.assertEqual(blog_post_languages(bare), ('uk',))
        ru_only_title = type('P', (), {'title_ru': 'Ру', 'content_ru': '  ', 'title_en': '', 'content_en': ''})()
        self.assertEqual(blog_post_languages(ru_only_title), ('uk',))
        both = type('P', (), {
            'title_ru': 'Ру', 'content_ru': 'текст',
            'title_en': 'En', 'content_en': '<p>body</p>',
        })()
        self.assertEqual(blog_post_languages(both), ('uk', 'ru', 'en'))

    def test_filled_en_is_indexed_and_in_sitemap(self):
        _post(
            'full-post',
            title_ru='Русский заголовок',
            content_ru='<p>Русский текст</p>',
            title_en='English title',
            content_en='<p>English body</p>',
            meta_title_en='English meta title',
            meta_description_en='English meta description for the article page.',
        )
        for path in ('/blog/full-post/', '/ru/blog/full-post/', '/en/blog/full-post/'):
            html = self.client.get(path).content.decode()
            robots = re.findall(r'<meta name="robots" content="([^"]+)"', html)
            alternates = dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', html))
            self.assertEqual(robots, ['index, follow'], path)
            self.assertEqual(alternates['x-default'], alternates['uk'])
            self.assertEqual(alternates['en'], SITE + '/en/blog/full-post/')
            self.assertEqual(alternates['ru'], SITE + '/ru/blog/full-post/')
        en_html = self.client.get('/en/blog/full-post/').content.decode()
        self.assertIn('<title>English meta title</title>', en_html)
        self.assertIn('English meta description for the article page.', en_html)
        sitemap = self.client.get('/sitemap.xml').content.decode()
        for path in ('/blog/full-post/', '/ru/blog/full-post/', '/en/blog/full-post/'):
            self.assertIn(SITE + path, sitemap)

    def test_empty_en_stays_out_of_sitemap(self):
        _post('uk-only')
        sitemap = self.client.get('/sitemap.xml').content.decode()
        self.assertIn(SITE + '/blog/uk-only/', sitemap)
        self.assertNotIn(SITE + '/en/blog/uk-only/', sitemap)
        self.assertNotIn(SITE + '/ru/blog/uk-only/', sitemap)
        robots = re.findall(
            r'<meta name="robots" content="([^"]+)"',
            self.client.get('/en/blog/uk-only/').content.decode(),
        )
        self.assertEqual(robots, ['noindex, follow'])

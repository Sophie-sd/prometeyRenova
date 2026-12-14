from django.test import SimpleTestCase
from django.utils import translation

from apps.blog.models import BlogPost


class LocalizedMetaTests(SimpleTestCase):
    def setUp(self):
        self.post = BlogPost(
            title='UA H1',
            title_ru='RU H1',
            title_en='EN H1',
            excerpt='UA lead',
            excerpt_ru='RU lead',
            excerpt_en='EN lead',
            content='ua',
            content_ru='ru',
            content_en='en',
            meta_title='UA meta',
            meta_title_ru='',
            meta_title_en='EN meta',
            meta_description='UA desc',
            meta_description_ru='',
            meta_description_en='',
            keywords='ua, keys',
            keywords_ru='',
            keywords_en='en, keys',
        )

    def test_title_excerpt_keywords_follow_language(self):
        with translation.override('en'):
            self.assertEqual(self.post.get_localized_title(), 'EN H1')
            self.assertEqual(self.post.get_localized_excerpt(), 'EN lead')
            self.assertEqual(self.post.get_localized_keywords(), 'en, keys')
        with translation.override('ru'):
            self.assertEqual(self.post.get_localized_title(), 'RU H1')
            self.assertEqual(self.post.get_localized_keywords(), 'ua, keys')
        with translation.override('uk'):
            self.assertEqual(self.post.get_localized_title(), 'UA H1')

    def test_meta_falls_back_to_uk_then_title(self):
        with translation.override('ru'):
            self.assertEqual(self.post.get_localized_meta_title(), 'UA meta')
            self.assertEqual(self.post.get_localized_meta_description(), 'UA desc')
        with translation.override('en'):
            self.assertEqual(self.post.get_localized_meta_title(), 'EN meta')
            self.assertEqual(self.post.get_localized_meta_description(), 'UA desc')
        self.post.meta_title = ''
        self.post.meta_title_en = ''
        self.post.meta_description = ''
        with translation.override('en'):
            self.assertEqual(self.post.get_localized_meta_title(), 'EN H1')
            self.assertEqual(self.post.get_localized_meta_description(), 'EN lead')
        with translation.override('uk'):
            self.assertEqual(self.post.get_localized_meta_title(), 'UA H1')
            self.assertEqual(self.post.get_localized_meta_description(), 'UA lead')

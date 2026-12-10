"""Data migration blog.0006. Not executed by the agent; Sophie runs the suite."""
import importlib

from django.apps import apps
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TestCase, TransactionTestCase

from apps.blog.models import BlogPost

mig = importlib.import_module('apps.blog.migrations.0006_article_cost_2026')

WARRANTY_UK = (
    'На всі наші сайти й продукти діє гарантія на код. Якщо після запуску виявиться помилка '
    'в коді або функція з ТЗ працює не так, як погоджено, ми безкоштовно її виправимо. '
    'Нові функції та зміни дизайну обговорюємо окремо.'
)
FORBIDDEN = (
    '90 днів', '90 дней', '90-day', 'пожиттєва', 'пожизненная', 'lifetime', '51 відгук',
)


class ArticleCostCopyTests(TestCase):
    def test_meta_lengths_warranty_and_forbidden_phrases(self):
        self.assertEqual(len(mig.UK_META_TITLE), 54)
        self.assertEqual(len(mig.RU_META_TITLE), 53)
        self.assertEqual(len(mig.EN_META_TITLE), 60)
        self.assertEqual(len(mig.UK_DESCRIPTION), 156)
        self.assertEqual(len(mig.RU_DESCRIPTION), 153)
        self.assertEqual(len(mig.EN_DESCRIPTION), 160)
        self.assertLessEqual(len(mig.UK_H1), 200)
        self.assertLessEqual(len(mig.EN_H1), 200)
        blob = mig.HTML_UK + mig.HTML_RU + mig.HTML_EN
        self.assertIn(WARRANTY_UK, mig.HTML_UK)
        self.assertIn('гарантия на код', mig.HTML_RU)
        self.assertIn('code warranty', mig.HTML_EN)
        self.assertNotIn('<h1', blob)
        self.assertNotIn(mig.OLD_MARKER, blob)
        for phrase in FORBIDDEN:
            self.assertNotIn(phrase, blob)

    def test_migration_creates_the_article_and_second_run_is_idle(self):
        post = BlogPost.objects.get(slug=mig.SLUG)
        self.assertEqual(post.content, mig.HTML_UK)
        self.assertEqual(post.content_ru, mig.HTML_RU)
        self.assertEqual(post.content_en, mig.HTML_EN)
        self.assertEqual(post.title, mig.UK_H1)
        self.assertEqual(post.meta_title, mig.UK_META_TITLE)
        self.assertEqual(post.og_title, mig.UK_META_TITLE)
        self.assertEqual(post.seo_title, mig.UK_META_TITLE)
        self.assertEqual(post.excerpt, mig.UK_DESCRIPTION)
        self.assertEqual(post.keywords, '')
        self.assertEqual(post.keywords_en, '')
        self.assertEqual(post.reading_time, 4)
        self.assertEqual(post.created_at, mig.PUBLISHED_AT)
        self.assertTrue(post.is_published)
        self.assertEqual(post.category, 'web-development')
        stamp = post.updated_at
        mig.forwards(apps, None)
        post.refresh_from_db()
        self.assertEqual(post.updated_at, stamp)
        self.assertEqual(post.content, mig.HTML_UK)

    def test_marker_rewrites_and_keeps_created_at_and_custom_meta(self):
        post = BlogPost.objects.get(slug=mig.SLUG)
        created = post.created_at
        BlogPost.objects.filter(pk=post.pk).update(
            content='Передмова. Реальні ціни станом на кінець 2024. Далі.',
            content_ru='',
            content_en='',
            meta_title_ru='',
            meta_title_en='Custom EN meta',
            reading_time=10,
            keywords='старі',
        )
        mig.forwards(apps, None)
        post.refresh_from_db()
        self.assertEqual(post.content, mig.HTML_UK)
        self.assertEqual(post.content_ru, mig.HTML_RU)
        self.assertEqual(post.content_en, mig.HTML_EN)
        self.assertEqual(post.keywords, '')
        self.assertEqual(post.meta_title_ru, mig.RU_META_TITLE)
        self.assertEqual(post.meta_title_en, 'Custom EN meta')
        self.assertEqual(post.created_at, created)
        self.assertEqual(post.reading_time, 4)

    def test_admin_edit_and_other_posts_are_kept(self):
        post = BlogPost.objects.get(slug=mig.SLUG)
        BlogPost.objects.filter(pk=post.pk).update(
            content='Ручний текст без маркера',
            content_ru='Ручной текст',
            content_en='Manual english',
        )
        other = BlogPost.objects.create(
            title='Інша', slug='insha-stattia', excerpt='e',
            content='Реальні ціни станом на кінець 2024',
            seo_title='s', seo_description='d', keywords='k',
        )
        mig.forwards(apps, None)
        post.refresh_from_db()
        other.refresh_from_db()
        self.assertEqual(post.content, 'Ручний текст без маркера')
        self.assertEqual(post.content_ru, 'Ручной текст')
        self.assertEqual(post.content_en, 'Manual english')
        self.assertEqual(other.content, 'Реальні ціни станом на кінець 2024')
        self.assertEqual(other.title_en, '')

    def test_ru_marker_updates_only_ru_when_uk_was_edited(self):
        post = BlogPost.objects.get(slug=mig.SLUG)
        BlogPost.objects.filter(pk=post.pk).update(
            content='Ручний uk',
            content_ru='старі Реальні ціни станом на кінець 2024',
        )
        mig.forwards(apps, None)
        post.refresh_from_db()
        self.assertEqual(post.content, 'Ручний uk')
        self.assertEqual(post.content_ru, mig.HTML_RU)
        self.assertEqual(post.title_ru, mig.RU_H1)

    def test_recreate_when_missing_sets_published_date(self):
        BlogPost.objects.filter(slug=mig.SLUG).delete()
        mig.forwards(apps, None)
        post = BlogPost.objects.get(slug=mig.SLUG)
        self.assertEqual(post.created_at, mig.PUBLISHED_AT)
        self.assertEqual(post.content_en, mig.HTML_EN)
        self.assertTrue(post.is_published)
        self.assertEqual(post.category, 'web-development')
        mig.backwards(apps, None)
        post.refresh_from_db()
        self.assertEqual(post.content, mig.HTML_UK)


class ArticleCostExecutorTests(TransactionTestCase):
    """0006 applied by MigrationExecutor, the same path as manage.py migrate."""

    def _migrate(self, name):
        executor = MigrationExecutor(connection)
        executor.migrate([('blog', name)])

    def test_migrate_creates_article_when_missing(self):
        self._migrate('0005_blogpost_en_and_meta_i18n_fields')
        BlogPost.objects.filter(slug=mig.SLUG).delete()
        self._migrate('0006_article_cost_2026')
        post = BlogPost.objects.get(slug=mig.SLUG)
        self.assertEqual(post.content, mig.HTML_UK)
        self.assertEqual(post.title, mig.UK_H1)
        self.assertEqual(post.content_ru, mig.HTML_RU)
        self.assertEqual(post.content_en, mig.HTML_EN)

    def test_migrate_rewrites_article_that_has_the_old_marker(self):
        self._migrate('0005_blogpost_en_and_meta_i18n_fields')
        BlogPost.objects.filter(slug=mig.SLUG).delete()
        BlogPost.objects.create(
            title='Стара',
            slug=mig.SLUG,
            excerpt='старий',
            content='Передмова. Реальні ціни станом на кінець 2024.',
            seo_title='seo',
            seo_description='опис',
            keywords='старі',
            category='web-development',
            is_published=True,
        )
        self._migrate('0006_article_cost_2026')
        post = BlogPost.objects.get(slug=mig.SLUG)
        self.assertEqual(post.content, mig.HTML_UK)
        self.assertEqual(post.title, mig.UK_H1)
        self.assertNotIn(mig.OLD_MARKER, post.content)

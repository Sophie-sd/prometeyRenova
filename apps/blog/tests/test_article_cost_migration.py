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

    def test_missing_article_is_not_inserted(self):
        BlogPost.objects.filter(slug=mig.SLUG).delete()
        mig.forwards(apps, None)
        self.assertFalse(BlogPost.objects.filter(slug=mig.SLUG).exists())

    def test_second_run_does_not_touch_updated_at(self):
        post = _price_article(
            title=mig.UK_H1,
            excerpt=mig.UK_DESCRIPTION,
            content=mig.HTML_UK,
            content_ru=mig.HTML_RU,
            content_en=mig.HTML_EN,
            title_ru=mig.RU_H1,
            title_en=mig.EN_H1,
            keywords='',
            keywords_ru='',
            keywords_en='',
            meta_title_ru=mig.RU_META_TITLE,
            meta_description_ru=mig.RU_DESCRIPTION,
            meta_title_en=mig.EN_META_TITLE,
            meta_description_en=mig.EN_DESCRIPTION,
            reading_time=4,
        )
        stamp = post.updated_at
        mig.forwards(apps, None)
        post.refresh_from_db()
        self.assertEqual(post.updated_at, stamp)
        self.assertEqual(post.content, mig.HTML_UK)

    def test_marker_rewrites_and_keeps_created_at_and_custom_meta(self):
        post = _price_article(
            content='Передмова. Реальні ціни станом на кінець 2024. Далі.',
            content_ru='',
            content_en='',
            meta_title_ru='',
            meta_title_en='Custom EN meta',
            reading_time=10,
            keywords='старі',
        )
        created = post.created_at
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
        post = _price_article(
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
        post = _price_article(
            content='Ручний uk',
            content_ru='старі Реальні ціни станом на кінець 2024',
        )
        mig.forwards(apps, None)
        post.refresh_from_db()
        self.assertEqual(post.content, 'Ручний uk')
        self.assertEqual(post.content_ru, mig.HTML_RU)
        self.assertEqual(post.title_ru, mig.RU_H1)


def _price_article(**overrides):
    data = dict(
        title='Стара',
        slug=mig.SLUG,
        excerpt='старий',
        content='Передмова. Реальні ціни станом на кінець 2024.',
        seo_title='seo',
        seo_description='опис',
        keywords='старі',
        category='web-development',
        is_published=True,
        reading_time=10,
    )
    data.update(overrides)
    return BlogPost.objects.create(**data)


_EN_COLUMNS = ('title_en', 'excerpt_en', 'content_en', 'keywords_en')
_META_COLUMNS = (
    'meta_title_ru', 'meta_description_ru', 'meta_title_en', 'meta_description_en',
)


def _blog_columns():
    with connection.cursor() as cursor:
        description = connection.introspection.get_table_description(cursor, 'blog_blogpost')
    return {column.name for column in description}


class ArticleCostExecutorTests(TransactionTestCase):
    """0005/0006 applied by MigrationExecutor, the same path as manage.py migrate."""

    def _migrate(self, name):
        executor = MigrationExecutor(connection)
        executor.migrate([('blog', name)])

    def test_migrate_skips_when_article_missing(self):
        self._migrate('0005_blogpost_en_and_meta_i18n_fields')
        BlogPost.objects.filter(slug=mig.SLUG).delete()
        self._migrate('0006_article_cost_2026')
        self.assertFalse(BlogPost.objects.filter(slug=mig.SLUG).exists())

    def test_migrate_rewrites_article_that_has_the_old_marker(self):
        self._migrate('0005_blogpost_en_and_meta_i18n_fields')
        BlogPost.objects.filter(slug=mig.SLUG).delete()
        _price_article()
        self._migrate('0006_article_cost_2026')
        post = BlogPost.objects.get(slug=mig.SLUG)
        self.assertEqual(post.content, mig.HTML_UK)
        self.assertEqual(post.title, mig.UK_H1)
        self.assertNotIn(mig.OLD_MARKER, post.content)

    def test_0005_passes_when_en_columns_already_exist(self):
        self._migrate('0004_latin_blog_slugs')
        specs = {
            'title_en': 'varchar(200)',
            'keywords_en': 'varchar(255)',
            'excerpt_en': 'text',
            'content_en': 'text',
        }
        with connection.schema_editor() as schema_editor:
            existing = _blog_columns()
            quoted_table = schema_editor.quote_name('blog_blogpost')
            for name in _META_COLUMNS:
                if name in existing:
                    schema_editor.execute(
                        'ALTER TABLE %s DROP COLUMN %s'
                        % (quoted_table, schema_editor.quote_name(name))
                    )
            for name, column_type in specs.items():
                if name in existing:
                    continue
                schema_editor.execute(
                    'ALTER TABLE %s ADD COLUMN %s %s NOT NULL DEFAULT \'\''
                    % (quoted_table, schema_editor.quote_name(name), column_type)
                )
        before = _blog_columns()
        for name in _EN_COLUMNS:
            self.assertIn(name, before)
        for name in _META_COLUMNS:
            self.assertNotIn(name, before)
        self._migrate('0005_blogpost_en_and_meta_i18n_fields')
        after = _blog_columns()
        for name in _EN_COLUMNS + _META_COLUMNS:
            self.assertIn(name, after)

    def test_0005_adds_all_eight_columns_on_empty_table(self):
        self._migrate('0004_latin_blog_slugs')
        eight = _EN_COLUMNS + _META_COLUMNS
        with connection.schema_editor() as schema_editor:
            quoted_table = schema_editor.quote_name('blog_blogpost')
            existing = _blog_columns()
            for name in eight:
                if name not in existing:
                    continue
                schema_editor.execute(
                    'ALTER TABLE %s DROP COLUMN %s'
                    % (quoted_table, schema_editor.quote_name(name))
                )
        cleared = _blog_columns()
        for name in eight:
            self.assertNotIn(name, cleared)
        self._migrate('0005_blogpost_en_and_meta_i18n_fields')
        present = _blog_columns()
        for name in eight:
            self.assertIn(name, present)

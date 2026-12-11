"""Add EN body fields and RU/EN meta fields without failing if a column exists.

Production already has title_en, excerpt_en, content_en and keywords_en
(and the Czech *_cs columns) from a migration that is not in this repo.
state_operations still record all eight fields. database_operations add
only the columns that are missing, and on PostgreSQL set DEFAULT '' on
the existing NOT NULL *_cs columns so a UA insert does not violate them.
*_en columns that already exist are left untouched, including on reverse.
"""

from django.db import migrations, models

# Added by this migration on every database. Safe to drop on reverse.
_META_COLUMNS = (
    'meta_description_en',
    'meta_description_ru',
    'meta_title_en',
    'meta_title_ru',
)
# Czech columns. Not part of this app's state. NOT NULL without a DB default
# on production, so an INSERT that omits them fails until they have DEFAULT ''.
_CS_COLUMNS = (
    'title_cs',
    'excerpt_cs',
    'content_cs',
    'keywords_cs',
)


def _new_fields():
    """Field instances for schema_editor.add_field. Same types as the model."""
    return (
        ('content_en', models.TextField(blank=True, default='')),
        ('excerpt_en', models.TextField(blank=True, default='', max_length=300)),
        ('keywords_en', models.CharField(blank=True, default='', max_length=255)),
        ('meta_description_en', models.CharField(blank=True, default='', max_length=160)),
        ('meta_description_ru', models.CharField(blank=True, default='', max_length=160)),
        ('meta_title_en', models.CharField(blank=True, default='', max_length=60)),
        ('meta_title_ru', models.CharField(blank=True, default='', max_length=60)),
        ('title_en', models.CharField(blank=True, default='', max_length=200)),
    )


def _column_names(schema_editor, table):
    introspection = schema_editor.connection.introspection
    with schema_editor.connection.cursor() as cursor:
        description = introspection.get_table_description(cursor, table)
    return {column.name for column in description}


def _add_column_sqlite(schema_editor, table, name, field):
    """ADD COLUMN without rebuilding the table.

    SQLite's schema_editor.add_field remakes blog_blogpost from the model
    state before this migration, so each call drops the column added by the
    previous call. Raw ALTER keeps every column.
    """
    schema_editor.execute(
        "ALTER TABLE %s ADD COLUMN %s %s NOT NULL DEFAULT ''"
        % (
            schema_editor.quote_name(table),
            schema_editor.quote_name(name),
            field.db_type(schema_editor.connection),
        )
    )


def add_missing_columns(apps, schema_editor):
    BlogPost = apps.get_model('blog', 'BlogPost')
    table = BlogPost._meta.db_table
    existing = _column_names(schema_editor, table)
    for name, field in _new_fields():
        if name in existing:
            continue
        field.set_attributes_from_name(name)
        if schema_editor.connection.vendor == 'postgresql':
            schema_editor.add_field(BlogPost, field)
        else:
            _add_column_sqlite(schema_editor, table, name, field)
    if schema_editor.connection.vendor != 'postgresql':
        return
    quoted_table = schema_editor.quote_name(table)
    for name in _CS_COLUMNS:
        if name not in existing:
            continue
        # Type and NOT NULL stay. Existing rows are not rewritten.
        schema_editor.execute(
            "ALTER TABLE %s ALTER COLUMN %s SET DEFAULT ''"
            % (quoted_table, schema_editor.quote_name(name))
        )


def drop_meta_columns(apps, schema_editor):
    """Drop only the four meta columns this migration introduced.

    *_en are not dropped: on production they pre-exist this migration.
    *_cs defaults are left in place.
    """
    BlogPost = apps.get_model('blog', 'BlogPost')
    table = BlogPost._meta.db_table
    existing = _column_names(schema_editor, table)
    quoted_table = schema_editor.quote_name(table)
    for name in _META_COLUMNS:
        if name not in existing:
            continue
        schema_editor.execute(
            'ALTER TABLE %s DROP COLUMN %s'
            % (quoted_table, schema_editor.quote_name(name))
        )


class Migration(migrations.Migration):

    dependencies = [
        ('blog', '0004_latin_blog_slugs'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.AddField(
                    model_name='blogpost',
                    name='content_en',
                    field=models.TextField(blank=True, default='', verbose_name='Контент (EN)'),
                ),
                migrations.AddField(
                    model_name='blogpost',
                    name='excerpt_en',
                    field=models.TextField(blank=True, default='', max_length=300, verbose_name='Короткий опис (EN)'),
                ),
                migrations.AddField(
                    model_name='blogpost',
                    name='keywords_en',
                    field=models.CharField(blank=True, default='', max_length=255, verbose_name='Ключові слова (EN)'),
                ),
                migrations.AddField(
                    model_name='blogpost',
                    name='meta_description_en',
                    field=models.CharField(blank=True, default='', max_length=160, verbose_name='Meta Description (EN)'),
                ),
                migrations.AddField(
                    model_name='blogpost',
                    name='meta_description_ru',
                    field=models.CharField(blank=True, default='', max_length=160, verbose_name='Meta Description (RU)'),
                ),
                migrations.AddField(
                    model_name='blogpost',
                    name='meta_title_en',
                    field=models.CharField(blank=True, default='', max_length=60, verbose_name='Meta Title (EN)'),
                ),
                migrations.AddField(
                    model_name='blogpost',
                    name='meta_title_ru',
                    field=models.CharField(blank=True, default='', max_length=60, verbose_name='Meta Title (RU)'),
                ),
                migrations.AddField(
                    model_name='blogpost',
                    name='title_en',
                    field=models.CharField(blank=True, default='', max_length=200, verbose_name='Заголовок (EN)'),
                ),
            ],
            database_operations=[
                migrations.RunPython(add_missing_columns, drop_meta_columns),
            ],
        ),
    ]

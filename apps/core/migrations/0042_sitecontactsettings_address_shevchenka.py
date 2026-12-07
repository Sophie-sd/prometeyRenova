from django.db import migrations, models

OLD_ADDRESS = 'Київ, бульвар Тараса Шевченка 46а'
NEW_ADDRESS = 'Київ, бульвар Тараса Шевченка, 46А, 01024'


def update_office_address(apps, schema_editor):
    SiteContactSettings = apps.get_model('core', 'SiteContactSettings')
    SiteContactSettings.objects.filter(address=OLD_ADDRESS).update(address=NEW_ADDRESS)


def restore_office_address(apps, schema_editor):
    SiteContactSettings = apps.get_model('core', 'SiteContactSettings')
    SiteContactSettings.objects.filter(address=NEW_ADDRESS).update(address=OLD_ADDRESS)


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0041_proposalheroimage'),
    ]

    operations = [
        migrations.AlterField(
            model_name='sitecontactsettings',
            name='address',
            field=models.CharField(default=NEW_ADDRESS, max_length=255, verbose_name='Адреса'),
        ),
        migrations.RunPython(update_office_address, restore_office_address),
    ]

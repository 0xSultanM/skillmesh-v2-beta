from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('docs', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='docsvisibilityconfig',
            name='is_public',
            field=models.BooleanField(default=True, help_text='Master ON/OFF switch for public /docs access.'),
        ),
        migrations.AlterField(
            model_name='docsvisibilityconfig',
            name='override_enabled',
            field=models.BooleanField(default=True, help_text='Bypass all schedule checks — always accessible.'),
        ),
    ]

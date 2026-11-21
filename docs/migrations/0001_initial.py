# Generated manually based on docs/models.py

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='DocsVisibilityConfig',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('is_public', models.BooleanField(default=False, help_text='Master ON/OFF switch for public /docs access.')),
                ('start_datetime', models.DateTimeField(blank=True, help_text='Publishing becomes active at this time.', null=True)),
                ('end_datetime', models.DateTimeField(blank=True, help_text='Publishing expires after this time.', null=True)),
                ('duration_hours', models.PositiveIntegerField(blank=True, help_text='Alternative: auto-calculate end time from start + duration.', null=True)),
                ('override_enabled', models.BooleanField(default=False, help_text='Bypass all schedule checks — always accessible.')),
                ('restricted_to_emails', models.TextField(blank=True, default='', help_text='Comma-separated email whitelist. Empty = no restriction.')),
                ('access_token', models.CharField(blank=True, default='', help_text='Optional token for URL-based access (?token=...).', max_length=128)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'verbose_name': 'Documentation Visibility',
                'verbose_name_plural': 'Documentation Visibility',
            },
        ),
        migrations.CreateModel(
            name='DocsSection',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200)),
                ('slug', models.SlugField(max_length=220, unique=True)),
                ('category', models.CharField(choices=[('pitch', 'YC Pitch Deck'), ('technical', 'Technical Documentation'), ('live', 'Live Data')], default='pitch', max_length=20)),
                ('content', models.TextField(help_text='HTML content. Use [LIVE_DATA:key] for live placeholders.')),
                ('summary', models.CharField(blank=True, default='', help_text='Short description for navigation and SEO.', max_length=500)),
                ('order', models.IntegerField(default=0, help_text='Lower numbers appear first.')),
                ('published', models.BooleanField(default=False, help_text='Only published sections appear publicly.')),
                ('live_data_source', models.CharField(blank=True, default='', help_text='e.g. user_metrics, feature_status, test_coverage', max_length=50)),
                ('icon', models.CharField(blank=True, default='', help_text='Emoji or icon identifier for navigation.', max_length=50)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'verbose_name': 'Documentation Section',
                'verbose_name_plural': 'Documentation Sections',
                'ordering': ['order', 'title'],
            },
        ),
        migrations.CreateModel(
            name='DocsSectionVersion',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('version', models.PositiveIntegerField()),
                ('content', models.TextField()),
                ('note', models.CharField(blank=True, default='', max_length=500)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('created_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
                ('section', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='versions', to='docs.docssection')),
            ],
            options={
                'ordering': ['-version'],
                'unique_together': {('section', 'version')},
            },
        ),
        migrations.CreateModel(
            name='TeamMember',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('full_name', models.CharField(max_length=200)),
                ('role', models.CharField(help_text='Role in the application.', max_length=200)),
                ('email', models.EmailField(blank=True, default='', max_length=254)),
                ('photo', models.ImageField(blank=True, default='', help_text='Square photo recommended. Auto-resized in UI.', upload_to='docs/team/')),
                ('bio', models.TextField(blank=True, default='', help_text='Short bio (optional).')),
                ('order', models.IntegerField(default=0)),
                ('active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'verbose_name': 'Team Member',
                'verbose_name_plural': 'Team Members',
                'ordering': ['order', 'full_name'],
            },
        ),
    ]

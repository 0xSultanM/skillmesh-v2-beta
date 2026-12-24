from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="AnalyzedDocument",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("kind", models.CharField(max_length=10, choices=[("job", "Job extraction"), ("profile", "Profile extraction")])),
                ("fingerprint", models.CharField(db_index=True, max_length=64)),
                ("payload", models.JSONField()),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.AddConstraint(
            model_name="analyzeddocument",
            constraint=models.UniqueConstraint(
                fields=("kind", "fingerprint"), name="analyzer_doc_kind_fp_uniq"
            ),
        ),
    ]

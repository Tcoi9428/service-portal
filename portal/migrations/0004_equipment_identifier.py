from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("portal", "0003_runtime_module"),
    ]

    operations = [
        migrations.AddField(
            model_name="equipment",
            name="equipment_identifier",
            field=models.CharField(
                blank=True,
                db_index=True,
                max_length=320,
                verbose_name="идентификатор техники",
            ),
        ),
    ]

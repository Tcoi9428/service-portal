from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("portal", "0004_equipment_identifier"),
    ]

    operations = [
        migrations.AlterUniqueTogether(
            name="operationlocation",
            unique_together={("repair_site", "enterprise", "title")},
        ),
    ]

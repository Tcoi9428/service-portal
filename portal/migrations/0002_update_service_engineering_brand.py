from django.db import migrations, models


def update_company_name(apps, schema_editor):
    PortalSetting = apps.get_model("portal", "PortalSetting")
    PortalSetting.objects.filter(company_name="ГорноСервис Инжиниринг").update(
        company_name="Сервис-Инжиниринг"
    )


def restore_company_name(apps, schema_editor):
    PortalSetting = apps.get_model("portal", "PortalSetting")
    PortalSetting.objects.filter(company_name="Сервис-Инжиниринг").update(
        company_name="ГорноСервис Инжиниринг"
    )


class Migration(migrations.Migration):
    dependencies = [
        ("portal", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="portalsetting",
            name="company_name",
            field=models.CharField(
                default="Сервис-Инжиниринг",
                max_length=180,
                verbose_name="название компании",
            ),
        ),
        migrations.RunPython(update_company_name, restore_company_name),
    ]

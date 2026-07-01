import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models
import django.utils.timezone


class Migration(migrations.Migration):
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("portal", "0002_update_service_engineering_brand"),
    ]

    operations = [
        migrations.CreateModel(
            name="Enterprise",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="создано")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="обновлено")),
                ("title", models.CharField(max_length=180, unique=True, verbose_name="предприятие собственник")),
                ("short_title", models.CharField(blank=True, max_length=80, verbose_name="краткое название")),
                ("is_active", models.BooleanField(default=True, verbose_name="активно")),
            ],
            options={
                "verbose_name": "предприятие",
                "verbose_name_plural": "предприятия",
                "ordering": ["title"],
            },
        ),
        migrations.CreateModel(
            name="RepairSite",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="создано")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="обновлено")),
                ("title", models.CharField(max_length=180, unique=True, verbose_name="ремонтный участок")),
                ("description", models.TextField(blank=True, verbose_name="описание")),
                ("is_active", models.BooleanField(default=True, verbose_name="активен")),
                (
                    "enterprise",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="repair_sites",
                        to="portal.enterprise",
                        verbose_name="предприятие",
                    ),
                ),
            ],
            options={
                "verbose_name": "ремонтный участок",
                "verbose_name_plural": "ремонтные участки",
                "ordering": ["title"],
            },
        ),
        migrations.CreateModel(
            name="OperationLocation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="создано")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="обновлено")),
                ("title", models.CharField(max_length=180, verbose_name="локация эксплуатации")),
                ("is_active", models.BooleanField(default=True, verbose_name="активна")),
                (
                    "enterprise",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="operation_locations",
                        to="portal.enterprise",
                        verbose_name="предприятие",
                    ),
                ),
                (
                    "repair_site",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="locations",
                        to="portal.repairsite",
                        verbose_name="ремонтный участок",
                    ),
                ),
            ],
            options={
                "verbose_name": "локация эксплуатации",
                "verbose_name_plural": "локации эксплуатации",
                "ordering": ["repair_site__title", "title"],
                "unique_together": {("repair_site", "title")},
            },
        ),
        migrations.CreateModel(
            name="UserSiteAccess",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                (
                    "user",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="site_access",
                        to=settings.AUTH_USER_MODEL,
                        verbose_name="пользователь",
                    ),
                ),
                (
                    "repair_sites",
                    models.ManyToManyField(blank=True, to="portal.repairsite", verbose_name="доступные участки"),
                ),
            ],
            options={
                "verbose_name": "доступ пользователя к участкам",
                "verbose_name_plural": "доступы пользователей к участкам",
            },
        ),
        migrations.CreateModel(
            name="Equipment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="создано")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="обновлено")),
                ("title", models.CharField(max_length=180, verbose_name="наименование техники")),
                ("factory_number", models.CharField(blank=True, max_length=120, verbose_name="заводской номер")),
                ("garage_number", models.CharField(blank=True, max_length=120, verbose_name="гаражный номер")),
                (
                    "warranty_status",
                    models.CharField(
                        choices=[("warranty", "гарантия"), ("no_warranty", "не гарантия")],
                        default="no_warranty",
                        max_length=20,
                        verbose_name="статус гарантии",
                    ),
                ),
                (
                    "last_meter_value",
                    models.DecimalField(
                        blank=True,
                        decimal_places=1,
                        max_digits=12,
                        null=True,
                        verbose_name="последнее значение наработки м/ч",
                    ),
                ),
                ("last_meter_date", models.DateField(blank=True, null=True, verbose_name="дата обновления наработки")),
                ("is_active", models.BooleanField(default=True, verbose_name="в эксплуатации")),
                (
                    "location",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="equipment",
                        to="portal.operationlocation",
                        verbose_name="локация эксплуатации",
                    ),
                ),
                (
                    "owner",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="equipment",
                        to="portal.enterprise",
                        verbose_name="предприятие собственник",
                    ),
                ),
            ],
            options={
                "verbose_name": "техника",
                "verbose_name_plural": "справочник техники",
                "ordering": ["location__title", "garage_number", "title"],
            },
        ),
        migrations.CreateModel(
            name="RuntimeEntry",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="создано")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="обновлено")),
                ("meter_date", models.DateField(verbose_name="дата наработки")),
                ("meter_value", models.DecimalField(decimal_places=1, max_digits=12, verbose_name="наработка м/ч")),
                ("entered_at", models.DateTimeField(default=django.utils.timezone.now, verbose_name="дата и время внесения")),
                ("comment", models.CharField(blank=True, max_length=240, verbose_name="комментарий")),
                (
                    "entered_by",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="runtime_entries_created",
                        to=settings.AUTH_USER_MODEL,
                        verbose_name="внес пользователь",
                    ),
                ),
                (
                    "equipment",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="runtime_entries",
                        to="portal.equipment",
                        verbose_name="техника",
                    ),
                ),
                (
                    "location",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="runtime_entries",
                        to="portal.operationlocation",
                        verbose_name="локация эксплуатации",
                    ),
                ),
                (
                    "repair_site",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="runtime_entries",
                        to="portal.repairsite",
                        verbose_name="ремонтный участок",
                    ),
                ),
                (
                    "updated_by",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="runtime_entries_updated",
                        to=settings.AUTH_USER_MODEL,
                        verbose_name="изменил пользователь",
                    ),
                ),
            ],
            options={
                "verbose_name": "наработка оборудования",
                "verbose_name_plural": "наработка оборудования",
                "ordering": ["-meter_date", "location__title", "equipment__garage_number"],
                "unique_together": {("equipment", "meter_date")},
            },
        ),
        migrations.AddField(
            model_name="employee",
            name="repair_site",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="employees",
                to="portal.repairsite",
                verbose_name="ремонтный участок",
            ),
        ),
        migrations.AddField(
            model_name="employee",
            name="user",
            field=models.OneToOneField(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="employee_profile",
                to=settings.AUTH_USER_MODEL,
                verbose_name="учетная запись",
            ),
        ),
    ]

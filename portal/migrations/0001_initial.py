# Generated manually for the initial portal schema.
import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Department",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="создано")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="обновлено")),
                ("title", models.CharField(max_length=160, verbose_name="подразделение")),
                ("description", models.TextField(blank=True, verbose_name="описание")),
                ("sort_order", models.PositiveIntegerField(default=100, verbose_name="порядок")),
            ],
            options={"verbose_name": "подразделение", "verbose_name_plural": "подразделения", "ordering": ["sort_order", "title"]},
        ),
        migrations.CreateModel(
            name="DocumentCategory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="создано")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="обновлено")),
                ("title", models.CharField(max_length=140, verbose_name="категория")),
                ("description", models.TextField(blank=True, verbose_name="описание")),
                ("sort_order", models.PositiveIntegerField(default=100, verbose_name="порядок")),
            ],
            options={"verbose_name": "категория документов", "verbose_name_plural": "категории документов", "ordering": ["sort_order", "title"]},
        ),
        migrations.CreateModel(
            name="GalleryAlbum",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="создано")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="обновлено")),
                ("title", models.CharField(max_length=180, verbose_name="альбом")),
                ("description", models.TextField(blank=True, verbose_name="описание")),
                ("cover", models.FileField(blank=True, upload_to="gallery/covers/", verbose_name="обложка")),
                ("is_visible", models.BooleanField(default=True, verbose_name="показывать")),
            ],
            options={"verbose_name": "альбом", "verbose_name_plural": "фотогалерея", "ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="NewsCategory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="создано")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="обновлено")),
                ("title", models.CharField(max_length=120, verbose_name="категория")),
                ("slug", models.SlugField(unique=True, verbose_name="slug")),
            ],
            options={"verbose_name": "категория новости", "verbose_name_plural": "категории новостей", "ordering": ["title"]},
        ),
        migrations.CreateModel(
            name="PortalSetting",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("company_name", models.CharField(default="Сервис-Инжиниринг", max_length=180, verbose_name="название компании")),
                ("tagline", models.CharField(default="Проектирование, сервис и ремонт шахтной спецтехники", max_length=240, verbose_name="слоган")),
                ("phone", models.CharField(blank=True, max_length=80, verbose_name="телефон")),
                ("email", models.EmailField(blank=True, max_length=254, verbose_name="email")),
                ("address", models.CharField(blank=True, max_length=240, verbose_name="адрес")),
            ],
            options={"verbose_name": "настройки портала", "verbose_name_plural": "настройки портала"},
        ),
        migrations.CreateModel(
            name="ServiceRequest",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="создано")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="обновлено")),
                ("contact_name", models.CharField(max_length=180, verbose_name="контактное лицо")),
                ("company", models.CharField(blank=True, max_length=180, verbose_name="организация")),
                ("phone", models.CharField(max_length=80, verbose_name="телефон")),
                ("email", models.EmailField(blank=True, max_length=254, verbose_name="email")),
                ("equipment", models.CharField(blank=True, max_length=180, verbose_name="техника")),
                ("message", models.TextField(verbose_name="описание запроса")),
                ("status", models.CharField(choices=[("new", "новая"), ("in_progress", "в работе"), ("done", "закрыта")], default="new", max_length=30, verbose_name="статус")),
            ],
            options={"verbose_name": "сервисная заявка", "verbose_name_plural": "сервисные заявки", "ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="UsefulLink",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="создано")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="обновлено")),
                ("title", models.CharField(max_length=180, verbose_name="название")),
                ("url", models.URLField(verbose_name="ссылка")),
                ("description", models.CharField(blank=True, max_length=260, verbose_name="описание")),
                ("icon", models.CharField(blank=True, max_length=40, verbose_name="иконка/код")),
                ("sort_order", models.PositiveIntegerField(default=100, verbose_name="порядок")),
                ("is_visible", models.BooleanField(default=True, verbose_name="показывать")),
            ],
            options={"verbose_name": "полезная ссылка", "verbose_name_plural": "полезные ссылки", "ordering": ["sort_order", "title"]},
        ),
        migrations.CreateModel(
            name="Employee",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="создано")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="обновлено")),
                ("full_name", models.CharField(max_length=180, verbose_name="ФИО")),
                ("position", models.CharField(max_length=180, verbose_name="должность")),
                ("email", models.EmailField(blank=True, max_length=254, verbose_name="email")),
                ("phone", models.CharField(blank=True, max_length=80, verbose_name="телефон")),
                ("extension", models.CharField(blank=True, max_length=30, verbose_name="внутренний номер")),
                ("office", models.CharField(blank=True, max_length=120, verbose_name="кабинет/участок")),
                ("photo", models.FileField(blank=True, upload_to="employees/", verbose_name="фото")),
                ("is_visible", models.BooleanField(default=True, verbose_name="показывать")),
                ("department", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to="portal.department", verbose_name="подразделение")),
            ],
            options={"verbose_name": "сотрудник", "verbose_name_plural": "сотрудники", "ordering": ["full_name"]},
        ),
        migrations.CreateModel(
            name="Document",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="создано")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="обновлено")),
                ("title", models.CharField(max_length=220, verbose_name="название")),
                ("description", models.TextField(blank=True, verbose_name="описание")),
                ("file", models.FileField(upload_to="documents/", verbose_name="файл")),
                ("version", models.CharField(blank=True, max_length=40, verbose_name="версия")),
                ("equipment_type", models.CharField(blank=True, max_length=160, verbose_name="тип техники")),
                ("is_public", models.BooleanField(default=True, verbose_name="показывать")),
                ("category", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to="portal.documentcategory", verbose_name="категория")),
            ],
            options={"verbose_name": "документ", "verbose_name_plural": "документы", "ordering": ["category__sort_order", "title"]},
        ),
        migrations.CreateModel(
            name="GalleryImage",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="создано")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="обновлено")),
                ("image", models.FileField(upload_to="gallery/", verbose_name="изображение")),
                ("caption", models.CharField(blank=True, max_length=220, verbose_name="подпись")),
                ("sort_order", models.PositiveIntegerField(default=100, verbose_name="порядок")),
                ("album", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="images", to="portal.galleryalbum", verbose_name="альбом")),
            ],
            options={"verbose_name": "фото", "verbose_name_plural": "фото", "ordering": ["sort_order", "created_at"]},
        ),
        migrations.CreateModel(
            name="NewsPost",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="создано")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="обновлено")),
                ("title", models.CharField(max_length=220, verbose_name="заголовок")),
                ("slug", models.SlugField(unique=True, verbose_name="slug")),
                ("summary", models.TextField(max_length=500, verbose_name="краткое описание")),
                ("body", models.TextField(verbose_name="текст")),
                ("cover", models.FileField(blank=True, upload_to="news/", verbose_name="обложка")),
                ("published_at", models.DateTimeField(default=django.utils.timezone.now, verbose_name="дата публикации")),
                ("is_published", models.BooleanField(default=True, verbose_name="опубликовано")),
                ("is_featured", models.BooleanField(default=False, verbose_name="важная новость")),
                ("category", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to="portal.newscategory", verbose_name="категория")),
            ],
            options={"verbose_name": "новость", "verbose_name_plural": "новости", "ordering": ["-published_at"]},
        ),
    ]

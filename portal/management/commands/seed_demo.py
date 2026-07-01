from django.core.management.base import BaseCommand
from django.utils import timezone

from portal.models import (
    Department,
    DocumentCategory,
    Employee,
    Enterprise,
    Equipment,
    NewsCategory,
    NewsPost,
    OperationLocation,
    PortalSetting,
    RepairSite,
    UsefulLink,
)


class Command(BaseCommand):
    help = "Creates demo content for the corporate portal."

    def handle(self, *args, **options):
        PortalSetting.objects.update_or_create(
            pk=1,
            defaults={
                "company_name": "Сервис-Инжиниринг",
                "tagline": "Проектирование, техническое обслуживание и ремонт шахтной спецтехники",
                "phone": "+7 (343) 000-00-00",
                "email": "service@example.ru",
                "address": "Екатеринбург, промышленная площадка",
            },
        )

        engineering, _ = Department.objects.get_or_create(
            title="Инженерно-конструкторский отдел",
            defaults={"description": "Проектирование узлов, модернизация и техническая документация.", "sort_order": 10},
        )
        service, _ = Department.objects.get_or_create(
            title="Сервисная служба",
            defaults={"description": "ТО, диагностика, выездные ремонты и дефектация.", "sort_order": 20},
        )
        supply, _ = Department.objects.get_or_create(
            title="Склад и снабжение",
            defaults={"description": "Запасные части, агрегаты и расходные материалы.", "sort_order": 30},
        )

        enterprise, _ = Enterprise.objects.get_or_create(
            title="Сервис-Инжиниринг",
            defaults={"short_title": "СИ"},
        )
        repair_site, _ = RepairSite.objects.get_or_create(
            title="Ремонтный участок №1",
            defaults={"enterprise": enterprise, "description": "Основной участок обслуживания техники."},
        )
        mine_location, _ = OperationLocation.objects.get_or_create(
            repair_site=repair_site,
            title="Шахта Северная",
            defaults={"enterprise": enterprise},
        )
        pit_location, _ = OperationLocation.objects.get_or_create(
            repair_site=repair_site,
            title="Карьер Восточный",
            defaults={"enterprise": enterprise},
        )
        equipment_items = [
            (mine_location, "Погрузочно-доставочная машина", "PD-001", "ZN-1001", "warranty", 1240.5),
            (mine_location, "Шахтный автосамосвал", "SA-014", "ZN-2031", "no_warranty", 3588.0),
            (pit_location, "Буровая установка", "BU-007", "ZN-3107", "warranty", 940.0),
        ]
        for location, title, garage_number, factory_number, warranty_status, last_meter_value in equipment_items:
            Equipment.objects.get_or_create(
                garage_number=garage_number,
                defaults={
                    "title": title,
                    "owner": enterprise,
                    "location": location,
                    "factory_number": factory_number,
                    "warranty_status": warranty_status,
                    "last_meter_value": last_meter_value,
                    "last_meter_date": timezone.localdate(),
                },
            )

        employees = [
            (engineering, "Алексей Морозов", "Главный конструктор", "101"),
            (service, "Ирина Волкова", "Руководитель сервисной службы", "205"),
            (service, "Дмитрий Соколов", "Инженер-диагност", "214"),
            (supply, "Наталья Орлова", "Специалист по снабжению", "310"),
        ]
        for department, name, position, extension in employees:
            Employee.objects.get_or_create(
                full_name=name,
                defaults={
                    "department": department,
                    "position": position,
                    "email": f"{name.split()[0].lower()}@example.ru",
                    "phone": "+7 (343) 000-00-00",
                    "extension": extension,
                    "office": "Административный корпус",
                },
            )

        category, _ = NewsCategory.objects.get_or_create(title="Производство", slug="production")
        news_items = [
            (
                "Запущен корпоративный портал инженерной службы",
                "Единая точка доступа к новостям, документам, контактам и сервисным материалам.",
                "Портал объединяет внутренние ресурсы компании и помогает быстрее находить техническую информацию.",
                True,
            ),
            (
                "Обновлены регламенты ТО для подземной техники",
                "В библиотеку добавлены актуальные чек-листы по плановому обслуживанию.",
                "Документы доступны сотрудникам сервисной службы и инженерного отдела через раздел документации.",
                False,
            ),
            (
                "Сформирован реестр критичных запасных частей",
                "Склад и снабжение подготовили перечень компонентов для сокращения простоев техники.",
                "Реестр будет использоваться при планировании ремонтов и технического обслуживания.",
                False,
            ),
        ]
        for index, (title, summary, body, featured) in enumerate(news_items):
            NewsPost.objects.get_or_create(
                slug=f"demo-news-{index + 1}",
                defaults={
                    "category": category,
                    "title": title,
                    "summary": summary,
                    "body": body,
                    "is_featured": featured,
                    "published_at": timezone.now(),
                },
            )

        links = [
            ("Заявки в сервис", "https://example.ru/service", "Регистрация и контроль сервисных обращений", "SR"),
            ("Каталог запасных частей", "https://example.ru/parts", "Поиск агрегатов, фильтров и расходных материалов", "PT"),
            ("Охрана труда", "https://example.ru/safety", "Инструкции, журналы и чек-листы безопасности", "HS"),
            ("Проектная документация", "https://example.ru/design", "Рабочие чертежи и технические требования", "DW"),
        ]
        for order, (title, url, description, icon) in enumerate(links, start=10):
            UsefulLink.objects.get_or_create(
                title=title,
                defaults={"url": url, "description": description, "icon": icon, "sort_order": order},
            )

        for order, title in enumerate(["Регламенты ТО", "Ремонтная документация", "Охрана труда", "Каталоги"], start=10):
            DocumentCategory.objects.get_or_create(title=title, defaults={"sort_order": order})

        self.stdout.write(self.style.SUCCESS("Demo content has been created."))

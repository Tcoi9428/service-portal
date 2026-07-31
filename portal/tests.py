from datetime import date
from decimal import Decimal
from io import BytesIO

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from openpyxl import load_workbook

from .models import (
    CompanyActivityLocation,
    Department,
    Employee,
    EngineeringActualFormat,
    EngineeringComplexityGroup,
    EngineeringComplexityCoefficient,
    EngineeringDocumentEntry,
    EngineeringDocumentKind,
    EngineeringDocumentKindPrice,
    EngineeringEmployeePerformanceAverage,
    EngineeringFormatCoefficient,
    EngineeringMonthlyCoefficient,
    EngineeringNoveltyGroup,
    EngineeringEmployeePerformanceCoefficient,
    EngineeringPerformanceCoefficient,
    EngineeringSpecialCondition,
    Enterprise,
    Equipment,
    OperationLocation,
    RepairSite,
    RuntimeEntry,
)


class PortalSmokeTests(TestCase):
    fixtures = []

    def test_public_pages_render(self):
        routes = [
            reverse("portal:home"),
            reverse("portal:about_service"),
            reverse("portal:engineering"),
            reverse("portal:news_list"),
            reverse("portal:documents"),
            reverse("portal:employee_directory"),
            reverse("portal:contractor_directory"),
            reverse("portal:gallery"),
            reverse("portal:links"),
        ]
        for route in routes:
            with self.subTest(route=route):
                response = self.client.get(route, HTTP_HOST="127.0.0.1")
                self.assertEqual(response.status_code, 200)

    def test_home_contains_static_hero(self):
        response = self.client.get(reverse("portal:home"), HTTP_HOST="127.0.0.1")
        self.assertContains(response, "hero-mining-service.png")
        self.assertContains(response, "portal/js/parallax.js")
        self.assertContains(response, "data-parallax-hero")

    def test_about_page_contains_active_activity_location(self):
        CompanyActivityLocation.objects.create(
            city="Кемерово",
            region="Кемеровская область",
            equipment_count=13,
            equipment_types="ПДМ, шахтные самосвалы",
            map_x=57.1,
            map_y=73.0,
            is_active=True,
        )
        CompanyActivityLocation.objects.create(
            city="Скрытая площадка",
            equipment_count=1,
            equipment_types="Тестовая техника",
            map_x=10,
            map_y=10,
            is_active=False,
        )

        response = self.client.get(reverse("portal:about_service"), HTTP_HOST="127.0.0.1")

        self.assertContains(response, "russia-map.png")
        self.assertContains(response, "Кемерово")
        self.assertContains(response, "13")
        self.assertContains(response, "ПДМ, шахтные самосвалы")
        self.assertNotContains(response, "Скрытая площадка")


    def test_service_page_contains_works_section(self):
        response = self.client.get(reverse("portal:about_service"), HTTP_HOST="127.0.0.1")

        self.assertContains(response, "Выполняемые работы")

    @override_settings(YANDEX_MAPS_API_KEY="test-key")
    def test_about_page_connects_yandex_map_when_api_key_exists(self):
        CompanyActivityLocation.objects.create(
            city="Test city",
            equipment_count=2,
            equipment_types="PDM",
            latitude=55.3909,
            longitude=86.0468,
            map_x=57.1,
            map_y=73.0,
        )

        response = self.client.get(reverse("portal:about_service"), HTTP_HOST="127.0.0.1")

        self.assertContains(response, "api-maps.yandex.ru/v3/")
        self.assertContains(response, "portal/js/activity_map.js")
        self.assertContains(response, "86.0468")

    def test_about_redirects_to_service_page(self):
        response = self.client.get(reverse("portal:about"), HTTP_HOST="127.0.0.1")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("portal:about_service"))

    def test_directory_redirects_to_employee_directory(self):
        response = self.client.get(reverse("portal:directory"), HTTP_HOST="127.0.0.1")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("portal:employee_directory"))

    def test_profile_requires_login(self):
        response = self.client.get(reverse("portal:profile"), HTTP_HOST="127.0.0.1")

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("portal:login"), response.url)

    def test_profile_renders_for_regular_user_without_admin_link(self):
        user = User.objects.create_user(username="employee", password="password1")
        self.client.force_login(user)

        response = self.client.get(reverse("portal:profile"), HTTP_HOST="127.0.0.1")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "profile-layout")
        self.assertNotContains(response, "/admin/")

    def test_profile_shows_admin_link_for_staff_user(self):
        user = User.objects.create_user(username="manager", password="password1", is_staff=True)
        self.client.force_login(user)

        response = self.client.get(reverse("portal:profile"), HTTP_HOST="127.0.0.1")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "/admin/")

    def test_engineering_documents_requires_engineering_department(self):
        user = User.objects.create_user(username="accountant", password="password1")
        department = Department.objects.create(title="Бухгалтерия")
        Employee.objects.create(user=user, department=department, full_name="Test User", position="User")
        self.client.force_login(user)

        response = self.client.get(reverse("portal:engineering_documents"), HTTP_HOST="127.0.0.1")

        self.assertEqual(response.status_code, 403)

    def test_engineering_documents_save_entry_for_engineering_department(self):
        user = User.objects.create_user(username="designer", password="password1")
        department = Department.objects.create(title="Инженерно-конструкторский отдел")
        Employee.objects.create(user=user, department=department, full_name="Designer User", position="Engineer")
        document_kind = EngineeringDocumentKind.objects.create(name="Assembly", weight=1, collection_format="A3")
        actual_format = EngineeringActualFormat.objects.create(name="A3", weight=1)
        novelty_group = EngineeringNoveltyGroup.objects.create(name="New", weight=1)
        complexity_group = EngineeringComplexityGroup.objects.create(name="Medium", weight=1)
        special_condition = EngineeringSpecialCondition.objects.create(name="None", weight=1)
        EngineeringFormatCoefficient.objects.update_or_create(
            collection_format="A3",
            actual_format="A3",
            defaults={"coefficient": Decimal("1.0000")},
        )
        EngineeringDocumentKindPrice.objects.create(document_kind=document_kind, price=Decimal("10.0000"))
        EngineeringComplexityCoefficient.objects.create(
            document_kind=document_kind,
            novelty_group=novelty_group,
            complexity_group=complexity_group,
            coefficient=Decimal("2.0000"),
        )
        EngineeringMonthlyCoefficient.objects.create(
            reporting_month=7,
            reporting_year=2026,
            stage_coefficient=Decimal("0.5000"),
            inflation_rate=Decimal("1.1250"),
        )
        self.client.force_login(user)

        response = self.client.post(
            reverse("portal:engineering_documents"),
            {
                "form-TOTAL_FORMS": "8",
                "form-INITIAL_FORMS": "0",
                "form-MIN_NUM_FORMS": "0",
                "form-MAX_NUM_FORMS": "1000",
                "form-0-drawing_name": "Frame drawing",
                "form-0-drawing_designation": "DRW-001",
                "form-0-special_condition": str(special_condition.id),
                "form-0-document_kind": str(document_kind.id),
                "form-0-actual_format": str(actual_format.id),
                "form-0-novelty_group": str(novelty_group.id),
                "form-0-complexity_group": str(complexity_group.id),
                "form-0-kl_quantity": "0,135",
            },
            HTTP_HOST="127.0.0.1",
        )

        self.assertEqual(response.status_code, 302)
        entry = EngineeringDocumentEntry.objects.get(drawing_designation="DRW-001")
        self.assertEqual(entry.inflation_rate, Decimal("1.1250"))
        self.assertEqual(entry.entered_by, user)
        self.assertEqual(entry.stage_coefficient, Decimal("0.5000"))
        self.assertEqual(entry.kl_quantity, Decimal("0.135"))
        self.assertEqual(entry.collection_format, "A3")
        self.assertEqual(entry.format_coefficient, Decimal("1.0000"))
        self.assertEqual(entry.special_condition_coefficient, Decimal("1.0000"))
        self.assertEqual(entry.document_kind_price, Decimal("10.0000"))
        self.assertEqual(entry.complexity_coefficient, Decimal("2.0000"))
        self.assertEqual(entry.calculated_total, Decimal("1.5188"))

    def test_engineering_documents_import_csv_returns_manual_fields(self):
        user = User.objects.create_user(username="importer", password="password1")
        department = Department.objects.create(title="Инженерно-конструкторский отдел")
        Employee.objects.create(user=user, department=department, full_name="Import User", position="Engineer")
        self.client.force_login(user)
        csv_content = (
            "Шаблон загрузки строк журнала регистрации КД;;;;;;;\n"
            "Заполняйте только эти колонки;;;;;;;\n"
            "Наименование чертежа;Обозначение чертежа;Особые условия;Тип КД;Фактический формат;Группа новизны;Группа сложности;Количество Кл.\n"
            "Frame drawing;DRW-002;None;Assembly;A3;New;Medium;0,5\n"
        ).encode("utf-8-sig")

        response = self.client.post(
            reverse("portal:engineering_documents_import"),
            {"file": SimpleUploadedFile("import.csv", csv_content, content_type="text/csv")},
            HTTP_HOST="127.0.0.1",
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(len(payload["rows"]), 1)
        self.assertEqual(payload["rows"][0]["drawing_name"], "Frame drawing")
        self.assertEqual(payload["rows"][0]["drawing_designation"], "DRW-002")
        self.assertEqual(payload["rows"][0]["kl_quantity"], "0,5")
        self.assertEqual(EngineeringDocumentEntry.objects.count(), 0)

    def test_engineering_manager_saves_employee_performance_coefficients(self):
        manager = User.objects.create_user(username="chief", password="password1")
        department = Department.objects.create(title="Инженерно-конструкторский отдел")
        Employee.objects.create(user=manager, department=department, full_name="Chief User", position="Начальник отдела")
        employee = Employee.objects.create(department=department, full_name="Designer User", position="Engineer")
        coefficient = EngineeringPerformanceCoefficient.objects.create(
            code="KPI",
            description="Quality coefficient",
            default_value=Decimal("1.0000"),
            is_active=True,
        )
        second_coefficient = EngineeringPerformanceCoefficient.objects.create(
            code="KTERM",
            description="Deadline coefficient",
            default_value=Decimal("1.0000"),
            is_active=True,
        )
        self.client.force_login(manager)

        response = self.client.post(
            reverse("portal:engineering_coefficients"),
            {
                "action": "employee_coefficients",
                "active_tab": "employees",
                "performance_month": "7",
                "performance_year": "2026",
                f"value-{employee.id}-{coefficient.id}": "1,25",
                f"value-{employee.id}-{second_coefficient.id}": "0,75",
            },
            HTTP_HOST="127.0.0.1",
        )

        self.assertEqual(response.status_code, 302)
        saved_value = EngineeringEmployeePerformanceCoefficient.objects.get(
            employee=employee,
            coefficient=coefficient,
            reporting_month=7,
            reporting_year=2026,
        )
        self.assertEqual(saved_value.value, Decimal("1.25"))
        saved_average = EngineeringEmployeePerformanceAverage.objects.get(
            employee=employee,
            reporting_month=7,
            reporting_year=2026,
        )
        self.assertEqual(saved_average.value, Decimal("1.0000"))

        response = self.client.get(reverse("portal:profile"), HTTP_HOST="127.0.0.1")

        self.assertContains(response, "Настройка показателей эффективности - Инжиниринг")

    def test_contractor_directory_renders_contacts(self):
        response = self.client.get(reverse("portal:contractor_directory"), HTTP_HOST="127.0.0.1")

        self.assertContains(response, "Контакты контрагентов")

    def test_engineering_page_contains_direction_cards(self):
        response = self.client.get(reverse("portal:engineering"), HTTP_HOST="127.0.0.1")

        self.assertContains(response, "Инжиниринг спецтехники")
        self.assertContains(response, "Наши направления")


class PasswordValidationTests(TestCase):
    def test_password_with_letters_and_digits_is_valid(self):
        validate_password("пароль1")

    def test_password_without_digit_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_password("пароль")

    def test_password_without_letter_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_password("123456")


class RuntimeExportTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(username="admin", password="admin1")
        owner = Enterprise.objects.create(title="Владелец")
        repair_site = RepairSite.objects.create(title="Участок №1")
        location = OperationLocation.objects.create(
            title="Шахта",
            repair_site=repair_site,
            enterprise=owner,
        )
        equipment = Equipment.objects.create(
            title="ПДМ-10",
            owner=owner,
            location=location,
            factory_number="0001",
            garage_number="10",
        )
        RuntimeEntry.objects.create(
            equipment=equipment,
            repair_site=repair_site,
            location=location,
            meter_date=date(2026, 7, 1),
            meter_value=Decimal("125.5"),
            entered_by=self.user,
        )

    def test_runtime_export_contains_filtered_entry(self):
        self.client.force_login(self.user)
        response = self.client.get(
            reverse("portal:runtime_export"),
            {"date_from": "2026-07-01", "date_to": "2026-07-31"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("runtime_2026-07-01_2026-07-31.xlsx", response["Content-Disposition"])
        workbook = load_workbook(BytesIO(response.content), read_only=True)
        rows = list(workbook["Наработка"].iter_rows(values_only=True))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][4:7], ("ПДМ-10", "0001", "10"))
        self.assertEqual(rows[1][9], 125.5)

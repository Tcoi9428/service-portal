from datetime import date
from decimal import Decimal
from io import BytesIO

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse
from openpyxl import load_workbook

from .models import CompanyActivityLocation, Enterprise, Equipment, OperationLocation, RepairSite, RuntimeEntry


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

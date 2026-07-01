from datetime import date
from decimal import Decimal
from io import BytesIO

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from openpyxl import load_workbook

from .models import Enterprise, Equipment, OperationLocation, RepairSite, RuntimeEntry


class PortalSmokeTests(TestCase):
    fixtures = []

    def test_public_pages_render(self):
        routes = [
            reverse("portal:home"),
            reverse("portal:news_list"),
            reverse("portal:documents"),
            reverse("portal:directory"),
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

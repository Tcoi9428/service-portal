from django.test import TestCase
from django.urls import reverse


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

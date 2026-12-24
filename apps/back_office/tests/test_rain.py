from django.test import Client, TestCase
from django.urls import reverse

from accounts.models import UserModel
from catalog.models import StorefrontSettings


class RainTests(TestCase):
    def setUp(self):
        self.staff = UserModel.objects.create_superuser("09121112341")
        self.customer = UserModel.objects.create_user("09121112342")
        self.settings_url = reverse("back_office:settings")
        self.home = reverse("home")

    def test_staff_toggle_applies_to_every_home_load_only(self):
        self.assertNotContains(self.client.get(self.home), "landing/rain.js")
        self.client.force_login(self.staff)
        response = self.client.post(self.settings_url, {"rain_enabled": "on"}, follow=True)
        self.assertContains(response, "بارش باران فعال شد")
        self.assertNotContains(response, "landing/rain.js")
        visitor = Client()
        for user in (None, self.customer):
            if user:
                visitor.force_login(user)
            for _ in range(2):
                self.assertContains(visitor.get(self.home), "landing/rain.js", count=1)
            self.assertNotContains(visitor.get(reverse("catalog:product-list")), "landing/rain.js")
        self.client.post(self.settings_url)
        self.assertNotContains(visitor.get(self.home), "landing/rain.js")
        self.assertEqual(StorefrontSettings.objects.count(), 1)

    def test_only_staff_with_csrf_can_change_setting(self):
        self.assertEqual(self.client.post(self.settings_url, {"rain_enabled": "on"}).status_code, 302)
        self.client.force_login(self.customer)
        self.assertEqual(self.client.post(self.settings_url, {"rain_enabled": "on"}).status_code, 403)
        csrf = Client(enforce_csrf_checks=True)
        csrf.force_login(self.staff)
        self.assertEqual(csrf.post(self.settings_url, {"rain_enabled": "on"}).status_code, 403)
        self.assertFalse(StorefrontSettings.rain_is_enabled())

from datetime import timedelta
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from accounts.models import UserModel
from .models import Award
from .scoring import reconcile
from .settlement import finalize, review_results
from .test_scoring import LeagueFixture


class DashboardTests(LeagueFixture, TestCase):
    def setUp(self):
        super().setUp()
        self.url = reverse("accounts:profile") + "?tab=league"
        self.client.force_login(self.user)

    def test_dashboard_privacy_and_authentication(self):
        self.assertContains(self.client.get(reverse("accounts:profile")), "باشگاه کافه‌ها")
        self.client.force_login(UserModel.objects.create_user("09121110000"))
        response = self.client.get(self.url + f"&season={self.entry.season_id}&all=1")
        self.assertContains(response, "عضویت تأییدشده")
        self.assertNotContains(response, "Cafe")
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 302)

    def test_live_and_final_private_results(self):
        clock = patch("django.utils.timezone.now", return_value=self.entry.season.ends_at)
        clock.start()
        self.addCleanup(clock.stop)
        reconcile(self.delivery(500000).pk)
        with patch("django.utils.timezone.now", return_value=self.start + timedelta(days=1)):
            response = self.client.get(self.url)
            self.assertContains(response, "data-end=")
            self.assertNotContains(response, "<table")
        review = review_results(self.user, self.entry.season_id)
        finalize(self.user, self.entry.season_id, reviewed_at=review.reviewed_at)
        response = self.client.get(self.url + "&history=1")
        self.assertContains(response, "نتیجه نهایی فصل")
        self.assertContains(response, "فروردین ۱۴۰۴")
        self.assertContains(response, "روی سکو")
        self.assertNotContains(response, "<table")
        self.assertEqual(Award.objects.count(), 2)

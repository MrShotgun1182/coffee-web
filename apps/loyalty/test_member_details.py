from datetime import timedelta

from django.test import TestCase
from django.urls import reverse

from accounts.models import CafeProfileModel, UserModel
from .member_details import member_details
from .models import Enrollment
from .scoring import reconcile
from .test_rewards import RewardFixture


class MemberDetailsTests(RewardFixture, TestCase):
    def test_mission_and_personal_history(self):
        order = self.earn()
        details = member_details(self.user, self.entry)
        mission = details["missions"][0]
        self.assertTrue(mission["current"])
        self.assertEqual(mission["achieved"], 1)
        self.assertEqual(mission["target"], 1)
        self.assertEqual(mission["start"], mission["end"])
        self.assertEqual(details["invitations"], {"verified": 0, "pending": 0})
        self.assertIn(self.entry.alias.hex, details["invite_path"])
        self.assertEqual(details["rewards"]["balances"][0]["value"], 25000)
        other = UserModel.objects.create_user("09121110000")
        self.assertFalse(member_details(other)["rewards"]["events"].exists())
        self.now.return_value += timedelta(days=1)
        order.status = "out_for_delivery"
        order.save()
        reconcile(order.pk)
        after = member_details(self.user, self.entry)
        self.assertFalse(after["missions"][0]["current"])
        self.assertEqual(after["missions"][0]["achieved"], 0)
        self.assertEqual([event["points"] for event in after["rewards"]["events"]], [-50, 50])
        self.assertEqual(after["rewards"]["balances"][0]["available"], 0)

    def test_explicit_enrollment_and_consent(self):
        member = UserModel.objects.create_user("09127770000", full_name="Owner")
        self.client.force_login(member)
        url = reverse("accounts:profile") + "?tab=league"
        data = {"action": "join_league", "season": str(self.entry.season_id)}
        self.client.post(url, data)
        self.assertEqual(member_details(member)["eligibility"]["status"], "incomplete")
        profile = CafeProfileModel.objects.create(user=member, name="New", mobile=member.mobile)
        self.assertFalse(Enrollment.objects.filter(profile=profile).exists())
        self.client.post(url, data)
        self.assertEqual(member_details(member)["eligibility"]["status"], "pending")
        data = {"action": "league_consent", "alias": self.entry.alias.hex, "show_name": "yes"}
        self.assertEqual(self.client.post(url, data).status_code, 403)
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(url, data).status_code, 302)
        self.entry.refresh_from_db()
        self.assertTrue(self.entry.show_name)

    def test_dashboard_renders_private_rewards_and_missions(self):
        order = self.earn()
        self.client.force_login(self.user)
        url = reverse("accounts:profile") + "?tab=league"
        page = self.client.get(url)
        self.assertContains(page, "مأموریت این هفته")
        self.assertContains(page, "۱ از ۱ دسته")
        self.assertContains(page, "۵۰ امتیاز قابل استفاده")
        self.assertContains(page, "۲۵٬۰۰۰ تومان تخفیف")
        self.assertContains(page, order.number)
        self.assertContains(page, self.entry.alias.hex)
        self.assertContains(page, "ریز امتیازهای لیگ")
        self.client.force_login(UserModel.objects.create_user("09125551112"))
        other = self.client.get(url)
        self.assertNotContains(other, order.number)
        self.assertNotContains(other, self.entry.alias.hex)
        self.assertNotContains(other, "۵۰ امتیاز قابل استفاده")
        self.assertContains(other, "تکمیل اطلاعات حساب")

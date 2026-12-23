from datetime import timedelta
from unittest.mock import patch

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management import call_command
from django.test import TestCase

from accounts.models import CafeProfileModel, UserModel
from .models import Audit, Contribution, DailyRank, Enrollment, Referral
from .referrals import bind_registration, invitation_counts, invitation_path, verify
from .scoring import progress, reconcile
from .standings import standings
from .test_scoring import LeagueFixture


class CompetitionTests(LeagueFixture, TestCase):
    def setUp(self):
        super().setUp()
        self.owner = self.user
        self.entry.cafe_key = "original"
        self.entry.save()
        self.season = self.entry.season
        clock = patch("django.utils.timezone.now", return_value=self.start)
        self.now = clock.start()
        self.addCleanup(clock.stop)

    def register(self):
        response = self.client.post(invitation_path(self.entry), {
            "mobile": "09123456789", "password": "Paper-Mill-Teapot-72!",
        })
        self.assertEqual(response.status_code, 302)
        referral = Referral.objects.get()
        self.user = referral.invitee
        self.user.full_name = "Customer"
        self.user.save()
        profile = self.user.cafe_profile
        profile.name = "New"
        profile.mobile = self.user.mobile
        profile.save()
        Enrollment.objects.create(profile=profile, season=self.season, approved_at=self.start, cafe_key="new")
        return referral

    def test_registration_verification_and_reversal(self):
        referral = self.register()
        self.assertEqual(invitation_counts(self.entry), {"pending": 1, "verified": 0})
        with self.assertRaises(PermissionDenied):
            verify(self.user, referral.pk)
        with self.assertRaises(ValidationError):
            verify(self.owner, referral.pk)
        order = self.delivery(200000)
        for _ in range(2):
            verify(self.owner, referral.pk)
        self.assertEqual(Audit.objects.filter(action="verified_referral").count(), 1)
        self.assertEqual(progress(self.entry)["components"]["referrals"], 300)
        order.status = "out_for_delivery"
        order.save()
        self.assertEqual(progress(self.entry)["components"]["referrals"], 0)

    def test_first_delivery_and_no_self_referral(self):
        with self.assertRaises(ValidationError):
            bind_registration(self.owner, self.entry.alias.hex)
        referral = self.register()
        self.delivery(1)
        self.delivery(300000, self.start + timedelta(days=1))
        with self.assertRaises(ValidationError):
            verify(self.owner, referral.pk)

    def add_member(self, n):
        self.user = UserModel.objects.create_user(f"091300000{n:02}")
        profile = CafeProfileModel.objects.create(user=self.user, name="Secret", mobile=self.user.mobile)
        entry = Enrollment.objects.create(
            profile=profile, season=self.season, approved_at=self.start, cafe_key=str(n),
        )
        reconcile(self.delivery(100000).pk)
        return entry

    def test_private_threshold_podium_gap_and_movement(self):
        reconcile(self.delivery(100000).pk)
        for n in range(1, 9):
            self.add_member(n)
        self.assertNotIn("rows", standings(self.owner, self.season))
        last = self.add_member(9)
        board = standings(self.user, self.season)
        self.assertEqual(board["rank"], 10)
        self.assertEqual(board["gap"], 1)
        self.assertEqual(board["podium"], board["rows"][:3])
        self.assertEqual(set(board["rows"][0]), {"name", "logo", "rank", "points"})
        self.assertNotIn("Secret", str(board["rows"]))
        self.now.return_value = self.start + timedelta(days=1)
        reconcile(self.delivery(1500000, self.now.return_value).pk)
        call_command("close_league_day")
        call_command("close_league_day")
        board = standings(self.user, self.season)
        self.assertEqual(DailyRank.objects.count(), 10)
        self.assertEqual(board["podium"][0]["name"], str(last))
        self.assertEqual(board["rows"][0]["movement"], 9)
        self.assertEqual(board["rank"], 1)
        Contribution.objects.filter(enrollment=last).delete()
        self.assertNotIn("rows", standings(self.owner, self.season))

    def test_invalid_code_and_second_inviter(self):
        other = self.add_member(5)
        self.assertIsNone(bind_registration(self.owner, "bad-code"))
        referral = self.register()
        rebound = bind_registration(self.user, other.alias.hex)
        self.assertEqual(rebound.pk, referral.pk)
        self.assertEqual(rebound.inviter, self.entry)
        self.assertEqual(Referral.objects.count(), 1)

    def test_league_tab_expansion(self):
        from django.urls import reverse

        self.client.force_login(self.owner)
        reconcile(self.delivery(100000).pk)
        for n in range(1, 10):
            self.add_member(n)
        url = reverse("accounts:profile") + "?tab=league"
        response = self.client.get(url)
        self.assertContains(response, "مشاهده هر ۱۰ کافه")
        self.assertContains(response, "<tr ", count=3)
        response = self.client.get(url + "&all=1")
        self.assertContains(response, "<tr ", count=10)
        self.assertNotContains(response, "Secret")
        self.assertContains(response, "(شما)")

from datetime import timedelta
from unittest.mock import patch

from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase

from accounts.models import UserModel
from .models import Audit, Award, Correction, Season
from .scoring import reconcile
from .settlement import award_history, finalize, retain_results, review_results
from .standings import standings
from .test_scoring import LeagueFixture


class SettlementTests(LeagueFixture, TestCase):
    def setUp(self):
        super().setUp()
        self.season = self.entry.season
        self.pk = self.season.pk
        self.order = self.delivery(500000)
        clock = patch("django.utils.timezone.now", return_value=self.season.ends_at)
        self.now = clock.start()
        self.addCleanup(clock.stop)

    def settle(self):
        review = review_results(self.user, self.pk)
        return finalize(self.user, self.pk, reviewed_at=review.reviewed_at)

    def test_requires_review_permissions_and_closed_period(self):
        other = UserModel.objects.create_user("09121110000")
        with self.assertRaises(PermissionDenied):
            review_results(other, self.pk)
        with self.assertRaises(ValidationError):
            finalize(self.user, self.pk, reviewed_at=None)
        self.now.return_value -= timedelta(seconds=1)
        with self.assertRaises(ValidationError):
            review_results(self.user, self.pk)

    def test_badges_retry_and_correction(self):
        for day in (1, 8, 15):
            self.delivery(500000, self.start + timedelta(days=day))
        final = self.settle()
        finalize(self.user, self.pk, reviewed_at=final.reviewed_at)
        self.assertCountEqual(award_history(self.user).values_list("kind", flat=True),
                              ["top_ten", "podium", "four_weeks"])
        self.assertEqual(Audit.objects.filter(action="finalized").count(), 1)
        original = standings(self.user, self.season)
        self.order.status = "out_for_delivery"
        self.order.save()
        for _ in range(2):
            reconcile(self.order.pk)
        correction = Correction.objects.get()
        self.assertNotEqual(correction.proposed, final.results)
        self.assertEqual(standings(self.user, self.season), original)
        retain_results(self.user, correction.pk, reason="Reviewed", proposed=correction.proposed)
        reconcile(self.order.pk)
        self.assertFalse(Correction.objects.filter(reviewed_at=None).exists())
        self.assertEqual(Award.objects.count(), 3)

    def test_stale_review(self):
        review = review_results(self.user, self.pk)
        self.order.status = "out_for_delivery"
        self.order.save()
        with self.assertRaises(ValidationError):
            finalize(self.user, self.pk, reviewed_at=review.reviewed_at)
        self.assertFalse(Award.objects.exists())


class FundedTests(LeagueFixture, TestCase):
    def test_funded_retry(self):
        from .services import publish
        draft = Season.objects.create(year=1404, month=2, weekly_minimum=1, referral_minimum=1,
                                      minimum_participants=1, prize_budget=500, prizes=[500])
        with patch("django.utils.timezone.now", return_value=draft.starts_at):
            season = publish(self.user, draft.pk)
        self.entry.season = season
        self.entry.save()
        self.delivery(500000, season.starts_at)
        with patch("django.utils.timezone.now", return_value=season.ends_at):
            review = review_results(self.user, season.pk)
            for _ in range(2):
                finalize(self.user, season.pk, reviewed_at=review.reviewed_at)
        self.assertEqual(Award.objects.get(kind="prize").amount_toman, 500)

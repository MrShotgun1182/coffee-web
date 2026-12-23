"""Rehearse the Tehran year boundary without touching any live campaign."""
from datetime import timedelta
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase

from accounts.actions import RegisterCustomerAction
from accounts.models import UserModel
from .models import (
    Award, Contribution, Correction, RewardCampaign, RewardEntry, RewardHold, Season,
)
from .services import enroll, publish, review
from .settlement import finalize, review_results
from .standings import standings
from .test_scoring import LeagueFixture


class RolloverPilot(TestCase):
    delivery = LeagueFixture.delivery

    def test_leap_year_rollover_and_zero_exposure(self):
        staff = UserModel.objects.create_superuser("09120000123")
        settings = dict(weekly_minimum=100000, referral_minimum=100000)
        esfand = Season.objects.create(year=1403, month=12, **settings)
        farvardin = Season.objects.create(year=1404, month=1, **settings)
        boundary = farvardin.starts_at
        self.assertEqual(esfand.ends_at, boundary)
        customers = []
        with patch("django.utils.timezone.now", return_value=esfand.starts_at) as now:
            previous = publish(staff, esfand.pk)
            current = publish(staff, farvardin.pk)
            for index in range(3):
                self.user = RegisterCustomerAction(f"0912111100{index}", "Test-Coffee-House-403!")
                self.user.full_name = f"Customer {index}"
                self.user.save()
                profile = self.user.cafe_profile
                profile.name = f"Café {index}"
                profile.mobile = self.user.mobile
                profile.save()
                entry = enroll(self.user, previous.pk)
                review(staff, entry.pk, cafe_key=f"pilot-{index}")
                customers.append(self.user)
            now.return_value = boundary - timedelta(microseconds=1)
            for self.user in customers:
                self.delivery(5000000, at=now.return_value)
            call_command("replay_league")
            old = standings(customers[0], previous)
            self.assertNotIn("rows", old)
            self.assertEqual(old["progress"]["components"]["spend"], 500)
            now.return_value = boundary
            for index, customer in enumerate(customers):
                entry = enroll(customer, current.pk)
                review(staff, entry.pk, cafe_key=f"pilot-{index}")
                self.assertEqual(standings(customer, current)["progress"]["points"], 0)
            self.user = customers[0]
            first = self.delivery(100000, at=boundary, paid=False)
            check = review_results(staff, previous.pk)
            for _ in range(2):
                finalize(staff, previous.pk, reviewed_at=check.reviewed_at)
            self.assertFalse(Contribution.objects.filter(order=first).exists())
            now.return_value += timedelta(hours=2)
            first.payment_status = "paid"
            first.save(update_fields=["payment_status"])
            for _ in range(2):
                call_command("replay_league")
                self.assertEqual(Contribution.objects.count(), 4)
                self.assertEqual(first.contribution.enrollment.season_id, current.pk)
                self.assertEqual(standings(self.user, current)["progress"]["net_toman"], 100000)
                self.assertEqual(standings(self.user, previous)["progress"], old["progress"])
                self.assertEqual(Award.objects.filter(enrollment__season=previous).count(), 6)
                self.assertFalse(Correction.objects.exists())
                self.assertFalse(Award.objects.filter(amount_toman__gt=0).exists())
                for model in (RewardEntry, RewardCampaign, RewardHold):
                    self.assertFalse(model.objects.exists())

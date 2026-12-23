from datetime import time, timedelta
from unittest.mock import patch
from uuid import uuid4

from django.core.management import call_command
from django.test import TestCase

from accounts.models import CafeProfileModel, UserModel
from orders.models import (
    FulfillmentTransitionModel, ManualReturnModel, OrderItemModel, OrderModel,
    ShortageLineModel, ShortageResolutionModel,
)
from .models import Contribution, Enrollment, Season
from .scoring import progress, reconcile, week_number
from .services import publish


class LeagueFixture:
    def setUp(self):
        self.user = UserModel.objects.create_superuser("09120000123")
        profile = CafeProfileModel.objects.create(user=self.user, name="Cafe", mobile=self.user.mobile)
        draft = Season.objects.create(year=1404, month=1, weekly_minimum=100000, referral_minimum=100000,
                                      missions=[dict(week=1, categories=1, points=500)])
        self.start = draft.starts_at
        with patch("django.utils.timezone.now", return_value=self.start):
            season = publish(self.user, draft.pk)
        self.entry = Enrollment.objects.create(profile=profile, season=season, approved_at=self.start)

    def delivery(self, amount, at=None, product="one", paid=True):
        at = at or self.start
        order = OrderModel.objects.create(
            customer=self.user, status="delivered", payment_status="paid" if paid else "pending",
            checkout_attempt=uuid4(), delivery_address="Test", delivery_date=at.date(),
            delivery_window_label="Early", delivery_window_start=time(8), delivery_window_end=time(10),
            total_toman=amount,
        )
        OrderItemModel.objects.create(
            order=order, product_name=product, purchased_product=product, purchased_category=product,
            quantity=1, unit_quantity=1, unit="kg", amount_toman=amount, unit_price_toman=amount,
        )
        with patch("django.utils.timezone.now", return_value=at):
            FulfillmentTransitionModel.objects.create(
                order=order, actor=self.user, previous_status="out_for_delivery", new_status="delivered",
            )
        return order


class ScoringTests(LeagueFixture, TestCase):
    def test_committed_delivery_and_replay(self):
        with self.captureOnCommitCallbacks(execute=True):
            self.delivery(4999999)
            self.delivery(1)
        self.assertEqual(Contribution.objects.count(), 2)
        for _ in range(2):
            call_command("replay_league")
            scores = progress(self.entry)["components"]
            self.assertEqual((scores["spend"], scores["weeks"], scores["first"]), (500, 150, 100))
            self.assertEqual(scores["missions"], 300)
            self.assertEqual(self.entry.completions.count(), 1)

    def test_boundaries_and_late_payment(self):
        order = self.delivery(100000, paid=False)
        self.delivery(200000, self.start - timedelta(seconds=1))
        self.delivery(300000, self.entry.season.ends_at)
        call_command("replay_league")
        self.assertFalse(Contribution.objects.exists())
        with self.captureOnCommitCallbacks(execute=True):
            order.payment_status = "paid"
            order.save()
        self.assertEqual(Contribution.objects.get().delivered_at, self.start)
        with self.captureOnCommitCallbacks(execute=True):
            order.status = "out_for_delivery"
            order.save()
        self.assertFalse(Contribution.objects.exists())
        self.assertFalse(self.entry.completions.exists())

    def test_return_matches_shortage(self):
        order = self.delivery(500000)
        reconcile(order.pk)
        resolution = ShortageResolutionModel.objects.create(
            order=order, actor=self.user, outcome="partial", fulfillment_status="delivered",
            phone_agreement="ok", final_total_toman=300000,
        )
        ShortageLineModel.objects.create(
            resolution=resolution, original_item=order.items.get(), unavailable_quantity="0.4",
            final_quantity="0.6", final_amount_toman=300000,
        )
        ManualReturnModel.objects.create(order=order, resolution=resolution, actor=self.user, amount_toman=200000)
        for _ in range(2):
            reconcile(order.pk)
            self.assertEqual(progress(self.entry)["net_toman"], 300000)
        self.assertEqual(order.items.get().amount_toman, 500000)

    def test_saturday_and_streak_after_missed_week(self):
        saturday = self.start + timedelta(days=1)
        self.assertEqual(week_number(self.start, saturday - timedelta(seconds=1)), 1)
        self.assertEqual(week_number(self.start, saturday), 2)
        for i, day in enumerate([0, 8, 15, 22, 29, 30]):
            self.delivery(5000000, self.start + timedelta(days=day), str(i))
        call_command("replay_league")
        scores = progress(self.entry)["components"]
        self.assertEqual((scores["spend"], scores["weeks"], scores["streak"]), (1500, 600, 400))
        self.assertEqual((scores["categories"], scores["products"]), (200, 150))

    def test_pre_enrollment_product_is_not_new(self):
        self.delivery(200000, self.start - timedelta(days=1))
        order = self.delivery(50000)
        reconcile(order.pk)
        scores = progress(self.entry)["components"]
        self.assertEqual((scores["products"], scores["weeks"], scores["spend"]), (0, 0, 0))

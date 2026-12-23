from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from datetime import timedelta
from unittest.mock import patch
from uuid import uuid4

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, connections, transaction
from django.test import TestCase, TransactionTestCase

from accounts.models import UserModel
from catalog.models import CategoryModel, ProductModel
from .models import RewardCampaign, RewardEntry
from .rewards import balance, redeem, release, reserve, set_grants
from .scoring import reconcile
from .test_scoring import LeagueFixture


class RewardFixture(LeagueFixture):
    def setUp(self):
        super().setUp()
        clock = patch("django.utils.timezone.now", return_value=self.start)
        self.now = clock.start()
        self.addCleanup(clock.stop)
        product = ProductModel.objects.create(
            category=CategoryModel.objects.create(name="Coffee"), name="Beans", sku="beans",
            unit="kg", unit_quantity=1, min_order_quantity=1, quantity_step=1, sale_price_toman=5000000,
        )
        self.product = str(product.pk)
        self.campaign = RewardCampaign.objects.create(
            season=self.entry.season, budget=25000, spend_unit=100000, point_value=500,
            eligible_products=[self.product], minimum_order=100000, max_percent=25,
            expires_at=self.entry.season.ends_at,
        )

    def earn(self):
        set_grants(self.user, self.campaign.pk, enabled=True)
        order = self.delivery(5000000, product=self.product)
        reconcile(order.pk)
        reconcile(order.pk)
        return order

    def hold(self, **kwargs):
        return reserve(self.user, self.campaign.pk, **dict(
            dict(attempt=uuid4(), subtotal=100000, points=50), **kwargs))


class RewardsTests(RewardFixture, TestCase):
    def test_disabled_permissions_and_paused_delivery(self):
        reconcile(self.delivery(5000000, product=self.product).pk)
        self.assertFalse(RewardEntry.objects.exists())
        with self.assertRaises(PermissionDenied):
            set_grants(UserModel.objects.create_user("09121110000"), self.campaign.pk, enabled=True)
        self.earn()
        self.now.return_value += timedelta(hours=1)
        set_grants(self.user, self.campaign.pk, enabled=False)
        paused = self.delivery(5000000, at=self.now.return_value, product=self.product)
        self.assertEqual(self.hold().discount, 25000)
        self.now.return_value += timedelta(hours=1)
        set_grants(self.user, self.campaign.pk, enabled=True)
        reconcile(paused.pk)
        self.assertFalse(paused.rewardentry_set.exists())

    def test_budget_and_ledger(self):
        self.earn()
        reconcile(self.delivery(100000, product=self.product).pk)
        reconcile(self.delivery(100000).pk)
        self.assertEqual(RewardEntry.objects.get().points, 50)
        for action in (lambda: RewardEntry.objects.update(points=1),
                       lambda: RewardEntry.objects.all().delete(),
                       lambda: RewardCampaign.objects.update(point_value=1000)):
            with self.assertRaises(IntegrityError), transaction.atomic():
                action()

    def test_release_expiry_and_quote(self):
        self.earn()
        for overrides in ({"subtotal": 99999}, {"points": 51}, {"other_discount": 1}):
            with self.assertRaises(ValidationError):
                self.hold(**overrides)
        hold = self.hold()
        self.assertEqual(self.hold(attempt=hold.attempt), hold)
        with self.assertRaises(ValidationError):
            self.hold()
        self.assertEqual(release(self.user, hold.attempt), 1)
        self.assertEqual(release(self.user, hold.attempt), 0)
        self.now.return_value = self.hold().expires_at
        self.assertEqual(balance(self.campaign, self.user), 50)
        self.now.return_value = self.campaign.expires_at
        self.assertEqual(balance(self.campaign, self.user), 0)
        with self.assertRaises(ValidationError):
            self.hold()

    def test_reversal_after_redemption_and_recovery(self):
        original = self.earn()
        order = self.delivery(100000)
        order.status = "awaiting_payment"
        order.payment_status = "pending"
        order.total_toman = 75000
        order.save()
        self.hold(attempt=order.checkout_attempt)
        for _ in range(2):
            redeem(order.pk)
        original.status = "out_for_delivery"
        original.save()
        for _ in range(2):
            reconcile(original.pk)
        self.assertEqual(RewardEntry.objects.filter(kind="reverse").count(), 1)
        self.assertEqual(RewardEntry.objects.filter(kind="redeem").count(), 1)
        reconcile(self.delivery(5000000, product=self.product).pk)
        self.assertEqual(balance(self.campaign, self.user), 0)
        self.assertEqual(RewardEntry.objects.filter(kind="earn").count(), 2)


class ParallelReservations(RewardFixture, TransactionTestCase):
    def test_one_remaining_balance(self):
        self.earn()
        barrier = Barrier(2)

        def compete():
            try:
                barrier.wait(timeout=5)
                self.hold()
                return "reserved"
            except ValidationError as error:
                return error.code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs = [pool.submit(compete) for _ in range(2)]
            self.assertCountEqual([job.result(timeout=10) for job in jobs], ["reserved", "quote_changed"])
        self.assertEqual(balance(self.campaign, self.user), 0)

from concurrent.futures import ThreadPoolExecutor
from datetime import time, timedelta
from threading import Barrier
from decimal import Decimal
from uuid import uuid4

from django.db import connections
from django.test import TestCase, TransactionTestCase
from django.urls import reverse

from cart.actions import AddCartLineAction

from orders.actions.submit_checkout_action import SubmitCheckoutAction
from orders.actions.receipt_actions import ReviewReceiptAction
from orders.actions.shortage_actions import ConfirmManualReturnAction, GetShortageSummary, ResolveShortageAction
from orders.models import BankTransferSettingsModel, DeliveryPolicyModel, DeliverySlotModel, OrderModel, ReceiptModel
from .checkout import allocate
from .models import RewardEntry
from .rewards import balance
from .scoring import reconcile
from .test_rewards import RewardFixture


class CheckoutFixture(RewardFixture):
    def setUp(self):
        super().setUp()
        self.campaign.budget = 5000000
        self.campaign.save()
        self.earn()
        BankTransferSettingsModel.objects.create(
            bank_name="Bank", account_holder="Cafe", destination="1111222233334444", support_phone="02100000000",
        )
        DeliveryPolicyModel.objects.create(service_weekdays=list(range(7)), coverage_notice="Tehran")
        self.slot = DeliverySlotModel.objects.create(label="Morning", start_time=time(8), end_time=time(10))
        AddCartLineAction(self.user.pk, self.product, Decimal(2))
        self.client.force_login(self.user)
        self.url = reverse("orders:checkout")
        response = self.client.get(self.url)
        self.assertContains(response, 'name="use_rewards"')
        self.payload = dict(review=response.context["form"].initial["review"], slot=self.slot.pk,
                            address="Cafe", use_rewards="1")

    def checkout(self):
        response = self.client.post(self.url, self.payload)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.post(self.url, self.payload).url, response.url)
        return OrderModel.objects.get(status="awaiting_payment")


class RewardCheckoutTests(CheckoutFixture, TestCase):
    def test_cart_previews_discount_without_spending_points(self):
        response = self.client.get(reverse("cart:detail"))
        self.assertContains(response, "۵۰ امتیاز قابل استفاده")
        self.assertContains(response, "۲۵٬۰۰۰ تومان تخفیف")
        self.assertContains(response, 'data-step="1"')
        self.assertEqual(balance(self.campaign, self.user), 50)

    def test_signed_quote_and_discounted_invoice(self):
        order = self.checkout()
        self.assertEqual(order.total_toman, 9975000)
        self.assertEqual(order.items.get().discount_toman, 25000)
        self.assertEqual(RewardEntry.objects.filter(kind="redeem").count(), 1)
        self.assertContains(self.client.get(reverse("orders:confirmation", args=[order.pk])), "۹٬۹۷۵٬۰۰۰")
        receipt = ReceiptModel.objects.create(order=order, image_key="fixture", submitted_at=self.start)
        ReviewReceiptAction(order.pk, receipt.pk, self.user, "approved")
        order.refresh_from_db()
        self.assertEqual(order.invoice.total_toman, order.total_toman)
        self.assertEqual(order.invoice.discount_toman, 25000)

        def shortage(qty, revision, returned=0):
            return ResolveShortageAction(
                order.pk, self.user, revision=revision, return_revision=returned,
                outcome="partial" if qty == 1 else "cancelled", phone_agreement="ok",
                lines={order.items.get().pk: dict(unavailable_quantity=qty, replaced_quantity=0,
                                                  substitute_name="", substitute_unit="",
                                                  substitute_quantity=0, substitute_total_toman=None)},
            )

        first = shortage(1, 0)
        second = shortage(1, first.pk)
        self.assertEqual(GetShortageSummary(order).due, 4987500)
        self.assertEqual(balance(self.campaign, self.user), 25)
        self.assertEqual(order.rewardentry_set.filter(kind="restore").count(), 1)
        returned = ConfirmManualReturnAction(order.pk, self.user, revision=second.pk,
                                             return_revision=0, amount_toman=4987500)
        shortage(2, second.pk, returned.pk)
        self.assertEqual(GetShortageSummary(order).outstanding, 4987500)
        self.assertEqual(balance(self.campaign, self.user), 50)
        reconcile(order.pk)
        self.assertEqual(balance(self.campaign, self.user), 50)

    def test_updated_quote_requires_confirmation(self):
        self.hold(attempt=uuid4())
        response = self.client.post(self.url, self.payload)
        self.assertContains(response, "مبلغ جدید را بررسی کنید")
        self.assertFalse(OrderModel.objects.filter(status="awaiting_payment").exists())

    def test_optional_discount_and_allocation(self):
        self.payload.pop("use_rewards")
        order = self.checkout()
        self.assertEqual(order.total_toman, 10000000)
        self.assertEqual(balance(self.campaign, self.user), 50)
        self.assertEqual(list(allocate([1800000, 350000], 25000)), [20930, 4070])

    def test_expired_unpaid_order_restores_once(self):
        order = self.checkout()
        self.assertEqual(balance(self.campaign, self.user), 0)
        self.now.return_value += timedelta(days=1)
        for _ in range(2):
            reconcile(order.pk)
        self.assertEqual(balance(self.campaign, self.user), 50)
        self.assertEqual(order.rewardentry_set.filter(kind="restore").count(), 1)


class ConcurrentCheckout(CheckoutFixture, TransactionTestCase):
    def test_concurrent_discounted_submission(self):
        barrier = Barrier(2)

        def submit():
            try:
                barrier.wait(timeout=5)
                return SubmitCheckoutAction(
                    self.user.pk, self.payload["review"], self.slot.pk, "Cafe", use_rewards=True,
                ).pk
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs = [pool.submit(submit) for _ in range(2)]
            orders = [job.result(timeout=10) for job in jobs]
        self.assertEqual(orders[0], orders[1])
        self.assertEqual(RewardEntry.objects.filter(kind="redeem").count(), 1)
        self.assertEqual(balance(self.campaign, self.user), 0)


class MixedPaymentTests(CheckoutFixture, TestCase):
    def test_product_and_points_share_a_single_bank_total(self):
        from catalog.models import ProductOffer
        from orders.services.promotional_checkout import expire_order
        from orders.services.allocation import balances

        with self.settings(STOREFRONT_OFFERS=True):
            promo = ProductOffer.objects.create(product_id=self.product, percent=20, quota=1)
            page = self.client.get(self.url)
            self.payload["review"] = page.context["form"].initial["review"]
            order = self.checkout()
            self.assertEqual(order.total_toman, 8975000)
            self.assertEqual(sum(p.net for p in order.items.get().portions.all()), order.total_toman)
            self.assertEqual(balance(self.campaign, self.user), 0)
            self.assertEqual(balances(promo.events), (1, 0))
            self.now.return_value = order.offer_deadline
            self.assertTrue(expire_order(order.pk))
            self.assertFalse(expire_order(order.pk))
            self.assertEqual(balance(self.campaign, self.user), 50)
            self.assertEqual(balances(promo.events), (0, 0))

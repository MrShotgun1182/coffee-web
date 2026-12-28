from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.db import connections
from django.test import TransactionTestCase

from accounts.models import UserModel
from cart.actions import ViewCartAction
from orders.actions.receipt_actions import ReviewReceiptAction, SubmitReceiptAction
from orders.actions.submit_checkout_action import SubmitCheckoutAction
from orders.models import InvoiceModel, ReceiptModel
from orders.services.checkout_review_service import SignCheckoutReviewService
from orders.services.delivery_service import GetDeliveryOptionsService
from orders.tests.fixtures import ADDRESS, NOW, CreateCheckoutFixture, ReceiptImage


class ReceiptConcurrencyTests(TransactionTestCase):
    def setUp(self):
        media = self.enterContext(TemporaryDirectory())
        self.enterContext(self.settings(RECEIPT_ROOT=media))
        self.enterContext(patch("django.utils.timezone.now", return_value=NOW))
        self.customer, _, _, slot = CreateCheckoutFixture()
        self.staff = UserModel.objects.create_superuser("09123000000")
        token = SignCheckoutReviewService(
            self.customer.pk, ViewCartAction(self.customer.pk), GetDeliveryOptionsService(NOW),
        )
        self.order = SubmitCheckoutAction(self.customer.pk, token, slot.pk, ADDRESS)

    def simultaneously(self, action):
        barrier = Barrier(2)

        def run():
            try:
                barrier.wait(timeout=5)
                return action()
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(run) for _ in range(2)]
            return [future.result(timeout=10) for future in futures]

    def test_only_one_upload_is_accepted(self):
        def submit():
            try:
                SubmitReceiptAction(self.order.pk, self.customer.pk, ReceiptImage(), ".png")
            except ValidationError:
                return False
            return True

        self.assertCountEqual(self.simultaneously(submit), [True, False])
        self.assertEqual(ReceiptModel.objects.count(), 1)

    def test_only_one_approval_and_invoice_are_committed(self):
        receipt = SubmitReceiptAction(self.order.pk, self.customer.pk, ReceiptImage(), ".png")

        def approve():
            _, applied = ReviewReceiptAction(self.order.pk, receipt.pk, self.staff, ReceiptModel.Status.APPROVED)
            return applied

        self.assertCountEqual(self.simultaneously(approve), [True, False])
        self.assertEqual(InvoiceModel.objects.count(), 1)


class OfferCutoffTests(TransactionTestCase):
    def test_expiry_racing_late_upload_releases_once(self):
        from datetime import timedelta
        from decimal import Decimal
        from catalog.models import ProductOffer
        from orders.services.promotional_checkout import expire_order, price_plan

        self.enterContext(self.settings(STOREFRONT_OFFERS=True))
        clock = self.enterContext(patch("django.utils.timezone.now", return_value=NOW))
        user, product, _, slot = CreateCheckoutFixture()
        offer = ProductOffer.objects.create(product=product, quota=Decimal(".5"), percent=20)
        cart = ViewCartAction(user.pk)
        token = SignCheckoutReviewService(user.pk, cart, GetDeliveryOptionsService(NOW),
                                          standard=price_plan(user, cart, False))
        order = SubmitCheckoutAction(user.pk, token, slot.pk, ADDRESS)
        clock.return_value = NOW + timedelta(minutes=1)
        self.assertEqual(order.offer_deadline, clock.return_value)
        barrier = Barrier(3)

        def compete(upload):
            try:
                barrier.wait(timeout=5)
                if upload:
                    with self.assertRaises(ValidationError):
                        SubmitReceiptAction(order.pk, user.pk, ReceiptImage(), ".png")
                    return "late"
                return expire_order(order.pk)
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=3) as pool:
            self.assertCountEqual(list(pool.map(compete, [True, False, False])), ["late", True, False])
        self.assertFalse(ReceiptModel.objects.exists())
        self.assertEqual(offer.events.filter(transition="release").count(), 1)

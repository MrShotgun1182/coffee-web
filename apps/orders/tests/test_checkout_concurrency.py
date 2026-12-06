from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Event
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.db import connections, transaction
from django.test import TransactionTestCase

from cart.actions import ViewCartAction
from cart.models import CartLineModel
from orders.actions.submit_checkout_action import SubmitCheckoutAction
from orders.models import OrderModel
from orders.repositories.checkout_repository import LockCheckoutInputsRepository
from orders.services.checkout_review_service import SignCheckoutReviewService
from orders.services.delivery_service import GetDeliveryOptionsService
from orders.tests.fixtures import ADDRESS, NOW, CreateCheckoutFixture


class CheckoutConcurrencyTests(TransactionTestCase):
    def setUp(self):
        self.customer, self.product, _, self.slot = CreateCheckoutFixture()
        clock = patch("orders.actions.submit_checkout_action.timezone.now", return_value=NOW)
        clock.start()
        self.addCleanup(clock.stop)

    def review(self):
        return SignCheckoutReviewService(
            self.customer.pk, ViewCartAction(self.customer.pk), GetDeliveryOptionsService(NOW),
        )

    def submit(self, token, barrier=None):
        try:
            if barrier:
                barrier.wait(timeout=5)
            return SubmitCheckoutAction(self.customer.pk, token, self.slot.pk, ADDRESS).pk
        except ValidationError as error:
            return error.code
        finally:
            connections.close_all()

    def test_simultaneous_retries_return_one_order(self):
        token = self.review()
        barrier = Barrier(2)
        with ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(self.submit, token, barrier)
            second = pool.submit(self.submit, token, barrier)
            order_id = first.result(timeout=10)
            self.assertEqual(second.result(timeout=10), order_id)
        self.assertEqual(OrderModel.objects.get().pk, order_id)

    def test_simultaneous_distinct_attempts_consume_cart_once(self):
        barrier = Barrier(2)
        tokens = [self.review(), self.review()]
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(self.submit, token, barrier) for token in tokens]
            outcomes = [future.result(timeout=10) for future in futures]
        self.assertCountEqual(outcomes, [OrderModel.objects.get().pk, "cart_changed"])
        self.assertFalse(CartLineModel.objects.exists())

    def test_checkout_waits_for_catalog_update_and_revalidates(self):
        token = self.review()
        attempting_lock = Event()

        def signal_lock_attempt(cart_id, slot_id):
            attempting_lock.set()
            return LockCheckoutInputsRepository(cart_id, slot_id)

        with patch("orders.actions.submit_checkout_action.LockCheckoutInputsRepository", signal_lock_attempt):
            with ThreadPoolExecutor(max_workers=1) as pool:
                with transaction.atomic():
                    type(self.product).objects.filter(pk=self.product.pk).update(sale_price_toman=30000)
                    submission = pool.submit(self.submit, token)
                    self.assertTrue(attempting_lock.wait(timeout=5))
                self.assertEqual(submission.result(timeout=10), "cart_changed")
        self.assertFalse(OrderModel.objects.exists())
        self.assertTrue(CartLineModel.objects.exists())

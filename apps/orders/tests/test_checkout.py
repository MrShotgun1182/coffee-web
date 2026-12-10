from datetime import time, timedelta
from decimal import Decimal
from unittest.mock import patch
from uuid import uuid4

from django.db import IntegrityError, transaction
from django.test import Client, TestCase
from django.urls import reverse

from accounts.models import UserModel
from cart.actions import AddCartLineAction
from cart.models import CartLineModel, CartSettingsModel
from orders.models import DeliveryClosureModel, OrderItemModel, OrderModel
from orders.tests.fixtures import ADDRESS, NOW, CreateCheckoutFixture


class CheckoutTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.customer, cls.product, cls.policy, cls.slot = CreateCheckoutFixture()

    def setUp(self):
        self.checkout_url = reverse("orders:checkout")
        self.client.force_login(self.customer)
        clock = patch("orders.views.timezone.now", return_value=NOW)
        self.clock = clock.start()
        self.addCleanup(clock.stop)

    def review(self):
        response = self.client.get(self.checkout_url)
        self.assertContains(response, self.policy.coverage_notice)
        return response.context["form"].initial["review"]

    def post(self, token, **overrides):
        return self.client.post(self.checkout_url, {
            "review": token, "slot": self.slot.pk, "address": ADDRESS, **overrides,
        })

    def assert_cart_preserved(self):
        self.assertEqual(CartLineModel.objects.count(), 1)
        self.assertFalse(OrderModel.objects.exists())

    def test_dashboard_scopes_order_history_to_customer(self):
        self.post(self.review())
        order = OrderModel.objects.get(customer=self.customer)
        dashboard = reverse("accounts:profile")
        response = self.client.get(dashboard)
        self.assertContains(response, order.number)
        self.assertContains(response, reverse("orders:confirmation", args=[order.pk]))
        other = UserModel.objects.create_user("09351230000")
        self.client.force_login(other)
        response = self.client.get(dashboard)
        self.assertNotContains(response, order.number)
        self.assertContains(response, "هنوز سفارشی ثبت نکرده‌اید.")

    def test_checkout_and_confirmation_use_snapshots(self):
        self.assertContains(self.client.get(reverse("cart:detail")), self.checkout_url)
        response = self.post(self.review())
        order = OrderModel.objects.get()
        self.assertRedirects(response, reverse("orders:confirmation", args=[order.pk]))
        self.assertEqual(order.customer, self.customer)
        self.assertEqual(order.status, OrderModel.Status.AWAITING_PAYMENT)
        self.assertEqual(order.payment_status, OrderModel.PaymentStatus.PENDING)
        self.assertEqual(order.delivery_address, ADDRESS)
        self.assertEqual(order.delivery_date, NOW.date() + timedelta(days=1))
        self.assertEqual(order.total_toman, 12501)
        item = order.items.get()
        self.assertEqual(
            (item.sku, item.unit, item.unit_quantity, item.quantity, item.unit_price_toman, item.amount_toman),
            ("COFFEE", "kg", 1, Decimal("0.5"), 25001, 12501),
        )
        self.assertFalse(CartLineModel.objects.exists())

        self.product.name = "Changed"
        self.product.sale_price_toman = 35000
        self.product.save()
        self.slot.delete()
        confirmation = self.client.get(response.url)
        self.assertContains(confirmation, "قهوهٔ نمونه")
        self.assertContains(confirmation, "12501")
        self.assertContains(confirmation, "08:00:00")
        self.assertContains(confirmation, "پرداخت‌نشده")
        other = UserModel.objects.create_user("09123456780")
        self.client.force_login(other)
        self.assertEqual(self.client.get(response.url).status_code, 404)

    def test_order_number_and_customer_attempt_are_unique(self):
        self.post(self.review())
        order = OrderModel.objects.get()
        for number, attempt in [(order.number, uuid4()), (uuid4().hex, order.checkout_attempt)]:
            with self.subTest(number=number), self.assertRaises(IntegrityError), transaction.atomic():
                OrderModel.objects.create(
                    number=number, checkout_attempt=attempt, customer=order.customer,
                    delivery_date=order.delivery_date, delivery_address=order.delivery_address,
                    delivery_window_label=order.delivery_window_label, delivery_window_start=time(8),
                    delivery_window_end=time(10), total_toman=order.total_toman,
                )

    def test_invalid_missing_and_foreign_review_and_missing_address(self):
        token = self.review()
        self.assertContains(self.post(token, address="  "), "نشانی تحویل را وارد کنید.")
        self.assertContains(self.post(token + "bad"), "فرم ثبت سفارش معتبر نیست.")
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.customer)
        self.assertEqual(csrf_client.post(self.checkout_url, {"review": token}).status_code, 403)
        other = UserModel.objects.create_user("09123456780")
        AddCartLineAction(other.pk, self.product.pk, Decimal("0.5"))
        self.client.force_login(other)
        self.assertContains(self.post(token), "فرم ثبت سفارش معتبر نیست.")
        self.assertFalse(OrderModel.objects.exists())

    def test_login_and_ready_cart_required(self):
        self.client.logout()
        self.assertIn("next=", self.client.get(self.checkout_url).url)
        self.client.force_login(self.customer)
        CartLineModel.objects.all().delete()
        self.assertRedirects(self.client.get(self.checkout_url), reverse("cart:detail"))

    def test_changed_cart_inputs_reject_submission(self):
        token = self.review()
        updates = [
            (type(self.product), self.product.pk, {"sale_price_toman": 25000}),
            (type(self.product), self.product.pk, {"is_orderable": False}),
            (type(self.product), self.product.pk, {"min_order_quantity": 1}),
            (type(self.product.category), self.product.category_id, {"is_active": False}),
            (CartLineModel, CartLineModel.objects.get().pk, {"quantity": 1}),
        ]
        for model, pk, values in updates:
            with self.subTest(values=values), transaction.atomic():
                model.objects.filter(pk=pk).update(**values)
                self.assertRedirects(self.post(token), reverse("cart:detail"))
                self.assert_cart_preserved()
                transaction.set_rollback(True)
        CartSettingsModel.objects.create(minimum_order_amount=12502)
        self.assertRedirects(self.post(token), reverse("cart:detail"))
        self.assert_cart_preserved()

    def test_stale_delivery_selection_rejects_submission(self):
        token = self.review()
        type(self.slot).objects.filter(pk=self.slot.pk).update(start_time=time(9), end_time=time(11))
        self.assertContains(self.post(token), "بازهٔ انتخاب‌شده دیگر")
        self.assert_cart_preserved()
        token = self.review()
        self.clock.return_value = NOW.replace(hour=20, minute=0, microsecond=1)
        self.assertContains(self.post(token), "در حال حاضر بازه‌ای برای تحویل فردا در دسترس نیست.")
        self.assert_cart_preserved()
        self.clock.return_value = NOW
        DeliveryClosureModel.objects.create(date=NOW.date() + timedelta(days=1))
        self.assertContains(self.post(token), "بازهٔ انتخاب‌شده دیگر")
        self.assert_cart_preserved()

    def test_retry_after_cutoff_with_new_cart_preserves_new_lines(self):
        token = self.review()
        first = self.post(token)
        self.assertEqual(first.status_code, 302)
        AddCartLineAction(self.customer.pk, self.product.pk, Decimal("1.0"))
        self.clock.return_value = NOW.replace(hour=21)
        retry = self.post(token)
        self.assertEqual(retry.url, first.url)
        self.assertEqual(OrderModel.objects.count(), 1)
        self.assertEqual(CartLineModel.objects.get().quantity, 1)

    def test_order_and_cart_rollback_if_item_write_fails(self):
        token = self.review()
        with patch.object(OrderItemModel.objects, "bulk_create", side_effect=IntegrityError):
            with self.assertRaises(IntegrityError):
                self.post(token)
        self.assert_cart_preserved()

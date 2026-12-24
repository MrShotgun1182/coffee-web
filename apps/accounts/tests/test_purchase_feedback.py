from datetime import date, time
from uuid import uuid4

from django.test import TestCase
from django.urls import reverse

from accounts.models import PurchaseFeedbackModel, UserModel
from catalog.models import ProductImageModel
from orders.models import OrderItemModel, OrderModel
from orders.tests.fixtures import CreateCheckoutFixture


class FeedbackTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.customer, product, _, _ = CreateCheckoutFixture()
        cls.other = UserModel.objects.create_user("09121112398")
        cls.url = reverse("accounts:profile")
        cls.inbox = reverse("back_office:feedback")
        cls.order = OrderModel.objects.create(
            customer=cls.customer, checkout_attempt=uuid4(), delivery_date=date.today(),
            delivery_window_start=time(8), delivery_window_end=time(10), total_toman=25001,
            payment_status=OrderModel.PaymentStatus.PAID,
        )
        ProductImageModel.objects.create(product=product, image="products/beans.jpg", is_primary=True)
        OrderItemModel.objects.create(
            order=cls.order, product=product, product_name=product.name, unit="kg", unit_quantity=1,
            quantity=1, unit_price_toman=25001, amount_toman=25001,
        )
        cls.data = {"action": "purchase_feedback", "order_id": cls.order.pk, "text": "ارسال عالی بود"}

    def test_purchase_preview_and_single_submission(self):
        self.client.force_login(self.customer)
        self.assertContains(self.client.get(self.url), "products/beans.jpg")
        for text in ("   ", "a" * 1001):
            response = self.client.post(self.url, {**self.data, "text": text})
            self.assertIn("text", response.context["feedback_form"].errors)
        self.assertFalse(PurchaseFeedbackModel.objects.exists())
        response = self.client.post(self.url, self.data, follow=True)
        self.assertContains(response, "نظر شما ثبت شد")
        self.assertNotContains(response, "purchase-photos")
        self.client.post(self.url, {**self.data, "text": "duplicate"})
        self.assertEqual(PurchaseFeedbackModel.objects.get().text, self.data["text"])
        self.assertEqual(self.client.get(self.inbox).status_code, 403)
        self.other.is_staff = True
        self.other.save()
        self.client.force_login(self.other)
        response = self.client.get(self.inbox)
        self.assertContains(response, self.data["text"])
        self.assertContains(response, reverse("back_office:order_detail", args=[self.order.pk]))

    def test_no_purchase_foreign_and_unpaid_orders(self):
        self.assertEqual(self.client.post(self.url, self.data).status_code, 302)
        self.client.force_login(self.other)
        self.assertNotContains(self.client.get(self.url), "purchase-photos")
        self.assertEqual(self.client.post(self.url, self.data).status_code, 404)
        self.client.force_login(self.customer)
        self.order.payment_status = OrderModel.PaymentStatus.PENDING
        self.order.save()
        self.assertNotContains(self.client.get(self.url), "purchase-photos")
        self.assertEqual(self.client.post(self.url, self.data).status_code, 404)
        self.assertFalse(PurchaseFeedbackModel.objects.exists())

    def test_dashboard_history_and_reorder(self):
        from cart.models import CartLineModel

        self.client.force_login(self.customer)
        dashboard = self.client.get(self.url)
        self.assertContains(dashboard, self.order.number[-8:])
        self.assertEqual(dashboard.context["stats"]["total"], 1)
        self.assertContains(self.client.get(self.url, {"tab": "orders"}), self.order.number)
        url = reverse("accounts:reorder", args=[self.order.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.force_login(self.other)
        self.assertEqual(self.client.post(url).status_code, 404)
        self.client.force_login(self.customer)
        CartLineModel.objects.all().delete()
        self.assertRedirects(self.client.post(url), reverse("cart:detail"))
        self.assertEqual(CartLineModel.objects.get().quantity, 1)
        self.order.payment_status = OrderModel.PaymentStatus.PENDING
        self.order.save()
        self.assertEqual(self.client.post(url).status_code, 404)

    def test_reorder_rolls_back_if_an_item_is_missing(self):
        from cart.models import CartLineModel

        self.client.force_login(self.customer)
        self.order.items.create(product_name="یافت نشد", unit="kg", unit_quantity=1, quantity=1,
                                unit_price_toman=12, amount_toman=12)
        CartLineModel.objects.all().delete()
        self.client.post(reverse("accounts:reorder", args=[self.order.pk]))
        self.assertFalse(CartLineModel.objects.exists())

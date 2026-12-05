from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from threading import Event

from django.core.exceptions import ValidationError
from django.db import IntegrityError, close_old_connections, connections, transaction
from django.test import Client, TestCase, TransactionTestCase
from django.urls import reverse

from accounts import models as accounts_models
from cart import actions as cart_actions
from cart import models as cart_models
from catalog import models as catalog_models

from .test_cart import PASSWORD, make_product


class CartReadinessTests(TestCase):
    def setUp(self) -> None:
        self.customer = accounts_models.UserModel.objects.create_user("09123456789", PASSWORD)
        self.client.force_login(self.customer)
        self.product = make_product()
        self.cart_url = reverse("cart:detail")

    def add_line(self) -> cart_models.CartLineModel:
        cart_actions.AddCartLineAction(self.customer.pk, self.product.pk, Decimal("0.5"))
        return cart_models.CartLineModel.objects.get(product=self.product)

    def test_price_increase_and_decrease_require_explicit_confirmation(self) -> None:
        line = self.add_line()
        confirm = reverse("cart:confirm-price", args=[line.pk])
        for previous, price in ((25001, 40000), (40000, 20000)):
            with self.subTest(price=price):
                self.product.sale_price_toman = price
                self.product.save(update_fields=["sale_price_toman"])
                response = self.client.get(self.cart_url)
                self.assertContains(response, f"<p>قیمت تأییدشدهٔ قبلی: <bdi>{previous}</bdi> تومان</p>", html=True)
                self.assertContains(response, f"<p>قیمت جدید: <bdi>{price}</bdi> تومان</p>", html=True)
                summary = response.context["cart"]
                self.assertEqual(summary.total_toman, price // 2)
                self.assertEqual(summary.rows[0].price_difference_toman, price - previous)
                self.assertFalse(summary.is_ready)
                self.assertRedirects(self.client.post(confirm, {"price_toman": price}), self.cart_url)
                line.refresh_from_db()
                self.assertEqual(line.confirmed_unit_price_toman, price)
                self.assertTrue(cart_actions.ViewCartAction(self.customer.pk).is_ready)

    def test_stale_price_and_quantity_edit_preserve_baseline(self) -> None:
        line = self.add_line()
        self.product.sale_price_toman = 31000
        self.product.save(update_fields=["sale_price_toman"])
        response = self.client.post(
            reverse("cart:confirm-price", args=[line.pk]), {"price_toman": 30000}, follow=True,
        )
        self.assertContains(response, "قیمت دوباره تغییر کرده است.")
        cart_actions.UpdateCartLineAction(self.customer.pk, line.pk, Decimal("1.0"))
        line.refresh_from_db()
        self.assertEqual(line.quantity, Decimal("1.0"))
        self.assertEqual(line.confirmed_unit_price_toman, 25001)
        self.assertFalse(cart_actions.ViewCartAction(self.customer.pk).is_ready)

    def test_confirmation_requires_owner_csrf_and_valid_line(self) -> None:
        line = self.add_line()
        confirm = reverse("cart:confirm-price", args=[line.pk])
        self.assertEqual(self.client.get(confirm).status_code, 405)
        outsider = accounts_models.UserModel.objects.create_user("09351234567", PASSWORD)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.customer)
        self.assertEqual(client.post(confirm, {"price_toman": 25001}).status_code, 403)
        self.client.force_login(outsider)
        self.assertEqual(self.client.post(confirm, {"price_toman": 25001}).status_code, 404)
        self.client.force_login(self.customer)
        self.product.min_order_quantity = Decimal("1")
        self.product.sale_price_toman = 30000
        self.product.save(update_fields=["min_order_quantity", "sale_price_toman"])
        response = self.client.post(confirm, {"price_toman": 30000}, follow=True)
        self.assertContains(response, "حداقل و گام سفارش")
        line.refresh_from_db()
        self.assertEqual(line.confirmed_unit_price_toman, 25001)

    def test_hidden_unavailable_and_invalid_lines_are_retained_but_excluded(self) -> None:
        valid_line = self.add_line()
        hidden_parent = catalog_models.CategoryModel.objects.create(name="Hidden parent")
        hidden = make_product(name="Hidden beans")
        hidden.category.parent = hidden_parent
        hidden.category.save(update_fields=["parent"])
        invalid = make_product(name="Invalid beans")
        unavailable = make_product(name="Unavailable beans")
        for product in (hidden, invalid, unavailable):
            cart_actions.AddCartLineAction(self.customer.pk, product.pk, Decimal("0.5"))
        hidden_parent.is_active = False
        hidden_parent.save(update_fields=["is_active"])
        invalid.min_order_quantity = Decimal("1")
        invalid.save(update_fields=["min_order_quantity"])
        unavailable.is_orderable = False
        unavailable.save(update_fields=["is_orderable"])
        response = self.client.get(self.cart_url)
        summary = response.context["cart"]
        rows = {row.line.product_id: row for row in summary.rows}
        self.assertEqual(len(rows), 4)
        self.assertEqual(summary.total_toman, 12501)
        self.assertFalse(summary.is_ready)
        self.assertFalse(rows[hidden.pk].product_visible)
        self.assertFalse(rows[unavailable.pk].product_orderable)
        self.assertFalse(rows[invalid.pk].quantity_valid)
        self.assertContains(response, "Hidden beans")
        self.assertNotContains(response, reverse("catalog:product-detail", args=[hidden.pk]))
        self.assertContains(response, "در دسترس نیست")
        invalid_line = rows[invalid.pk].line
        self.assertContains(response, reverse("cart:update", args=[invalid_line.pk]))
        self.client.post(reverse("cart:update", args=[invalid_line.pk]), {"quantity": "1"})
        for product in (hidden, unavailable):
            self.client.post(reverse("cart:remove", args=[rows[product.pk].line.pk]))
        self.assertTrue(cart_actions.ViewCartAction(self.customer.pk).is_ready)
        self.assertTrue(cart_models.CartLineModel.objects.filter(pk=valid_line.pk).exists())

    def test_minimum_order_defaults_to_zero_and_only_blocks_readiness(self) -> None:
        empty = cart_actions.ViewCartAction(self.customer.pk)
        self.assertEqual(empty.minimum_order_toman, 0)
        self.assertFalse(empty.is_ready)
        line = self.add_line()
        self.assertTrue(cart_actions.ViewCartAction(self.customer.pk).is_ready)
        settings = cart_models.CartSettingsModel.objects.create(minimum_order_amount=12501)
        self.assertTrue(cart_actions.ViewCartAction(self.customer.pk).is_ready)
        settings.minimum_order_amount = 25001
        settings.save(update_fields=["minimum_order_amount"])
        self.assertContains(self.client.get(self.cart_url), "کسری تا حداقل سفارش")
        self.assertEqual(cart_actions.ViewCartAction(self.customer.pk).shortfall_toman, 12500)
        self.client.post(reverse("cart:update", args=[line.pk]), {"quantity": "1"})
        self.assertTrue(cart_actions.ViewCartAction(self.customer.pk).is_ready)

    def test_admin_setting_requires_permission_and_whole_nonnegative_toman(self) -> None:
        url = reverse("admin:cart_cartsettingsmodel_add")
        self.assertEqual(self.client.post(url, {"minimum_order_amount": 10}).status_code, 302)
        self.assertFalse(cart_models.CartSettingsModel.objects.exists())
        admin = accounts_models.UserModel.objects.create_superuser("09351234567", PASSWORD)
        self.client.force_login(admin)
        for value in ("-1", "2.5"):
            response = self.client.post(url, {"minimum_order_amount": value})
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.context["adminform"].form.errors)
        self.assertEqual(self.client.post(url, {"minimum_order_amount": 25000}).status_code, 302)
        self.assertEqual(cart_models.CartSettingsModel.objects.get().minimum_order_amount, 25000)
        with self.assertRaises(IntegrityError), transaction.atomic():
            cart_models.CartSettingsModel.objects.create(pk=2, minimum_order_amount=12)


class ConcurrentPriceTests(TransactionTestCase):
    def test_confirmation_rechecks_price_after_concurrent_catalog_edit(self) -> None:
        customer = accounts_models.UserModel.objects.create_user("09123456789", PASSWORD)
        product = make_product()
        cart_actions.AddCartLineAction(customer.pk, product.pk, Decimal("0.5"))
        line = cart_models.CartLineModel.objects.get(product=product)
        started = Event()

        def confirm() -> str:
            close_old_connections()
            try:
                started.set()
                cart_actions.ConfirmCartLinePriceAction(customer.pk, line.pk, Decimal("25001"))
            except ValidationError as error:
                return error.code
            finally:
                connections.close_all()
            return "confirmed"

        with ThreadPoolExecutor(max_workers=1) as executor:
            with transaction.atomic():
                catalog_models.ProductModel.objects.filter(pk=product.pk).update(sale_price_toman=30000)
                result = executor.submit(confirm)
                self.assertTrue(started.wait(timeout=5))
            self.assertEqual(result.result(timeout=10), "stale_cart_price")
        line.refresh_from_db()
        self.assertEqual(line.confirmed_unit_price_toman, 25001)

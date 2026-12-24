from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from threading import Barrier
from uuid import uuid4

from django.db import close_old_connections, connections
from django.test import Client, TestCase, TransactionTestCase
from django.urls import reverse

from accounts import models as accounts_models
from cart import actions as cart_actions
from cart import models as cart_models
from cart import services as cart_services
from catalog import models as catalog_models

PASSWORD = "Cart-example-pass-345!"


def make_product(**fields: object) -> catalog_models.ProductModel:
    category = catalog_models.CategoryModel.objects.create(name="Coffee")
    return catalog_models.ProductModel.objects.create(
        **{
            "name": "Beans", "sku": uuid4().hex, "category": category, "unit": "kg",
            "min_order_quantity": Decimal("0.5"), "quantity_step": Decimal("0.5"),
            "sale_price_toman": 25001, **fields,
        },
    )


class CartTests(TestCase):
    def setUp(self) -> None:
        self.customer = accounts_models.UserModel.objects.create_user("09123456789", PASSWORD)
        self.product = make_product()
        self.cart_url = reverse("cart:detail")
        self.add_url = reverse("cart:add", args=[self.product.pk])

    def add(self, quantity: str = "1") -> cart_models.CartLineModel:
        self.assertRedirects(self.client.post(self.add_url, {"quantity": quantity}), self.cart_url)
        return cart_models.CartLineModel.objects.get(product=self.product)

    def test_guest_login_returns_to_product_without_adding_and_retries_safely(self) -> None:
        detail = reverse("catalog:product-detail", args=[self.product.pk])
        guest_redirect = self.client.post(self.add_url, {"quantity": "1"})
        login = reverse("accounts:login")
        self.assertRedirects(guest_redirect, f"{login}?next={detail}")
        invalid = self.client.post(login, {"username": self.customer.mobile, "password": "wrong", "next": detail})
        self.assertContains(invalid, f'name="next" value="{detail}"')
        valid = self.client.post(login, {"username": self.customer.mobile, "password": PASSWORD, "next": detail})
        self.assertRedirects(valid, detail)
        self.assertFalse(cart_models.CartLineModel.objects.exists())
        self.add()

    def test_external_login_redirect_is_rejected(self) -> None:
        login = reverse("accounts:login")
        for target in ("https://example.com/", "//example.com/", "/\\example.com/"):
            with self.subTest(target=target):
                response = self.client.post(login, {
                    "username": self.customer.mobile, "password": PASSWORD, "next": target,
                })
                self.assertRedirects(response, reverse("accounts:profile"))
                self.client.logout()

    def test_cart_persists_across_sessions_and_totals_use_current_rounded_prices(self) -> None:
        self.client.force_login(self.customer)
        line = self.add()
        other = make_product(name="Ground coffee")
        self.client.post(reverse("cart:add", args=[other.pk]), {"quantity": "1"})
        independent = Client()
        independent.force_login(self.customer)
        response = independent.get(self.cart_url)
        self.assertEqual(response.context["cart"].total_toman, 50002)
        self.assertContains(response, "Beans")
        self.assertContains(response, "Ground coffee")
        self.product.sale_price_toman = 30001
        self.product.save(update_fields=["sale_price_toman"])
        self.assertEqual(independent.get(self.cart_url).context["cart"].total_toman, 55002)
        line.refresh_from_db()
        self.assertEqual(line.confirmed_unit_price_toman, 25001)

    def test_add_and_replace_require_positive_whole_units_then_allow_removal(self) -> None:
        self.client.force_login(self.customer)
        line = self.add()
        update = reverse("cart:update", args=[line.pk])
        for url in (self.add_url, update):
            for value in ("0", "-1", "0.5", "1.5"):
                with self.subTest(url=url, value=value):
                    self.client.post(url, {"quantity": value})
                    line.refresh_from_db()
                    self.assertEqual(line.quantity, Decimal("1"))
        self.client.post(update, {"quantity": "2"})
        line.refresh_from_db()
        self.assertEqual(line.quantity, Decimal("2"))
        self.product.is_orderable = False
        self.product.save(update_fields=["is_orderable"])
        self.assertRedirects(self.client.post(reverse("cart:remove", args=[line.pk])), self.cart_url)
        self.assertFalse(cart_models.CartLineModel.objects.exists())

    def test_legacy_fractional_cart_moves_to_adjacent_whole_unit(self):
        self.client.force_login(self.customer)
        line = self.add()
        for change, expected in (("add", 2), ("decrease", 1)):
            line.quantity = Decimal("1.5")
            line.save(update_fields=["quantity"])
            self.client.post(self.add_url, {"quick": "1", "change": change})
            line.refresh_from_db()
            self.assertEqual(line.quantity, expected)

    def test_merged_quantity_still_respects_catalog_constraints(self):
        self.client.force_login(self.customer)
        self.product.min_order_quantity = Decimal("1")
        self.product.quantity_step = Decimal("2")
        self.product.save(update_fields=["min_order_quantity", "quantity_step"])
        line = self.add()
        response = self.client.post(self.add_url, {"quantity": "1"}, follow=True)
        self.assertContains(response, "حداقل و گام سفارش")
        line.refresh_from_db()
        self.assertEqual(line.quantity, 1)

    def test_both_flags_and_parent_visibility_are_enforced(self) -> None:
        self.client.force_login(self.customer)
        line = self.add()
        parent = catalog_models.CategoryModel.objects.create(name="Supplies")
        self.product.category.parent = parent
        self.product.category.save(update_fields=["parent"])
        update = reverse("cart:update", args=[line.pk])
        for active, orderable, parent_active in ((False, True, True), (True, False, True), (True, True, False)):
            self.product.is_active = active
            self.product.is_orderable = orderable
            self.product.save(update_fields=["is_active", "is_orderable"])
            parent.is_active = parent_active
            parent.save(update_fields=["is_active"])
            self.assertContains(self.client.post(self.add_url, {"quantity": "1"}, follow=True), "در دسترس نیست")
            self.assertContains(self.client.post(update, {"quantity": "1"}, follow=True), "در دسترس نیست")
            line.refresh_from_db()
            self.assertEqual(line.quantity, Decimal("1.000"))

    def test_mutations_require_owner_post_and_csrf(self) -> None:
        self.client.force_login(self.customer)
        line = self.add()
        other = accounts_models.UserModel.objects.create_user("09351234567", PASSWORD)
        outsider = Client(enforce_csrf_checks=True)
        outsider.force_login(other)
        self.assertEqual(outsider.post(self.add_url, {"quantity": "1"}).status_code, 403)
        self.client.force_login(other)
        self.add_url = reverse("cart:add", args=[make_product().pk])
        self.add()
        for name in ("update", "remove"):
            url = reverse(f"cart:{name}", args=[line.pk])
            self.assertEqual(self.client.get(url).status_code, 405)
            self.assertEqual(self.client.post(url, {"quantity": "1"}).status_code, 404)
        self.assertTrue(cart_models.CartLineModel.objects.filter(pk=line.pk).exists())

    def test_large_amounts_round_without_losing_precision(self) -> None:
        self.assertEqual(cart_services.CalculateLineAmountService(Decimal("25001"), Decimal("0.5")), 12501)
        self.assertEqual(
            cart_services.CalculateLineAmountService(Decimal("999999999999999999"), Decimal("999999999999999.999")),
            999999999999999998000000000000000,
        )


class ConcurrentCartTests(TransactionTestCase):
    def test_simultaneous_first_adds_create_one_cart_and_merge_one_line(self) -> None:
        customer = accounts_models.UserModel.objects.create_user("09123456789", PASSWORD)
        product = make_product()
        start = Barrier(2)

        def add() -> None:
            close_old_connections()
            try:
                start.wait(timeout=10)
                cart_actions.AddCartLineAction(customer.pk, product.pk, Decimal("0.5"))
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executor:
            first = executor.submit(add)
            second = executor.submit(add)
            first.result(timeout=15)
            second.result(timeout=15)
        self.assertEqual(cart_models.CartModel.objects.filter(customer=customer).count(), 1)
        self.assertEqual(cart_models.CartLineModel.objects.get(cart__customer=customer).quantity, Decimal("1.000"))

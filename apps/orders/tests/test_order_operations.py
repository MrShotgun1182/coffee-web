from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.db import close_old_connections, connections
from django.test import Client, TestCase, TransactionTestCase
from django.urls import reverse

from accounts.models import CafeProfileModel, UserModel
from accounts.tests.test_accounts import PASSWORD
from cart.actions import AddCartLineAction
from orders.actions.fulfillment_action import TransitionFulfillmentAction
from orders.actions.shortage_actions import ConfirmManualReturnAction, ResolveShortageAction
from orders.models import OrderModel
from orders.tests.fixtures import ADDRESS, NOW, CreateCheckoutFixture, ReceiptImage


def PlaceAndPay(client, customer, staff, slot):
    checkout = reverse("orders:checkout")
    client.force_login(customer)
    review = client.get(checkout).context["form"].initial["review"]
    response = client.post(checkout, {"review": review, "slot": slot.pk, "address": ADDRESS})
    order = OrderModel.objects.get(customer=customer)
    client.post(response.url, {"image": ReceiptImage()})
    client.force_login(staff)
    client.post(reverse("back_office:review_receipt", args=[order.pk, order.receipts.get().pk]), {"decision": "approved"})
    order.refresh_from_db()
    return order


class OrderOperationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.customer, cls.product, _, cls.slot = CreateCheckoutFixture()
        cls.admin = UserModel.objects.create_superuser("09120000000")
        cls.staff = UserModel.objects.create_user("09120000001")
        cls.staff.is_staff = True
        cls.staff.save(update_fields=["is_staff"])
        cls.other = UserModel.objects.create_user("09120000002")

    def setUp(self):
        receipt_root = self.enterContext(TemporaryDirectory())
        self.enterContext(self.settings(RECEIPT_ROOT=Path(receipt_root)))
        self.enterContext(patch("django.utils.timezone.now", return_value=NOW))
        self.order = PlaceAndPay(self.client, self.customer, self.admin, self.slot)
        self.detail = reverse("back_office:order_detail", args=[self.order.pk])
        self.owner_detail = reverse("orders:confirmation", args=[self.order.pk])
        self.item = self.order.items.get()
        self.assertEqual(self.order.status, "ready_for_sourcing")
        self.client.force_login(self.staff)

    def operation(self, name, data):
        return self.client.post(reverse("back_office:order_operation", args=[self.order.pk, name]), data)

    def advance(self, status, target, revision=None):
        if revision is None:
            revision = self.order.fulfillment_transitions.values_list("pk", flat=True).first() or 0
        return self.operation("advance", {
            "advance-expected_status": status, "advance-target": target, "advance-revision": revision,
        })

    def deliver(self):
        for status, target in (
            ("ready_for_sourcing", "sourcing"), ("sourcing", "out_for_delivery"), ("out_for_delivery", "delivered"),
        ):
            self.assertRedirects(self.advance(status, target), self.detail)

    def test_new_customer_can_order_after_skipping_cafe_invitation(self):
        mobile = "09120000003"
        profile = reverse("accounts:profile")
        self.client.logout()
        self.assertRedirects(
            self.client.post(reverse("accounts:register"), {"mobile": mobile, "password": PASSWORD}),
            reverse("accounts:login"),
        )
        self.assertRedirects(
            self.client.post(reverse("accounts:login"), {"username": mobile, "password": PASSWORD}), profile,
            fetch_redirect_response=False,
        )
        self.assertContains(self.client.get(profile), "فعلاً رد می‌کنم")
        self.assertRedirects(self.client.post(profile, {"action": "skip_cafe"}), profile)
        customer = UserModel.objects.get(mobile="+989120000003")
        AddCartLineAction(customer.pk, self.product.pk, Decimal("0.5"))
        order = PlaceAndPay(self.client, customer, self.admin, self.slot)
        staff_detail = reverse("back_office:order_detail", args=[order.pk])
        self.assertContains(self.client.get(staff_detail), "ثبت نشده")
        self.client.force_login(customer)
        self.client.post(profile, {
            "full_name": "مشتری جدید", "cafe_name": "کافهٔ مشتری جدید", "cafe_landline": "02112345678",
        })
        self.client.force_login(self.staff)
        self.assertContains(self.client.get(staff_detail), "کافهٔ مشتری جدید")

    def test_transitions_filters_correction_and_visibility(self):
        cafe = CafeProfileModel.objects.create(
            user=self.customer, name="کافهٔ تست", landline="+982112345678", mobile="+989210000000",
        )
        self.assertContains(self.client.get(self.detail), cafe.name)
        self.assertContains(self.client.get(self.detail), cafe.landline)
        self.assertContains(self.client.get(self.detail), cafe.mobile)
        self.assertEqual(self.advance("ready_for_sourcing", "delivered").status_code, 400)
        self.deliver()
        self.assertEqual(self.advance("ready_for_sourcing", "sourcing", 0).status_code, 409)
        filters = {"q": self.order.number, "payment": "paid", "date": self.order.delivery_date, "queue": "delivered"}
        orders = reverse("back_office:orders")
        self.assertEqual(list(self.client.get(orders, filters).context["page"]), [self.order])
        self.assertFalse(list(self.client.get(orders, {**filters, "queue": "sourcing"}).context["page"]))
        correction = {
            "correction-expected_status": "delivered", "correction-target": "out_for_delivery",
            "correction-revision": self.order.fulfillment_transitions.first().pk,
        }
        self.assertEqual(self.operation("correction", correction).status_code, 400)
        reason = "Internal correction reason"
        self.assertRedirects(self.operation("correction", {**correction, "correction-reason": reason}), self.detail)
        self.assertContains(self.client.get(self.detail), reason)
        self.assertEqual(self.order.fulfillment_transitions.count(), 4)
        self.client.force_login(self.customer)
        self.assertContains(self.client.get(self.owner_detail), "در حال ارسال")
        self.assertContains(self.client.get(reverse("accounts:profile")), "در حال ارسال")
        self.assertNotContains(self.client.get(self.owner_detail), reason)
        self.assertNotContains(self.client.get(self.owner_detail), cafe.name)
        self.assertEqual(self.operation("advance", {}).status_code, 403)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(self.owner_detail).status_code, 404)
        self.assertEqual(self.client.get(self.detail).status_code, 403)

    def test_shortage_substitution_returns_and_cancellation_after_delivery(self):
        self.deliver()
        prefix = f"item-{self.item.pk}-"
        agreement = "Internal telephone conversation"
        resolution = {
            "revision": 0, "return_revision": 0, "outcome": "partial", "phone_agreement": agreement,
            prefix + "unavailable_quantity": "0.25",
        }
        self.assertEqual(self.operation("resolve", {**resolution, "phone_agreement": ""}).status_code, 400)
        self.assertRedirects(self.operation("resolve", resolution), self.detail)
        partial = self.order.shortage_resolutions.get()
        self.assertEqual(partial.final_total_toman, 6250)
        self.assertEqual(self.operation("resolve", resolution).status_code, 409)
        substituted = {
            **resolution, "revision": partial.pk, "outcome": "substituted",
            prefix + "replaced_quantity": "0.25", prefix + "substitute_name": "Replacement",
            prefix + "substitute_unit": "pack", prefix + "substitute_quantity": 1,
            prefix + "substitute_total_toman": 4000,
        }
        self.assertEqual(self.operation("resolve", {**substituted, prefix + "substitute_total_toman": 6251}).status_code, 400)
        self.assertRedirects(self.operation("resolve", substituted), self.detail)
        substitute = self.order.shortage_resolutions.first()
        self.assertEqual(substitute.final_total_toman, 10250)
        self.assertEqual(substitute.fulfillment_status, "delivered")
        transfer = {"revision": substitute.pk, "return_revision": 0, "amount_toman": 1500}
        self.assertRedirects(self.operation("return", transfer), self.detail)
        self.assertEqual(self.operation("return", transfer).status_code, 409)
        transfer_id = self.order.manual_returns.get().pk
        self.assertEqual(self.operation("return", {**transfer, "return_revision": transfer_id,
                                                    "amount_toman": 752}).status_code, 400)
        self.assertEqual(self.operation("resolve", {**substituted, "revision": substitute.pk,
                                                     "return_revision": transfer_id,
                                                     prefix + "substitute_total_toman": 6000}).status_code, 400)
        self.client.force_login(self.customer)
        self.assertContains(self.client.get(self.owner_detail), "Replacement")
        self.assertNotContains(self.client.get(self.owner_detail), agreement)
        self.assertEqual(self.operation("return", transfer).status_code, 403)
        self.assertEqual(self.operation("resolve", resolution).status_code, 403)
        self.client.force_login(self.admin)
        cancellation = {**resolution, "revision": substitute.pk, "return_revision": transfer_id, "outcome": "cancelled"}
        self.assertRedirects(self.operation("resolve", cancellation), self.detail)
        cancelled = self.order.shortage_resolutions.first()
        self.assertEqual(cancelled.final_total_toman, 0)
        self.assertRedirects(self.operation("return", {"revision": cancelled.pk, "return_revision": transfer_id,
                                                        "amount_toman": 11001}), self.detail)
        self.assertEqual(self.order.manual_returns.count(), 2)
        staff_page = self.client.get(self.detail)
        self.assertEqual(staff_page.context["shortage"].outstanding, 0)
        self.assertContains(staff_page, agreement)
        orders = reverse("back_office:orders")
        self.assertContains(self.client.get(orders, {"queue": "cancelled"}), self.order.number)
        self.assertNotContains(self.client.get(orders, {"queue": "delivered"}), self.order.number)
        self.client.force_login(self.customer)
        self.assertContains(self.client.get(self.owner_detail), "لغوشده")
        self.assertContains(self.client.get(reverse("accounts:profile")), "مبلغ برگشتی")
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, "delivered")
        self.assertEqual(self.order.invoice.total_toman, 12501)
        self.item.refresh_from_db()
        self.assertEqual(str(self.item.quantity), "0.500")
        self.assertEqual(self.item.amount_toman, 12501)


class ConcurrentOrderOperationTests(TransactionTestCase):
    def test_competing_transitions_resolutions_and_returns_apply_once(self):
        receipt_root = self.enterContext(TemporaryDirectory())
        self.enterContext(self.settings(RECEIPT_ROOT=Path(receipt_root)))
        self.enterContext(patch("django.utils.timezone.now", return_value=NOW))
        customer, _, _, slot = CreateCheckoutFixture()
        staff = UserModel.objects.create_superuser("09120000000")
        order = PlaceAndPay(Client(), customer, staff, slot)
        item = order.items.get()

        def compete(action, **kwargs):
            barrier = Barrier(2)

            def submit():
                close_old_connections()
                try:
                    barrier.wait(timeout=10)
                    action(order.pk, staff, **kwargs)
                    return "applied"
                except ValidationError as error:
                    return error.code
                finally:
                    connections.close_all()

            with ThreadPoolExecutor(max_workers=2) as executor:
                futures = [executor.submit(submit) for _ in range(2)]
                self.assertCountEqual([future.result(timeout=20) for future in futures], ["applied", "stale"])

        compete(TransitionFulfillmentAction, expected_status="ready_for_sourcing", revision=0,
                target="sourcing", reason="")
        compete(ResolveShortageAction, revision=0, return_revision=0, outcome="cancelled",
                phone_agreement="Customer agreed to cancel", lines={item.pk: {
                    "unavailable_quantity": item.quantity, "replaced_quantity": None, "substitute_name": "",
                    "substitute_unit": "", "substitute_quantity": None, "substitute_total_toman": None,
                }})
        compete(ConfirmManualReturnAction, revision=order.shortage_resolutions.get().pk, return_revision=0,
                amount_toman=3000)
        self.assertEqual(order.fulfillment_transitions.count(), 1)
        self.assertEqual(order.shortage_resolutions.count(), 1)
        self.assertEqual(order.manual_returns.count(), 1)

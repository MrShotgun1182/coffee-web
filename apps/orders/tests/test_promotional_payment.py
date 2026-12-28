from datetime import timedelta
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import UserModel
from back_office.offer_reports import offer_report
from cart.models import CartLineModel
from catalog.models import ProductOffer
from orders.actions.receipt_actions import ReviewReceiptAction
from orders.models import OrderModel, ReceiptModel
from orders.services.allocation import balances
from orders.tests.fixtures import ADDRESS, NOW, CreateCheckoutFixture, ReceiptImage


@override_settings(STOREFRONT_OFFERS=True)
class PromotionalPaymentTests(TestCase):
    def setUp(self):
        self.clock = self.enterContext(patch("django.utils.timezone.now", return_value=NOW.replace(hour=17, minute=0)))
        self.enterContext(self.settings(RECEIPT_ROOT=Path(self.enterContext(TemporaryDirectory()))))
        self.user, product, _, self.slot = CreateCheckoutFixture()
        self.staff = UserModel.objects.create_superuser("09120000000")
        product.sale_price_toman = 420000
        product.save()
        CartLineModel.objects.update(quantity=3, confirmed_unit_price_toman=420000)
        self.offer = ProductOffer.objects.create(product=product, quota=8, customer_limit=2, percent=20)
        self.client.force_login(self.user)
        self.url = reverse("orders:checkout")

    def review(self):
        page = self.client.get(self.url)
        self.assertContains(page, "۱٬۰۹۲٬۰۰۰")
        return {"review": page.context["form"].initial["review"], "address": ADDRESS, "slot": self.slot.pk}

    def place(self):
        payload = self.review()
        first = self.client.post(self.url, payload)
        self.assertEqual(first.status_code, 302)
        self.assertEqual(self.client.post(self.url, payload).url, first.url)
        order = OrderModel.objects.get()
        report = offer_report(self.staff, self.offer)
        self.assertEqual((report["held"], report["sales"], report["customers"]), (2, 0, 0))
        self.assertEqual(report["rows"][0]["order"], order)
        self.assertEqual(order.total_toman, 1092000)
        self.assertEqual(order.discount_toman, 168000)
        self.assertEqual(balances(self.offer.events), (2, 0))
        self.assertEqual(sum(p.net for p in order.items.get().portions.all()), order.total_toman)
        return order, first.url

    def test_frozen_bank_amount_and_approval_after_deadline(self):
        order, url = self.place()
        self.offer.paused = True
        self.offer.save()
        self.assertContains(self.client.get(url), "۱٬۰۹۲٬۰۰۰", count=2)
        self.client.post(url, {"image": ReceiptImage()})
        receipt = ReceiptModel.objects.get()
        self.clock.return_value = NOW + timedelta(hours=1)
        call_command("expire_offers")
        self.assertEqual(balances(self.offer.events), (2, 0))
        for _ in range(2):
            ReviewReceiptAction(order.pk, receipt.pk, self.staff, ReceiptModel.Status.APPROVED)
        self.assertEqual(balances(self.offer.events), (0, 2))
        self.assertEqual(order.invoice.total_toman, 1092000)

    def test_rejection_cutoff(self):
        order, url = self.place()
        self.client.post(url, {"image": ReceiptImage()})
        self.clock.return_value = NOW.replace(minute=50)
        ReviewReceiptAction(order.pk, ReceiptModel.objects.get().pk, self.staff, ReceiptModel.Status.REJECTED, "ناخوانا")
        order.refresh_from_db()
        self.assertEqual(order.offer_deadline, NOW.replace(hour=20, minute=0))
        self.clock.return_value = order.offer_deadline
        self.client.post(url, {"image": ReceiptImage()})
        self.assertEqual(ReceiptModel.objects.count(), 1)
        self.assertEqual(balances(self.offer.events), (0, 0))

    def test_expiry_and_stale_price(self):
        payload = self.review()
        self.offer.quota = Decimal("1.5")
        self.offer.save()
        self.assertEqual(self.client.post(self.url, payload).status_code, 200)
        self.assertFalse(OrderModel.objects.exists())
        self.offer.quota = 8
        self.offer.save()
        order, url = self.place()
        self.clock.return_value += timedelta(minutes=30)
        for _ in range(2):
            call_command("expire_offers")
        self.assertEqual(balances(self.offer.events), (0, 0))
        self.assertFalse(self.client.get(url).context["can_submit"])

    def test_failed_reservation_rolls_back_order_and_keeps_cart(self):
        from django.core.exceptions import ValidationError

        with patch("orders.services.promotional_checkout.record_transition",
                   side_effect=ValidationError("تغییر سهمیه", code="quote_changed")):
            self.client.post(self.url, self.review())
        self.assertFalse(OrderModel.objects.exists())
        self.assertFalse(self.offer.events.exists())
        self.assertEqual(CartLineModel.objects.count(), 1)

    def test_shortages_preserve_six_then_four_and_cancel(self):
        from orders.actions.shortage_actions import ResolveShortageAction

        CartLineModel.objects.update(quantity=10)
        self.offer.customer_limit = 6
        self.offer.save()
        review = self.client.get(self.url).context["form"].initial["review"]
        self.client.post(self.url, {"review": review, "address": ADDRESS, "slot": self.slot.pk})
        order = OrderModel.objects.get()
        receipt = ReceiptModel.objects.create(order=order, image_key="fixture", submitted_at=NOW)
        ReviewReceiptAction(order.pk, receipt.pk, self.staff, "approved")
        revision = 0
        for kept, sold in [(7, 6), (4, 4), (4, 4), (0, 0)]:
            data = dict(unavailable_quantity=10-kept, replaced_quantity=0, substitute_name="",
                        substitute_unit="", substitute_quantity=0, substitute_total_toman=None)
            result = ResolveShortageAction(
                order.pk, self.staff, revision=revision, return_revision=0, phone_agreement="توافق",
                outcome="partial" if kept else "cancelled", lines={order.items.get().pk: data},
            )
            revision = result.pk
            self.assertEqual(result.final_total_toman, kept * 420000 - sold * 84000)
            self.assertEqual(balances(self.offer.events), (0, sold))
            report = offer_report(self.staff, self.offer)
            self.assertEqual(report["sold"], sold)
            self.assertEqual(report["available"], 8 - sold)
            self.assertEqual(report["sales"], 336000 * sold)
            self.assertEqual(report["savings"], 84000 * sold)
            self.assertEqual(report["customers"], int(bool(sold)))

    def test_denied_report_and_resumed_capacity(self):
        from django.core.exceptions import PermissionDenied
        from catalog.services.storefront_offers import mark_offers

        with self.assertRaises(PermissionDenied):
            offer_report(self.user, self.offer)
        order, _ = self.place()
        product = self.offer.product
        mark_offers(self.user, [product])
        self.assertIsNone(product.deal)
        self.clock.return_value = order.offer_deadline
        mark_offers(self.user, [product])
        self.assertEqual(product.deal.available, 2)
        self.assertEqual(offer_report(self.staff, self.offer)["held"], 0)

    def test_storefront_split_and_private_allowance(self):
        self.assertContains(self.client.get("/"), "پیشنهادهای ویژه")
        page = self.client.get(reverse("cart:detail"))
        for text in ("۶۷۲٬۰۰۰", "۴۲۰٬۰۰۰", "۱٬۰۹۲٬۰۰۰", "۱۶۸٬۰۰۰", "قیمت عادی"):
            self.assertContains(page, text)
        order, _ = self.place()
        self.assertNotContains(self.client.get("/"), "پیشنهادهای ویژه")
        self.client.force_login(self.staff)
        self.assertContains(self.client.get("/"), "پیشنهادهای ویژه")
        report = self.client.get(reverse("back_office:offer_report", args=[self.offer.pk]))
        self.assertContains(report, reverse("back_office:order_detail", args=[order.pk]))
        self.offer.quota = 2
        self.offer.save()
        self.assertNotContains(self.client.get("/"), "پیشنهادهای ویژه")
        self.clock.return_value = order.offer_deadline
        self.assertContains(self.client.get("/"), "پیشنهادهای ویژه")
        self.offer.product.category.is_active = False
        self.offer.product.category.save()
        self.assertNotContains(self.client.get("/"), "پیشنهادهای ویژه")

    def test_staff_and_invoice_show_original_net_after_catalog_changes(self):
        order, url = self.place()
        self.client.post(url, {"image": ReceiptImage()})
        ReviewReceiptAction(order.pk, ReceiptModel.objects.get().pk, self.staff, "approved")
        product = self.offer.product
        product.sale_price_toman = 610000
        product.save()
        self.assertContains(self.client.get(url), "۱٬۰۹۲٬۰۰۰")
        self.client.force_login(self.staff)
        detail = self.client.get(reverse("back_office:order_detail", args=[order.pk]))
        self.assertContains(detail, "۱٬۰۹۲٬۰۰۰")
        self.assertContains(detail, "۱۶۸٬۰۰۰")
        self.assertNotContains(detail, "۶۱۰٬۰۰۰")

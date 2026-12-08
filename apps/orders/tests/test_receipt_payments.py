from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.test import Client, TestCase
from django.urls import reverse

from accounts.models import UserModel
from cart.models import CartLineModel
from orders.models import BankTransferSettingsModel, DeliveryClosureModel, InvoiceModel, OrderModel, ReceiptModel
from orders.tests.fixtures import ADDRESS, NOW, CreateCheckoutFixture, ReceiptImage


CUTOFF = NOW.replace(hour=20, minute=0)
DELIVERY_START = (NOW + timedelta(days=1)).replace(hour=8, minute=0)


class ReceiptPaymentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.customer, cls.product, cls.policy, cls.slot = CreateCheckoutFixture()
        cls.staff = UserModel.objects.create_superuser("09120000000", full_name="پشتیبان")
        cls.other = UserModel.objects.create_user("09120000001")

    def setUp(self):
        media = TemporaryDirectory()
        self.addCleanup(media.cleanup)
        self.receipt_root = Path(media.name)
        self.enterContext(self.settings(RECEIPT_ROOT=self.receipt_root))
        self.clock = self.enterContext(patch("django.utils.timezone.now", return_value=NOW))
        self.client.force_login(self.customer)
        self.checkout_url = reverse("orders:checkout")

    def checkout_data(self):
        review = self.client.get(self.checkout_url).context["form"].initial["review"]
        return {"review": review, "slot": self.slot.pk, "address": ADDRESS}

    def place_order(self):
        response = self.client.post(self.checkout_url, self.checkout_data())
        self.assertEqual(response.status_code, 302)
        return OrderModel.objects.get(), response.url

    def submit(self, order_url, image=None):
        return self.client.post(order_url, {"image": ReceiptImage() if image is None else image})

    def review(self, receipt, decision, **data):
        url = reverse("back_office:review_receipt", args=[receipt.order_id, receipt.pk])
        return self.client.post(url, {"decision": decision, **data})

    def test_bank_settings_require_admin_and_validate_destination(self):
        admin_url = reverse("admin:orders_banktransfersettingsmodel_change", args=[1])
        self.assertEqual(self.client.get(admin_url).status_code, 302)
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(admin_url).status_code, 200)
        response = self.client.post(admin_url, {
            "bank_name": "Example", "account_holder": "Coffee House",
            "destination": "123", "support_phone": "02100000000",
        })
        self.assertContains(response, "Enter a 16-digit card or Iranian IBAN.")

    def test_receipt_state_and_invoice_uniqueness_are_constrained(self):
        order, order_url = self.place_order()
        self.submit(order_url)
        receipt = order.receipts.get()
        with self.assertRaises(IntegrityError), transaction.atomic():
            ReceiptModel.objects.create(order=order, image_key="another.png", submitted_at=NOW)
        with self.assertRaises(IntegrityError), transaction.atomic():
            ReceiptModel.objects.filter(pk=receipt.pk).update(status=ReceiptModel.Status.APPROVED)

        self.client.force_login(self.staff)
        self.review(receipt, "approved")
        with self.assertRaises(IntegrityError), transaction.atomic():
            InvoiceModel.objects.create(order=order, issued_at=NOW, total_toman=order.total_toman)

    def test_checkout_configuration_and_zero_total_preserve_cart(self):
        old_checkout = self.checkout_data()
        self.assertContains(self.client.get(self.checkout_url), "۲۰:۰۰")
        BankTransferSettingsModel.objects.all().delete()
        self.assertContains(self.client.post(self.checkout_url, old_checkout), "پرداخت با رسید در حال حاضر در دسترس نیست.")
        self.assertEqual(CartLineModel.objects.count(), 1)
        self.assertFalse(OrderModel.objects.exists())

        type(self.product).objects.filter(pk=self.product.pk).update(sale_price_toman=0)
        CartLineModel.objects.update(confirmed_unit_price_toman=0)
        self.assertContains(self.client.get(self.checkout_url), "مبلغ سفارش صفر است.")
        self.assertEqual(CartLineModel.objects.count(), 1)
        self.assertFalse(OrderModel.objects.exists())

    def test_destination_changes_and_legacy_snapshot_only_after_owner_get(self):
        order, order_url = self.place_order()
        original_destination = order.bank_destination["destination"]
        BankTransferSettingsModel.objects.update(destination="4444333322221111")
        self.assertContains(self.client.get(order_url), original_destination)
        self.assertNotContains(self.client.get(order_url), "4444333322221111")

        order.bank_destination = {}
        order.save(update_fields=["bank_destination"])
        self.assertContains(self.submit(order_url), "صفحهٔ سفارش را دوباره باز کنید.")
        self.assertFalse(ReceiptModel.objects.exists())
        self.assertContains(self.client.get(order_url), "4444333322221111")
        order.refresh_from_db()
        self.assertEqual(order.bank_destination["destination"], "4444333322221111")
        BankTransferSettingsModel.objects.update(destination="2222111133334444")
        self.assertContains(self.client.get(order_url), "4444333322221111")

    def test_legacy_order_without_snapshot_does_not_get_instructions_after_cutoff(self):
        order, order_url = self.place_order()
        OrderModel.objects.filter(pk=order.pk).update(bank_destination={})
        self.clock.return_value = CUTOFF
        self.assertContains(self.client.get(order_url), "مهلت ارسال رسید گذشته است.")
        order.refresh_from_db()
        self.assertFalse(order.bank_destination)
        self.assertContains(self.submit(order_url), "امکان ثبت رسید")
        self.assertFalse(ReceiptModel.objects.exists())

    def test_exclusive_checkout_and_receipt_boundary(self):
        form_data = self.checkout_data()
        self.clock.return_value = CUTOFF
        self.assertContains(self.client.post(self.checkout_url, form_data), "بازهٔ انتخاب‌شده دیگر")
        self.assertEqual(CartLineModel.objects.count(), 1)
        self.clock.return_value = CUTOFF - timedelta(microseconds=1)
        order, order_url = self.place_order()
        self.assertRedirects(self.submit(order_url), order_url, fetch_redirect_response=False)
        self.clock.return_value = CUTOFF
        self.assertContains(self.client.get(order_url), "رسید ثبت شده")
        self.assertContains(self.submit(order_url), "امکان ثبت رسید")
        self.assertEqual(ReceiptModel.objects.filter(order=order).count(), 1)
        self.clock.return_value = DELIVERY_START.replace(hour=0)
        self.client.force_login(self.staff)
        self.assertContains(self.client.get(reverse("back_office:payments")), order.number)

    def test_invalid_images_and_failed_write_leave_no_files(self):
        _, order_url = self.place_order()
        for upload, error in (
            (SimpleUploadedFile("receipt.png", b"not an image"), "یک تصویر سالم"),
            (ReceiptImage("GIF"), "یک تصویر سالم"),
            (SimpleUploadedFile("huge.png", b"x" * 5_000_001), "حداکثر ۵ مگابایت"),
        ):
            with self.subTest(file=upload.name):
                self.assertContains(self.submit(order_url, upload), error)
                self.assertFalse(list(self.receipt_root.iterdir()))
        with patch.object(ReceiptModel.objects, "create", side_effect=IntegrityError):
            with self.assertRaises(IntegrityError):
                self.submit(order_url)
        self.assertFalse(ReceiptModel.objects.exists())
        self.assertFalse(list(self.receipt_root.iterdir()))
        self.assertEqual(OrderModel.objects.get().payment_status, OrderModel.PaymentStatus.PENDING)

    def test_retry_after_rejection_and_private_image_access(self):
        order, order_url = self.place_order()
        self.assertRedirects(self.submit(order_url, ReceiptImage("JPEG")), order_url, fetch_redirect_response=False)
        original = order.receipts.get()
        image_url = reverse("orders:receipt_image", args=[original.pk])
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.customer)
        self.assertEqual(csrf_client.post(order_url, {"image": ReceiptImage()}).status_code, 403)
        response = self.client.get(image_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/jpeg")
        self.assertIn("private", response["Cache-Control"])
        self.assertIn("no-store", response["Cache-Control"])
        self.assertGreater(len(b"".join(response.streaming_content)), 0)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(image_url).status_code, 404)
        self.assertEqual(self.client.get(order_url).status_code, 404)
        self.assertEqual(self.submit(order_url).status_code, 404)
        self.assertEqual(self.review(original, "approved").status_code, 403)
        self.assertEqual(self.client.get(reverse("back_office:payments")).status_code, 403)
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(image_url).status_code, 200)
        self.assertContains(self.review(original, "rejected"), "دلیل رد رسید را وارد کنید.", status_code=400)
        self.assertEqual(self.review(original, "rejected", reason="مبلغ رسید کامل نیست").status_code, 302)
        original.refresh_from_db()
        self.assertEqual((original.reviewed_by, original.reviewed_at), (self.staff, NOW))
        self.client.force_login(self.customer)
        self.assertContains(self.client.get(order_url), "مبلغ رسید کامل نیست")
        self.assertRedirects(self.submit(order_url, ReceiptImage("WEBP")), order_url, fetch_redirect_response=False)
        self.assertCountEqual(order.receipts.values_list("status", flat=True), ["under_review", "rejected"])
        self.assertContains(self.client.get(order_url), "رسید ثبت شده و در انتظار بررسی")
        self.assertEqual(len(list(self.receipt_root.iterdir())), 2)

    def test_late_rejection_displays_support_and_does_not_reopen_upload(self):
        order, order_url = self.place_order()
        self.submit(order_url)
        self.clock.return_value = DELIVERY_START
        self.client.force_login(self.staff)
        self.review(order.receipts.get(), "rejected", reason="تصویر خوانا نیست")
        self.client.force_login(self.customer)
        page = self.client.get(order_url)
        self.assertContains(page, "تصویر خوانا نیست")
        self.assertContains(page, "tel:02100000000")
        self.assertNotContains(page, 'type="file"')
        self.assertContains(self.submit(order_url), "امکان ثبت رسید")
        self.assertEqual(order.receipts.count(), 1)
        self.assertFalse(InvoiceModel.objects.exists())

    def test_approval_is_atomic_and_invoice_keeps_item_snapshots(self):
        order, order_url = self.place_order()
        self.submit(order_url)
        receipt = order.receipts.get()
        self.client.force_login(self.staff)
        self.clock.return_value = DELIVERY_START - timedelta(minutes=30)
        with patch.object(InvoiceModel.objects, "create", side_effect=IntegrityError):
            with self.assertRaises(IntegrityError):
                self.review(receipt, "approved")
        order.refresh_from_db()
        receipt.refresh_from_db()
        self.assertEqual(order.payment_status, OrderModel.PaymentStatus.UNDER_REVIEW)
        self.assertEqual(receipt.status, ReceiptModel.Status.UNDER_REVIEW)

        self.assertEqual(self.review(receipt, "approved").status_code, 302)
        order.refresh_from_db()
        self.assertEqual((order.payment_status, order.status), ("paid", "ready_for_sourcing"))
        invoice = order.invoice
        self.assertEqual(invoice.total_toman, 12501)
        self.assertEqual(invoice.issued_at, self.clock.return_value)
        self.assertEqual(self.review(receipt, "rejected", reason="replayed").status_code, 302)
        self.assertEqual(InvoiceModel.objects.count(), 1)
        receipt.refresh_from_db()
        self.assertEqual(receipt.status, ReceiptModel.Status.APPROVED)

        type(self.product).objects.filter(pk=self.product.pk).update(name="New Name", sale_price_toman=99999)
        self.client.force_login(self.customer)
        page = self.client.get(order_url)
        self.assertContains(page, invoice.number)
        self.assertContains(page, "قهوهٔ نمونه")
        self.assertContains(page, "12501")
        self.assertNotContains(page, "New Name")
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(order_url).status_code, 404)

    def test_payment_and_delivery_workspaces_cover_late_approval_and_reschedule(self):
        order, order_url = self.place_order()
        self.assertEqual(self.client.get(reverse("back_office:orders")).status_code, 403)
        self.submit(order_url)
        receipt = order.receipts.get()
        self.clock.return_value = DELIVERY_START
        self.client.force_login(self.staff)
        orders_url = reverse("back_office:orders")
        detail_url = reverse("back_office:order_detail", args=[order.pk])
        payment_url = reverse("back_office:payments")
        self.assertContains(self.client.get(payment_url), order.number)
        self.assertContains(self.client.get(orders_url, {"q": "۰۹۱۲۳۴۵۶۷۸۹", "payment": "under_review"}), order.number)
        self.assertNotContains(self.client.get(orders_url, {"queue": "ready_for_sourcing"}), order.number)
        self.review(receipt, "approved")
        order.refresh_from_db()
        self.assertEqual(order.status, OrderModel.Status.NEEDS_COORDINATION)
        self.assertNotContains(self.client.get(payment_url), order.number)
        self.assertContains(self.client.get(orders_url, {"queue": "needs_coordination"}), order.number)
        self.assertContains(self.client.get(reverse("back_office:dashboard")), "پرداخت تأیید شده")

        scheduled_date = order.delivery_date + timedelta(days=7)
        form = self.client.get(detail_url).context["coordination_form"]
        coordination_url = reverse("back_office:coordinate_order", args=[order.pk])
        data = {"date": scheduled_date, "slot": self.slot.pk, "note": "تاریخ جدید با مشتری هماهنگ شد.", "windows": form.initial["windows"]}
        self.assertContains(
            self.client.post(coordination_url, {**data, "date": order.delivery_date}),
            "بازهٔ انتخاب‌شده دیگر", status_code=400,
        )
        self.assertFalse(type(order).objects.filter(coordination__isnull=False).exists())
        closure = DeliveryClosureModel.objects.create(date=scheduled_date)
        self.assertContains(self.client.post(coordination_url, data), "بازهٔ انتخاب‌شده دیگر", status_code=400)
        closure.delete()
        self.slot.label = "صبح جدید"
        self.slot.save(update_fields=["label"])
        self.assertContains(self.client.post(coordination_url, data), "بازهٔ انتخاب‌شده دیگر", status_code=400)
        data["windows"] = self.client.get(detail_url).context["coordination_form"].initial["windows"]
        self.assertRedirects(self.client.post(coordination_url, data), detail_url)
        order.refresh_from_db()
        self.assertEqual(order.status, OrderModel.Status.READY_FOR_SOURCING)
        self.assertEqual(order.current_delivery.delivery_date, scheduled_date)
        self.assertNotEqual(order.delivery_date, scheduled_date)
        detail = self.client.get(detail_url)
        self.assertContains(detail, "صبح جدید")
        self.assertContains(detail, data["note"])
        self.assertContains(self.client.get(orders_url, {"date": scheduled_date, "queue": "ready_for_sourcing"}), order.number)
        self.assertNotContains(self.client.get(orders_url, {"date": order.delivery_date}), order.number)
        self.client.force_login(self.customer)
        confirmation = self.client.get(order_url)
        self.assertContains(confirmation, "صبح جدید")
        self.assertContains(confirmation, order.invoice.number)
        self.assertContains(confirmation, "12501")

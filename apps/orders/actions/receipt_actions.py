import logging
from datetime import datetime
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from orders.models import InvoiceModel, OrderModel, ReceiptModel
from orders.receipt_storage import GetReceiptStorage
from orders.services.delivery_service import TEHRAN
from orders.services.promotional_checkout import expire_order, payment_window, settle_holds
from orders.services.payment_service import GetBankSettings, ReceiptSubmissionOpen


logger = logging.getLogger(__name__)


@transaction.atomic
def SetLegacyBankDestination(order_id):
    order = OrderModel.objects.select_for_update().get(pk=order_id)
    if not order.bank_destination and ReceiptSubmissionOpen(order, timezone.now()):
        bank_settings = GetBankSettings()
        if bank_settings is not None:
            order.bank_destination = bank_settings.snapshot()
            order.save(update_fields=["bank_destination"])
    return order.bank_destination


def SubmitReceiptAction(order_id, customer_id, image, extension):
    storage = GetReceiptStorage()
    image_key = None
    try:
        with transaction.atomic():
            order = OrderModel.objects.select_for_update().get(pk=order_id, customer_id=customer_id)
            submitted_at = timezone.now()
            if not ReceiptSubmissionOpen(order, submitted_at):
                raise ValidationError("در حال حاضر امکان ثبت رسید برای این سفارش وجود ندارد.")
            if not order.bank_destination:
                raise ValidationError("برای دریافت اطلاعات واریز، صفحهٔ سفارش را دوباره باز کنید.")

            image_key = storage.get_available_name(f"{uuid4().hex}{extension}")
            image_key = storage.save(image_key, image)
            receipt = ReceiptModel.objects.create(order=order, image_key=image_key, submitted_at=submitted_at)
            order.payment_status = OrderModel.PaymentStatus.UNDER_REVIEW
            order.save(update_fields=["payment_status"])
    except Exception:
        if image_key is not None:
            try:
                storage.delete(image_key)
            except OSError:
                logger.exception("Could not remove a receipt file after its submission failed")
        raise
    return receipt


@transaction.atomic
def ReviewReceiptAction(order_id, receipt_id, reviewer, decision, reason=""):
    order = OrderModel.objects.select_for_update().get(pk=order_id)
    receipt = ReceiptModel.objects.get(order=order, pk=receipt_id)
    if receipt.status != ReceiptModel.Status.UNDER_REVIEW:
        return receipt, False

    approved = decision == ReceiptModel.Status.APPROVED
    reason = reason.strip()
    if not approved and (decision != ReceiptModel.Status.REJECTED or not reason or len(reason) > 1000):
        raise ValidationError("دلیل رد رسید را وارد کنید.")

    reviewed_at = timezone.now()
    receipt.status = decision
    receipt.reviewed_by = reviewer
    receipt.reviewed_at = reviewed_at
    receipt.rejection_reason = "" if approved else reason
    receipt.save(update_fields=["status", "reviewed_by", "reviewed_at", "rejection_reason"])

    if approved:
        original_start = datetime.combine(order.delivery_date, order.delivery_window_start, tzinfo=TEHRAN)
        if order.offer_deadline:
            settle_holds(order, "consume")
        order.payment_status = OrderModel.PaymentStatus.PAID
        order.status = (
            OrderModel.Status.READY_FOR_SOURCING
            if reviewed_at < original_start
            else OrderModel.Status.NEEDS_COORDINATION
        )
        InvoiceModel.objects.create(order=order, issued_at=reviewed_at, total_toman=order.total_toman,
                                    discount_toman=order.discount_toman)
    else:
        order.payment_status = OrderModel.PaymentStatus.REJECTED
        if order.offer_deadline:
            order.offer_deadline = payment_window(order.delivery_date, reviewed_at)
    order.save(update_fields=["status", "payment_status", "offer_deadline"])
    if not approved and order.offer_deadline and reviewed_at >= order.offer_deadline:
        expire_order(order.pk)
    return receipt, True

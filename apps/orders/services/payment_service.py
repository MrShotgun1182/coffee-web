from datetime import datetime, timedelta

from orders.models import BankTransferSettingsModel, OrderModel
from orders.services.delivery_service import CUTOFF, TEHRAN


def GetBankSettings():
    return BankTransferSettingsModel.objects.filter(pk=1).first()


def PaymentPrerequisiteError(total_toman, bank_settings):
    if total_toman <= 0:
        return "مبلغ سفارش صفر است. برای ثبت سفارش با پشتیبانی تماس بگیرید."
    if bank_settings is None:
        return "پرداخت با رسید در حال حاضر در دسترس نیست."
    return ""


def ReceiptDeadline(order):
    return datetime.combine(order.delivery_date - timedelta(days=1), CUTOFF, tzinfo=TEHRAN)


def ReceiptSubmissionOpen(order, now):
    return (
        now < ReceiptDeadline(order)
        and order.total_toman > 0
        and order.payment_status in {OrderModel.PaymentStatus.PENDING, OrderModel.PaymentStatus.REJECTED}
    )

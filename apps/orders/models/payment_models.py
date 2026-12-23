from uuid import uuid4

from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models


class BankTransferSettingsModel(models.Model):
    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    bank_name = models.CharField(max_length=100)
    account_holder = models.CharField(max_length=150)
    destination = models.CharField(
        "card or IBAN",
        max_length=26,
        validators=[RegexValidator(r"\A(?:[0-9]{16}|IR[0-9]{24})\Z", "Enter a 16-digit card or Iranian IBAN.")],
    )
    support_phone = models.CharField(
        max_length=20,
        validators=[RegexValidator(r"\A\+?[0-9]{7,15}\Z", "Enter a valid support phone number.")],
    )

    class Meta:
        verbose_name_plural = "bank transfer settings"
        constraints = [models.CheckConstraint(condition=models.Q(id=1), name="orders_bank_settings_singleton")]

    def snapshot(self):
        return {
            "bank_name": self.bank_name,
            "account_holder": self.account_holder,
            "destination": self.destination,
        }

    def __str__(self):
        return "Bank transfer settings"


class ReceiptModel(models.Model):
    class Status(models.TextChoices):
        UNDER_REVIEW = "under_review", "در انتظار بررسی"
        APPROVED = "approved", "تأیید شده"
        REJECTED = "rejected", "رد شده"

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    order = models.ForeignKey("orders.OrderModel", on_delete=models.PROTECT, related_name="receipts")
    image_key = models.CharField(max_length=100, unique=True)
    submitted_at = models.DateTimeField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.UNDER_REVIEW)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True)
    reviewed_at = models.DateTimeField(null=True)
    rejection_reason = models.TextField(blank=True, max_length=1000)

    class Meta:
        ordering = ("-submitted_at", "-pk")
        constraints = [
            models.UniqueConstraint(
                fields=("order",), condition=models.Q(status="under_review"), name="orders_one_pending_receipt",
            ),
            models.UniqueConstraint(
                fields=("order",), condition=models.Q(status="approved"), name="orders_one_approved_receipt",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(status="under_review", reviewed_by__isnull=True, reviewed_at__isnull=True)
                    | models.Q(status__in=("approved", "rejected"), reviewed_by__isnull=False, reviewed_at__isnull=False)
                ),
                name="orders_receipt_reviewer_matches_state",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(status="rejected") & ~models.Q(rejection_reason="")
                    | models.Q(status__in=("under_review", "approved"), rejection_reason="")
                ),
                name="orders_receipt_reason_matches_state",
            ),
        ]


def GenerateInvoiceNumber():
    return f"INV-{uuid4().hex.upper()}"


class InvoiceModel(models.Model):
    discount_toman = models.PositiveBigIntegerField(default=0)
    order = models.OneToOneField("orders.OrderModel", on_delete=models.PROTECT, related_name="invoice")
    number = models.CharField(max_length=40, unique=True, default=GenerateInvoiceNumber, editable=False)
    issued_at = models.DateTimeField()
    total_toman = models.DecimalField(max_digits=40, decimal_places=0)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(total_toman__gt=0), name="orders_invoice_total_positive"),
        ]


class DeliveryCoordinationModel(models.Model):
    order = models.OneToOneField("orders.OrderModel", on_delete=models.PROTECT, related_name="coordination")
    delivery_date = models.DateField()
    delivery_window_label = models.CharField(max_length=80)
    delivery_window_start = models.TimeField()
    delivery_window_end = models.TimeField()
    note = models.TextField(max_length=1000)
    coordinated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    coordinated_at = models.DateTimeField()

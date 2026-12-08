from uuid import uuid4

from django.conf import settings
from django.db import models

from catalog.models import ProductModel


def GenerateOrderNumber() -> str:
    return uuid4().hex.upper()


class OrderModel(models.Model):
    class Status(models.TextChoices):
        AWAITING_PAYMENT = "awaiting_payment", "در انتظار پرداخت"
        READY_FOR_SOURCING = "ready_for_sourcing", "آماده برای تأمین"
        NEEDS_COORDINATION = "needs_coordination", "نیازمند هماهنگی تحویل"

    class PaymentStatus(models.TextChoices):
        PENDING = "pending", "پرداخت‌نشده"
        UNDER_REVIEW = "under_review", "در انتظار بررسی رسید"
        REJECTED = "rejected", "رسید رد شده"
        PAID = "paid", "پرداخت تأیید شده"

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    number = models.CharField(max_length=50, unique=True, default=GenerateOrderNumber, editable=False)
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders")
    checkout_attempt = models.UUIDField(editable=False)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AWAITING_PAYMENT)
    payment_status = models.CharField(max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)
    delivery_address = models.TextField(max_length=1000)
    delivery_date = models.DateField()
    delivery_slot = models.ForeignKey("orders.DeliverySlotModel", on_delete=models.SET_NULL, null=True)
    delivery_window_label = models.CharField(max_length=80)
    delivery_window_start = models.TimeField()
    delivery_window_end = models.TimeField()
    total_toman = models.DecimalField(max_digits=40, decimal_places=0)
    bank_destination = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def current_delivery(self):
        return getattr(self, "coordination", None) or self

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("customer", "checkout_attempt"), name="orders_customer_attempt_unique"),
            models.CheckConstraint(condition=models.Q(total_toman__gte=0), name="orders_total_nonnegative"),
        ]


class OrderItemModel(models.Model):
    order = models.ForeignKey(OrderModel, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(ProductModel, on_delete=models.SET_NULL, null=True)
    product_name = models.CharField(max_length=255)
    sku = models.CharField(max_length=80)
    unit = models.CharField(max_length=10, choices=ProductModel.Unit.choices)
    unit_quantity = models.DecimalField(max_digits=18, decimal_places=3)
    quantity = models.DecimalField(max_digits=18, decimal_places=3)
    unit_price_toman = models.DecimalField(max_digits=18, decimal_places=0)
    amount_toman = models.DecimalField(max_digits=33, decimal_places=0)

    class Meta:
        ordering = ("product_name", "sku", "id")
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gt=0, unit_quantity__gt=0, unit_price_toman__gte=0, amount_toman__gte=0),
                name="orders_item_valid_quantity_and_amount",
            ),
        ]

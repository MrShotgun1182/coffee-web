from django.conf import settings
from django.db import models

from .order_models import OrderItemModel, OrderModel


class ShortageResolutionModel(models.Model):
    class Outcome(models.TextChoices):
        PARTIAL = "partial", "پذیرش اقلام موجود"
        SUBSTITUTED = "substituted", "پذیرش کالای جایگزین"
        CANCELLED = "cancelled", "لغو کل سفارش"

    order = models.ForeignKey(OrderModel, on_delete=models.PROTECT, related_name="shortage_resolutions")
    outcome = models.CharField(max_length=15, choices=Outcome.choices)
    fulfillment_status = models.CharField(max_length=20, choices=OrderModel.Status.choices)
    phone_agreement = models.TextField(max_length=1000)
    final_total_toman = models.DecimalField(max_digits=40, decimal_places=0)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-pk",)
        constraints = [
            models.CheckConstraint(condition=models.Q(final_total_toman__gte=0), name="orders_final_total_nonnegative"),
        ]


class ShortageLineModel(models.Model):
    discount_toman = models.PositiveBigIntegerField(default=0)
    resolution = models.ForeignKey(ShortageResolutionModel, on_delete=models.PROTECT, related_name="lines")
    original_item = models.ForeignKey(OrderItemModel, on_delete=models.PROTECT)
    unavailable_quantity = models.DecimalField(max_digits=18, decimal_places=3)
    final_quantity = models.DecimalField(max_digits=18, decimal_places=3)
    final_amount_toman = models.DecimalField(max_digits=33, decimal_places=0)
    replaced_quantity = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    substitute_name = models.CharField(max_length=255, blank=True)
    substitute_unit = models.CharField(max_length=40, blank=True)
    substitute_quantity = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    substitute_total_toman = models.DecimalField(max_digits=33, decimal_places=0, default=0)

    class Meta:
        ordering = ("pk",)
        constraints = [
            models.UniqueConstraint(fields=("resolution", "original_item"), name="orders_shortage_line_unique"),
            models.CheckConstraint(
                condition=models.Q(
                    unavailable_quantity__gte=0, final_quantity__gte=0, final_amount_toman__gte=0,
                    replaced_quantity__gte=0, replaced_quantity__lte=models.F("unavailable_quantity"),
                    substitute_quantity__gte=0, substitute_total_toman__gte=0,
                ),
                name="orders_shortage_line_nonnegative",
            ),
        ]


class ManualReturnModel(models.Model):
    order = models.ForeignKey(OrderModel, on_delete=models.PROTECT, related_name="manual_returns")
    resolution = models.ForeignKey(ShortageResolutionModel, on_delete=models.PROTECT)
    amount_toman = models.DecimalField(max_digits=40, decimal_places=0)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-pk",)
        constraints = [
            models.CheckConstraint(condition=models.Q(amount_toman__gt=0), name="orders_manual_return_positive"),
        ]

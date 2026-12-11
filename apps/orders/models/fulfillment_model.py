from django.conf import settings
from django.db import models

from .order_models import OrderModel


FULFILLMENT_STATES = (
    OrderModel.Status.READY_FOR_SOURCING,
    OrderModel.Status.SOURCING,
    OrderModel.Status.OUT_FOR_DELIVERY,
    OrderModel.Status.DELIVERED,
)


class FulfillmentTransitionModel(models.Model):
    order = models.ForeignKey(OrderModel, on_delete=models.PROTECT, related_name="fulfillment_transitions")
    previous_status = models.CharField(max_length=20, choices=OrderModel.Status.choices)
    new_status = models.CharField(max_length=20, choices=OrderModel.Status.choices)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    recorded_at = models.DateTimeField(auto_now_add=True)
    reason = models.TextField(max_length=1000, blank=True)

    class Meta:
        ordering = ("-pk",)

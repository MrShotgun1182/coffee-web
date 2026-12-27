from django.conf import settings
from django.db import models
from django.db.models import F, Q


class AppendOnly(models.Model):
    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValueError("Frozen promotion records cannot be edited.")
        kwargs["force_insert"] = True
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Append a compensating event instead.")


class PriceAllocation(AppendOnly):
    item = models.ForeignKey("OrderItemModel", on_delete=models.PROTECT, related_name="portions")
    offer = models.ForeignKey("catalog.ProductOffer", null=True, on_delete=models.PROTECT)
    offer_version = models.PositiveIntegerField(null=True)
    percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    source = models.CharField(max_length=10, choices=[("regular", "Regular"), ("offer", "Offer"),
                                                     ("points", "Points")])
    unit = models.CharField(max_length=10)
    quantity = models.DecimalField(max_digits=18, decimal_places=3)
    base_price = models.DecimalField(max_digits=18, decimal_places=0)
    gross = models.DecimalField(max_digits=33, decimal_places=0)
    discount = models.DecimalField(max_digits=33, decimal_places=0)
    net = models.DecimalField(max_digits=33, decimal_places=0)
    points = models.PositiveBigIntegerField(default=0)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(quantity__gt=0, base_price__gte=0, discount__gte=0, net__gte=0,
                            net=F("gross") - F("discount")), name="portion_amounts",
            ),
            models.CheckConstraint(
                condition=(
                    Q(source="offer", offer__isnull=False, offer_version__isnull=False,
                      percent__range=(1, 99), points=0, discount__gt=0)
                    | Q(source="regular", offer__isnull=True, points=0, discount=0, percent=0)
                    | Q(source="points", offer__isnull=True, points__gt=0, discount__gt=0, percent=0)
                ), name="portion_one_benefit",
            ),
        ]


class AllocationEvent(AppendOnly):
    allocation = models.ForeignKey(PriceAllocation, on_delete=models.PROTECT, related_name="events")
    offer = models.ForeignKey("catalog.ProductOffer", on_delete=models.PROTECT, related_name="events")
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    operation = models.CharField(max_length=128)
    transition = models.CharField(max_length=16)
    quantity = models.DecimalField(max_digits=18, decimal_places=3)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["offer", "customer", "transition"])]
        constraints = [
            models.UniqueConstraint(fields=["allocation", "operation", "transition"], name="allocation_once"),
            models.CheckConstraint(condition=Q(quantity__gt=0), name="allocation_quantity_positive"),
            models.CheckConstraint(condition=Q(transition__in=["hold", "consume", "release", "reverse"]),
                                   name="allocation_transition"),
        ]

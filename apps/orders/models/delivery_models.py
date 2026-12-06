from datetime import timedelta
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models.functions import Trim
from django.db.models.lookups import Exact


WEEKDAYS = (
    (0, "Monday"), (1, "Tuesday"), (2, "Wednesday"), (3, "Thursday"),
    (4, "Friday"), (5, "Saturday"), (6, "Sunday"),
)


def ValidateServiceWeekdays(value: list[int]) -> None:
    if not isinstance(value, list) or any(type(day) is not int or day not in range(7) for day in value):
        raise ValidationError("Select valid service weekdays.")


class DeliveryPolicyModel(models.Model):
    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    service_weekdays = models.JSONField(default=list, blank=True, validators=[ValidateServiceWeekdays])
    coverage_notice = models.TextField(blank=True, max_length=1000)

    class Meta:
        verbose_name_plural = "delivery policy"
        constraints = [
            models.CheckConstraint(condition=models.Q(id=1), name="orders_delivery_policy_singleton"),
        ]

    def __str__(self) -> str:
        return "Delivery policy"


class DeliveryClosureModel(models.Model):
    date = models.DateField(unique=True)

    class Meta:
        ordering = ("date",)

    def __str__(self) -> str:
        return self.date.isoformat()


class DeliverySlotModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    label = models.CharField(max_length=80)
    start_time = models.TimeField()
    end_time = models.TimeField()
    sort_order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("sort_order", "start_time", "id")
        constraints = [
            models.CheckConstraint(
                condition=Exact(models.F("end_time") - models.F("start_time"), timedelta(hours=2)),
                name="orders_slot_same_day_two_hours",
                violation_error_message="Enter a two-hour window within one day.",
            ),
            models.CheckConstraint(
                condition=~Exact(Trim("label"), ""), name="orders_slot_label_not_blank",
            ),
        ]

    def __str__(self) -> str:
        return self.label

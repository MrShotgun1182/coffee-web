from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from orders.models import DeliveryClosureModel, DeliveryPolicyModel, DeliverySlotModel


TEHRAN = ZoneInfo("Asia/Tehran")
CUTOFF = time(20)


@dataclass(frozen=True)
class DeliveryOptions:
    date: date
    coverage_notice: str
    slots: list[DeliverySlotModel]


def GetAvailableSlots(delivery_date: date, now: datetime) -> DeliveryOptions:
    policy = DeliveryPolicyModel.objects.filter(pk=1).first()
    notice = policy.coverage_notice.strip() if policy else ""
    if (
        not notice or delivery_date.weekday() not in policy.service_weekdays
        or DeliveryClosureModel.objects.filter(date=delivery_date).exists()
    ):
        return DeliveryOptions(delivery_date, notice, [])
    slots = [
        slot for slot in DeliverySlotModel.objects.filter(is_active=True)
        if datetime.combine(delivery_date, slot.start_time, tzinfo=TEHRAN) > now
    ]
    return DeliveryOptions(delivery_date, notice, slots)


def GetDeliveryOptionsService(now: datetime) -> DeliveryOptions:
    local_now = now.astimezone(TEHRAN)
    tomorrow = local_now.date() + timedelta(days=1)
    options = GetAvailableSlots(tomorrow, now)
    if local_now.time() >= CUTOFF:
        return DeliveryOptions(tomorrow, options.coverage_notice, [])
    return options

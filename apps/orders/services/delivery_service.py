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


def GetDeliveryOptionsService(now: datetime) -> DeliveryOptions:
    local_now = now.astimezone(TEHRAN)
    tomorrow = local_now.date() + timedelta(days=1)
    policy = DeliveryPolicyModel.objects.filter(pk=1).first()
    notice = policy.coverage_notice.strip() if policy else ""
    if (
        not notice or tomorrow.weekday() not in policy.service_weekdays
        or local_now.time() > CUTOFF
        or DeliveryClosureModel.objects.filter(date=tomorrow).exists()
    ):
        return DeliveryOptions(tomorrow, notice, [])
    return DeliveryOptions(tomorrow, notice, list(DeliverySlotModel.objects.filter(is_active=True)))

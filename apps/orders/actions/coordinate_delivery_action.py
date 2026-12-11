from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from orders.models import DeliveryCoordinationModel, OrderModel, ShortageResolutionModel
from orders.repositories.checkout_repository import LockDeliveryInputsRepository
from orders.services.checkout_review_service import SlotDetailsService
from orders.services.delivery_service import GetAvailableSlots


@transaction.atomic
def CoordinateDeliveryAction(order_id, actor, date, slot_id, shown_window, note):
    order = OrderModel.objects.select_for_update().get(pk=order_id)
    if order.payment_status != OrderModel.PaymentStatus.PAID or order.status != OrderModel.Status.NEEDS_COORDINATION:
        raise ValidationError("این سفارش در انتظار هماهنگی تحویل نیست.")

    if order.shortage_resolutions.values_list("outcome", flat=True).first() == ShortageResolutionModel.Outcome.CANCELLED:
        raise ValidationError("سفارش لغوشده قابل هماهنگی نیست.")

    note = note.strip()
    if not note or len(note) > 1000:
        raise ValidationError("نتیجهٔ هماهنگی با مشتری را وارد کنید.")

    locked = LockDeliveryInputsRepository(slot_id)
    now = timezone.now()
    options = GetAvailableSlots(date, now)
    slot = next((candidate for candidate in options.slots if candidate.pk == slot_id), None)
    if not locked or slot is None or SlotDetailsService(slot) != shown_window:
        raise ValidationError("بازهٔ انتخاب‌شده دیگر در دسترس نیست. یک بازهٔ جدید انتخاب کنید.")

    DeliveryCoordinationModel.objects.create(
        order=order, coordinated_by=actor, coordinated_at=now, note=note,
        delivery_date=date, delivery_window_label=slot.label,
        delivery_window_start=slot.start_time, delivery_window_end=slot.end_time,
    )
    order.status = OrderModel.Status.READY_FOR_SOURCING
    order.save(update_fields=["status"])

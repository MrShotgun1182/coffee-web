from django.core.exceptions import ValidationError
from django.db import transaction

from orders.models import FulfillmentTransitionModel, OrderModel, ShortageResolutionModel
from orders.models.fulfillment_model import FULFILLMENT_STATES


def FulfillmentTargets(order, shortage_outcome):
    if (
        order.payment_status != OrderModel.PaymentStatus.PAID
        or order.status not in FULFILLMENT_STATES
        or shortage_outcome == ShortageResolutionModel.Outcome.CANCELLED
    ):
        return None, None
    index = FULFILLMENT_STATES.index(order.status)
    advance = FULFILLMENT_STATES[index + 1] if index + 1 < len(FULFILLMENT_STATES) else None
    correction = FULFILLMENT_STATES[index - 1] if index else None
    return advance, correction


@transaction.atomic
def TransitionFulfillmentAction(order_id, actor, *, expected_status, revision, target, reason):
    if not actor.is_active or not actor.is_staff:
        raise ValidationError("دسترسی تغییر وضعیت سفارش را ندارید.")
    order = OrderModel.objects.select_for_update().get(pk=order_id)
    current_revision = order.fulfillment_transitions.values_list("pk", flat=True).first() or 0
    if (expected_status, revision) != (order.status, current_revision):
        raise ValidationError("وضعیت سفارش تغییر کرده است. آخرین وضعیت را بررسی کنید.", code="stale")

    outcome = order.shortage_resolutions.values_list("outcome", flat=True).first()
    advance, correction = FulfillmentTargets(order, outcome)
    if target is None or target not in (advance, correction):
        raise ValidationError("این تغییر وضعیت برای سفارش مجاز نیست.")
    reason = reason.strip()
    if target == correction and not 0 < len(reason) <= 1000:
        raise ValidationError("دلیل اصلاح وضعیت را وارد کنید.")

    entry = FulfillmentTransitionModel.objects.create(
        order=order, actor=actor, previous_status=order.status, new_status=target,
        reason=reason if target == correction else "",
    )
    order.status = target
    order.save(update_fields=["status"])
    return entry

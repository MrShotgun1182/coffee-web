from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q, Sum
from django.utils import timezone

from catalog.models import ProductOffer
from orders.models import AllocationEvent


def balances(events):
    totals = events.aggregate(**{
        key: Sum("quantity", filter=Q(transition=key), default=Decimal(0))
        for key in ("hold", "consume", "release", "reverse")
    })
    return (totals["hold"] - totals["consume"] - totals["release"],
            totals["consume"] - totals["reverse"])


def remaining(offer, customer_id):
    shared = offer.quota - sum(balances(offer.events))
    personal = None
    if offer.customer_limit is not None:
        personal = offer.customer_limit - sum(balances(offer.events.filter(customer_id=customer_id)))
    return shared, personal


@transaction.atomic
def record_transition(allocation, operation, transition, quantity):
    offer = ProductOffer.objects.select_for_update().get(pk=allocation.offer_id)
    previous = allocation.events.filter(operation=operation, transition=transition).first()
    if previous:
        if previous.quantity != quantity:
            raise ValidationError("Conflicting allocation retry.")
        return previous
    customer_id = allocation.item.order.customer_id
    held, sold = balances(allocation.events)
    if transition == "hold":
        shared, personal = remaining(offer, customer_id)
        if (not offer.scheduled_at(timezone.now()) or allocation.events.exists() or quantity != allocation.quantity
                or allocation.offer_version != offer.version or allocation.percent != offer.percent
                or allocation.item.product_id != offer.product_id
                or quantity > shared or (personal is not None and quantity > personal)):
            raise ValidationError("Allocation exceeds the approved offer.")
    elif transition not in ("release", "consume", "reverse") or quantity > (
        sold if transition == "reverse" else held
    ):
        raise ValidationError("Invalid allocation transition.")
    event = AllocationEvent(allocation=allocation, offer=offer, customer_id=customer_id,
                            operation=operation, transition=transition, quantity=quantity)
    event.full_clean()
    event.save()
    return event

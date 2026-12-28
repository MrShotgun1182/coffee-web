"""Staff-only reporting from frozen prices and cumulative ledger movements."""
from decimal import Decimal, ROUND_HALF_UP, localcontext

from django.db.models import Q, Sum
from django.utils import timezone

from catalog.services.offers import require_offer_staff
from orders.models import PriceAllocation


def offer_report(actor, offer):
    require_offer_staff(actor)
    now = timezone.now()
    totals = {
        name: Sum("events__quantity", filter=Q(events__transition=name), default=Decimal(0))
        for name in ("hold", "consume", "release", "reverse")
    }
    parts = PriceAllocation.objects.filter(offer=offer).select_related("item__order").annotate(
        **totals,
    ).order_by("-item__order__created_at", "-pk")
    customers = set()
    rows = []
    held = sold = Decimal(0)
    savings = sales = 0
    with localcontext() as ctx:
        ctx.prec = 54
        for part in parts:
            order = part.item.order
            reserved = part.hold - part.release - part.consume
            if (order.offer_deadline and order.offer_deadline <= now
                    and order.payment_status in ("pending", "rejected")):
                reserved = Decimal(0)
            retained = part.consume - part.reverse
            if retained:
                customers.add(order.customer_id)
            gross = (part.gross * retained / part.quantity).to_integral_value(rounding=ROUND_HALF_UP)
            discount = (part.discount * retained / part.quantity).to_integral_value(rounding=ROUND_HALF_UP)
            held += reserved
            sold += retained
            savings += int(discount)
            sales += int(gross - discount)
            rows.append(dict(order=order, sold=retained, held=reserved, reversed=part.reverse,
                             savings=discount, sales=gross - discount))
    available = offer.quota - held - sold
    if offer.paused:
        status = "متوقف"
    elif offer.ends_at and now >= offer.ends_at:
        status = "پایان‌یافته"
    elif offer.starts_at and now < offer.starts_at:
        status = "زمان‌بندی‌شده"
    elif available <= 0:
        status = "اتمام سهمیه"
    else:
        status = "فعال"
    return dict(held=held, sold=sold, available=available, savings=savings, sales=sales,
                customers=len(customers), rows=rows, status=status)

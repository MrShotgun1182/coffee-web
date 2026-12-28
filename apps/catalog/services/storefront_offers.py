from decimal import ROUND_HALF_UP
from zoneinfo import ZoneInfo

from django.conf import settings
from django.db.models import Case, DecimalField, F, Q, Sum, When
from django.utils import timezone

from catalog.models import ProductOffer
from catalog.templatetags.catalog_display import PERSIAN_DIGITS
from loyalty.checkout import jalali


def mark_offers(user, products):
    """Fetch active offers and both usage totals in one query."""
    for product in products:
        product.deal = None
    if not settings.STOREFRONT_OFFERS:
        return products
    now = timezone.now()
    visible = {p.pk: p for p in products if p.can_order}
    # Ignore lapsed unpaid reservations while the expiry worker catches up.
    overdue = Q(
        events__allocation__item__order__offer_deadline__lte=now,
        events__allocation__item__order__payment_status__in=["pending", "rejected"],
    )
    usage = Case(
        When(overdue, then=None),
        When(events__transition="hold", then=F("events__quantity")),
        When(events__transition__in=["release", "reverse"], then=-F("events__quantity")),
        output_field=DecimalField(),
    )
    offers = ProductOffer.objects.filter(
        Q(starts_at=None) | Q(starts_at__lte=now),
        Q(ends_at=None) | Q(ends_at__gt=now),
        product_id__in=visible, paused=False,
    ).annotate(
        used=Sum(usage, default=0),
        personal=Sum(usage, filter=Q(events__customer_id=user.pk), default=0),
    )
    for offer in offers:
        product = visible[offer.product_id]
        offer.shared = offer.quota - offer.used
        offer.available = offer.shared
        if offer.customer_limit is not None:
            offer.available = min(offer.shared, offer.customer_limit - offer.personal)
        offer.available = offer.available // product.quantity_step * product.quantity_step
        saving = (product.sale_price_toman * offer.percent / 100).to_integral_value(rounding=ROUND_HALF_UP)
        if offer.available <= 0 or not saving:
            continue
        offer.price = product.sale_price_toman - saving
        offer.milli = int(offer.available * 1000)
        offer.rate = int(offer.percent * 100)
        if offer.ends_at:
            end = offer.ends_at.astimezone(ZoneInfo("Asia/Tehran"))
            offer.deadline = f"{jalali(end.date())}، ساعت {end:%H:%M}".translate(PERSIAN_DIGITS)
        product.deal = offer
    return products

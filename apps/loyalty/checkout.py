from datetime import datetime, time, timedelta
from uuid import UUID

import jdatetime
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from accounts.models import UserModel
from catalog.templatetags.catalog_display import PERSIAN_DIGITS
from orders.services.delivery_service import TEHRAN
from .dashboard import MONTHS
from .models import RewardCampaign, RewardEntry, RewardHold
from .rewards import Kind, balance, funded_points, reserve, total


def jalali(day):
    date = jdatetime.date.fromgregorian(date=day)
    return f"{date.day} {MONTHS[date.month - 1]} {date.year}".translate(PERSIAN_DIGITS)


def allocate(amounts, discount):
    """Cumulative integer division keeps the exact discount across all lines."""
    gross = sum(amounts)
    cumulative = assigned = 0
    for amount in amounts:
        cumulative += amount
        target = cumulative * discount // gross if gross else 0
        yield target - assigned
        assigned = target


def offer(customer, cart):
    subtotal = int(cart.total_toman)
    for campaign in RewardCampaign.objects.filter(
        expires_at__gt=timezone.now(), minimum_order__lte=subtotal,
        rewardentry__customer=customer,
    ).distinct().order_by("expires_at", "pk"):
        ceiling = min(subtotal - 1, subtotal * campaign.max_percent // 100)
        points = min(balance(campaign, customer), ceiling // campaign.point_value)
        if points > 0:
            return dict(campaign=campaign.pk, points=points, discount=points * campaign.point_value,
                        expires=jalali((campaign.expires_at - timedelta(microseconds=1)).astimezone(TEHRAN).date()))
    return None


def estimates(customer, cart, options, quote, *, standard=None, with_points=None):
    if not options.slots:
        return None
    earliest = datetime.combine(options.date, min(slot.start_time for slot in options.slots), TEHRAN)
    latest = datetime.combine(options.date, max(slot.end_time for slot in options.slots), TEHRAN)
    campaign = RewardCampaign.objects.filter(
        enabled=True, season__starts_at__lte=earliest, season__ends_at__gte=latest, expires_at__gte=latest,
    ).first()
    if not campaign:
        return None
    amounts = [int(row.amount_toman) for row in cart.rows]

    def estimate(discount, plan):
        if plan:
            by_sku = {}
            for part in plan["parts"]:
                sku = part["sku"]
                by_sku[sku] = by_sku.get(sku, 0) + part["discount"]
            discounts = [by_sku[row.line.product.sku] for row in cart.rows]
        else:
            discounts = allocate(amounts, discount)
        eligible = sum(int(row.amount_toman) - part
                       for row, part in zip(cart.rows, discounts)
                       if str(row.line.product_id) in campaign.eligible_products)
        points = eligible // campaign.spend_unit
        return points if funded_points(campaign, timezone.now(), customer.pk, points) else 0

    return {
        "regular": estimate(0, standard),
        "discounted": estimate(quote["discount"] if quote else 0, with_points or standard),
    }


def reserve_quote(customer_id, review, cart):
    customer = UserModel.objects.get(pk=customer_id)
    quote = review.get("reward")
    try:
        if not quote or quote != offer(customer, cart):
            raise ValidationError("Stale quote.")
        return reserve(customer, quote["campaign"], attempt=UUID(review["attempt"]),
                       points=quote["points"], subtotal=int(cart.total_toman))
    except ValidationError as error:
        raise ValidationError("موجودی یا شرایط تخفیف تغییر کرده است. مبلغ جدید را بررسی کنید.",
                              code="quote_changed") from error


def apply_discount(order, items):
    for item, amount in zip(items, allocate([int(i.amount_toman) for i in items], order.discount_toman)):
        item.discount_toman = amount


@transaction.atomic
def restore_points(order, retained_discount):
    """Order is already locked by shortage resolution. Restore only complete points."""
    hold = RewardHold.objects.filter(redeemed_order=order).first()
    if not hold:
        return
    campaign = RewardCampaign.objects.select_for_update().get(pk=hold.campaign_id)
    restored = total(order.rewardentry_set.filter(kind=Kind.RESTORE))
    target = (hold.discount - retained_discount) // campaign.point_value
    if target < restored:
        raise ValidationError("این اصلاح با امتیازهای برگشت‌داده‌شده سازگار نیست.")
    if target > restored:
        RewardEntry.objects.create(campaign=campaign, customer_id=order.customer_id, order=order,
                                   kind=Kind.RESTORE, points=target - restored)


def restore_expired(order):
    """Called under the order lock. Pending reviews can still be approved."""
    from orders.services.payment_service import ReceiptDeadline

    if (order.discount_toman and order.payment_status in
            (order.PaymentStatus.PENDING, order.PaymentStatus.REJECTED)
            and timezone.now() >= ReceiptDeadline(order)):
        restore_points(order, 0)

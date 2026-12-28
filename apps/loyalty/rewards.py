"""Funded purchase points. All monetary values are integer toman."""
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q, Sum
from django.utils import timezone

from catalog.models import ProductModel
from orders.models import OrderModel
from .models import Audit, GrantWindow, RewardCampaign, RewardEntry, RewardHold
from .scoring import delivery_time, merchandise
from .services import authorize

Kind = RewardEntry.Kind


@transaction.atomic
def set_grants(actor, campaign_id, *, enabled):
    authorize(actor, "fund_rewards")
    campaign = RewardCampaign.objects.select_for_update().get(pk=campaign_id)
    now = timezone.now()
    if type(enabled) is not bool:
        raise ValidationError("Specify a grant state.")
    if enabled == campaign.enabled:
        return
    if enabled:
        campaign.full_clean()
        products = campaign.eligible_products
        if (not campaign.season.published_at or now >= min(campaign.season.ends_at, campaign.expires_at)
                or not isinstance(products, list) or not all(isinstance(p, str) for p in products)
                or sorted(products) != sorted(str(pk) for pk in ProductModel.objects.filter(
                    pk__in=products).values_list("pk", flat=True))):
            raise ValidationError("A published campaign and eligible product IDs are required.")
        GrantWindow.objects.create(campaign=campaign, start=now)
    else:
        campaign.grantwindow_set.filter(end=None).update(end=now)
    campaign.enabled = enabled
    campaign.save(update_fields=["enabled"])
    Audit.objects.create(actor=actor, season=campaign.season,
                         action="grants_enabled" if enabled else "grants_paused")


def total(entries):
    return int(entries.aggregate(value=Sum("points"))["value"] or 0)


def holds(campaign, now):
    return campaign.rewardhold_set.filter(
        redeemed_order=None, released_at=None, expires_at__gt=now,
    )


def balance(campaign, customer):
    now = timezone.now()
    if now >= campaign.expires_at:
        return 0
    return max(0, total(campaign.rewardentry_set.filter(customer=customer))
               - total(holds(campaign, now).filter(customer=customer)))


def funded_points(campaign, now, customer_id, requested):
    # A reversal after spending cannot free budget already paid or held.
    earnings = {}
    committed = {}
    rows = campaign.rewardentry_set.values("customer_id", "kind").annotate(amount=Sum("points"))
    for row in rows:
        key = row["customer_id"]
        if row["kind"] in (Kind.EARN, Kind.REVERSE):
            earnings[key] = earnings.get(key, 0) + int(row["amount"])
        else:
            committed[key] = committed.get(key, 0) - int(row["amount"])
    for key, amount in holds(campaign, now).values_list("customer_id", "points"):
        committed[key] = committed.get(key, 0) + amount
    earnings[customer_id] = earnings.get(customer_id, 0) + requested
    exposure = sum(max(earnings.get(k, 0), committed.get(k, 0)) for k in earnings.keys() | committed.keys())
    return exposure * campaign.point_value <= campaign.budget


def eligible_value(order, campaign):
    resolution = order.shortage_resolutions.first()
    lines = {line.original_item_id: line for line in resolution.lines.all()} if resolution else {}
    eligible = 0
    for item in order.items.all():
        if (item.purchased_product or str(item.product_id)) in campaign.eligible_products:
            line = lines.get(item.pk)
            if line:
                gross = int(line.final_amount_toman) + int(line.substitute_total_toman)
                share = line.discount_toman * int(line.final_amount_toman) // gross if gross else 0
                eligible += int(line.final_amount_toman) - share
            else:
                eligible += int(item.amount_toman) - item.discount_toman
    return min(eligible, merchandise(order)["net_toman"])


def reconcile_rewards(order):
    """Called under the order lock. Replaying a delivery only appends its delta."""
    delivered = delivery_time(order)
    previous = order.rewardentry_set.filter(kind__in=[Kind.EARN, Kind.REVERSE])
    candidates = Q(pk__in=previous.values("campaign_id"))
    if delivered:
        candidates |= Q(enabled=True, season__starts_at__lte=delivered, season__ends_at__gt=delivered)
    for campaign in RewardCampaign.objects.select_for_update().filter(candidates).order_by("pk"):
        now = timezone.now()
        earned = total(previous.filter(campaign=campaign))
        target = 0
        if (delivered and campaign.season.starts_at <= delivered < campaign.season.ends_at
                and campaign.grantwindow_set.filter(start__lte=delivered).filter(
                    Q(end=None) | Q(end__gt=delivered)).exists()):
            target = eligible_value(order, campaign) // campaign.spend_unit
        delta = target - earned
        if not delta:
            continue
        if delta > 0 and (not campaign.enabled or now >= campaign.expires_at
                          or not funded_points(campaign, now, order.customer_id, delta)):
            continue
        RewardEntry.objects.create(campaign=campaign, customer_id=order.customer_id, order=order,
                                   kind=Kind.EARN if delta > 0 else Kind.REVERSE, points=delta)


@transaction.atomic
def reserve(customer, campaign_id, *, attempt, points, subtotal, other_discount=0):
    campaign = RewardCampaign.objects.select_for_update().get(pk=campaign_id)
    now = timezone.now()
    if (type(points) is not int or points <= 0 or type(subtotal) is not int or other_discount
            or subtotal < campaign.minimum_order or now >= campaign.expires_at
            or points * campaign.point_value * 100 > subtotal * campaign.max_percent):
        raise ValidationError("Invalid redemption quote.", code="invalid_quote")
    existing = RewardHold.objects.filter(attempt=attempt).first()
    if existing:
        if (existing.customer_id == customer.pk and existing.campaign_id == campaign.pk
                and existing.points == points and existing.subtotal == subtotal
                and not existing.released_at and not existing.redeemed_order_id and existing.expires_at > now):
            return existing
        raise ValidationError("Review the updated quote.", code="quote_changed")
    available = balance(campaign, customer)
    if points > available:
        raise ValidationError("Review the updated balance.", code="quote_changed",
                              params={"available": available})
    return RewardHold.objects.create(
        customer=customer, campaign=campaign, attempt=attempt, points=points, subtotal=subtotal,
        expires_at=min(now + timedelta(minutes=15), campaign.expires_at),
    )


@transaction.atomic
def release(customer, attempt):
    return RewardHold.objects.filter(customer=customer, attempt=attempt, released_at=None,
                                     redeemed_order=None).update(released_at=timezone.now())


@transaction.atomic
def redeem(order_id):
    order = OrderModel.objects.select_for_update().get(pk=order_id)
    RewardCampaign.objects.select_for_update().get(rewardhold__attempt=order.checkout_attempt,
                                                   rewardhold__customer=order.customer)
    hold = RewardHold.objects.select_for_update().get(customer=order.customer, attempt=order.checkout_attempt)
    if hold.redeemed_order_id == order.pk:
        return hold
    from orders.models import PriceAllocation

    product_discount = sum(PriceAllocation.objects.filter(
        item__order=order, source="offer",
    ).values_list("discount", flat=True))
    if (hold.released_at or hold.redeemed_order_id or timezone.now() >= hold.expires_at
            or order.payment_status != OrderModel.PaymentStatus.PENDING
            or order.status != OrderModel.Status.AWAITING_PAYMENT
            or order.total_toman != hold.subtotal - hold.discount - product_discount
            or sum(int(i.amount_toman) for i in order.items.all()) != hold.subtotal):
        raise ValidationError("Invalid or expired reservation.")
    RewardEntry.objects.create(campaign=hold.campaign, customer=order.customer, order=order,
                               kind=Kind.REDEEM, points=-hold.points)
    hold.redeemed_order = order
    hold.save(update_fields=["redeemed_order"])
    return hold

"""Signed price breakdown and reservation within the checkout transaction."""
from datetime import timedelta
from uuid import UUID

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from accounts.models import UserModel
from catalog.models import ProductOffer
from loyalty.benefits import cart_benefits
from loyalty.checkout import restore_points
from loyalty.rewards import reserve
from orders.models import OrderModel, PriceAllocation
from orders.services.allocation import balances, record_transition
from orders.services.payment_service import ReceiptDeadline, delivery_cutoff


def price_plan(customer, cart, use_rewards, *, lock=False):
    if not settings.STOREFRONT_OFFERS:
        return None
    ids = [row.line.product_id for row in cart.rows]
    expire_due(ids)
    if lock:
        list(ProductOffer.objects.filter(product_id__in=ids).order_by("pk").select_for_update())
    plan, reward, offers = cart_benefits(customer, cart, use_rewards=use_rewards)
    if not offers:
        return None
    parts = []
    for (sku, _), benefit in sorted(plan.items()):
        offer = offers[sku] if benefit.source == "offer" else None
        parts.append(dict(
            sku=sku, source=benefit.source, quantity=format(benefit.portion.quantity, ".3f"),
            gross=int(benefit.portion.gross_toman), discount=benefit.discount, points=benefit.points,
            offer_id=offer.pk if offer else None, offer_version=offer.version if offer else None,
            percent=str(offer.percent) if offer else "0",
        ))
    discount = sum(p["discount"] for p in parts)
    return dict(parts=parts, reward=reward, discount=discount, payable=int(cart.total_toman) - discount)


def confirm_plan(customer_id, cart, review, use_rewards):
    expected = review.get("with_points" if use_rewards else "standard")
    if expected is None and not settings.STOREFRONT_OFFERS:
        return None, None
    customer = UserModel.objects.get(pk=customer_id)
    plan = price_plan(customer, cart, use_rewards, lock=True)
    if plan != expected or (use_rewards and plan and not plan["reward"]):
        raise ValidationError("شرایط تخفیف تغییر کرده است. مبلغ جدید را بررسی کنید.", code="quote_changed")
    hold = None
    if plan and plan["reward"]:
        quote = plan["reward"]
        hold = reserve(customer, quote["campaign"], attempt=UUID(review["attempt"]),
                       points=quote["points"], subtotal=int(cart.total_toman))
    return plan, hold


def freeze_plan(items, plan):
    by_sku = {item.sku: item for item in items}
    for values in plan["parts"]:
        fields = values.copy()
        item = by_sku[fields.pop("sku")]
        part = PriceAllocation(item=item, unit=item.unit, base_price=item.unit_price_toman,
                               net=fields["gross"] - fields["discount"], **fields)
        part.full_clean(exclude=[] if part.offer_id else ["offer", "offer_version"])
        part.save()
        if part.offer_id:
            record_transition(part, "checkout", "hold", part.quantity)


def settle_holds(order, transition):
    parts = PriceAllocation.objects.filter(item__order=order, source="offer").order_by("offer_id", "pk")
    for part in parts:
        held, _ = balances(part.events)
        if held:
            record_transition(part, "payment", transition, held)


def payment_window(delivery_date, now):
    return min(now + timedelta(minutes=30), delivery_cutoff(delivery_date))


@transaction.atomic
def expire_order(pk):
    order = OrderModel.objects.select_for_update().get(pk=pk)
    if (not order.offer_deadline or timezone.now() < ReceiptDeadline(order)
            or order.payment_status not in (order.PaymentStatus.PENDING, order.PaymentStatus.REJECTED)
            or order.offer_expired):
        return False
    settle_holds(order, "release")
    restore_points(order, 0)
    order.offer_expired = True
    order.save(update_fields=["offer_expired"])
    return True


def expire_due(product_ids=None):
    due = OrderModel.objects.filter(
        offer_expired=False, offer_deadline__lte=timezone.now(),
        payment_status__in=[OrderModel.PaymentStatus.PENDING, OrderModel.PaymentStatus.REJECTED],
    )
    if product_ids is not None:
        due = due.filter(items__product_id__in=product_ids).distinct()
    return sum(expire_order(pk) for pk in due.order_by("pk").values_list("pk", flat=True).iterator())

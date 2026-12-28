from dataclasses import dataclass
from decimal import ROUND_HALF_UP, localcontext

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Sum

from loyalty.checkout import restore_points
from orders.services.allocation import balances, record_transition
from cart.services.cart_amount_service import CalculateLineAmountService
from orders.models import ManualReturnModel, OrderModel, ShortageLineModel, ShortageResolutionModel


@dataclass(frozen=True)
class ShortageSummary:
    resolution: ShortageResolutionModel | None
    paid: int
    returned: int
    return_revision: int

    @property
    def revision(self):
        return self.resolution.pk if self.resolution else 0

    @property
    def due(self):
        return self.paid - int(self.resolution.final_total_toman) if self.resolution else 0

    @property
    def outstanding(self):
        return self.due - self.returned


def GetShortageSummary(order):
    paid = getattr(order, "invoice", None)
    if hasattr(order, "confirmed_return_toman"):
        returned = order.confirmed_return_toman
        return_revision = order.return_revision
        resolution = (
            order.shortage_resolutions.get(pk=order.shortage_revision) if order.shortage_revision else None
        )
    else:
        resolution = order.shortage_resolutions.first()
        returned = order.manual_returns.aggregate(total=Sum("amount_toman"))["total"] or 0
        return_revision = order.manual_returns.values_list("pk", flat=True).first() or 0
    return ShortageSummary(
        resolution=resolution,
        paid=int(paid.total_toman if paid else order.total_toman),
        returned=int(returned),
        return_revision=return_revision,
    )


def _LockPaidOrder(order_id, actor, revision, return_revision):
    if not actor.is_active or not actor.is_staff:
        raise ValidationError("دسترسی ثبت تغییرات سفارش را ندارید.")
    order = OrderModel.objects.select_for_update().get(pk=order_id)
    if order.payment_status != OrderModel.PaymentStatus.PAID:
        raise ValidationError("ثبت کسری و بازپرداخت برای سفارش پرداخت‌شده امکان‌پذیر است.")
    summary = GetShortageSummary(order)
    if (revision, return_revision) != (summary.revision, summary.return_revision):
        raise ValidationError("سفارش به‌روزرسانی شده است. آخرین توافق را بررسی کنید.", code="stale")
    return order, summary


def _BuildLine(item, data, outcome):
    unavailable = data["unavailable_quantity"] or 0
    if not 0 <= unavailable <= item.quantity:
        raise ValidationError(f"کسری «{item.product_name}» باید بین صفر و تعداد سفارش باشد.")
    cancelled = outcome == ShortageResolutionModel.Outcome.CANCELLED
    final_quantity = 0 if cancelled else item.quantity - unavailable
    final_amount = (
        int(item.amount_toman) if final_quantity == item.quantity
        else CalculateLineAmountService(item.unit_price_toman, final_quantity)
    )
    replacement = data["replaced_quantity"] or 0
    name = data["substitute_name"]
    unit = data["substitute_unit"]
    quantity = data["substitute_quantity"] or 0
    total = data["substitute_total_toman"]
    if replacement or name or unit or quantity or total is not None:
        if outcome != ShortageResolutionModel.Outcome.SUBSTITUTED:
            raise ValidationError("برای ثبت کالای جایگزین، گزینهٔ پذیرش کالای جایگزین را انتخاب کنید.")
        if not (0 < replacement <= unavailable and name and unit and quantity > 0 and total is not None):
            raise ValidationError(f"اطلاعات جایگزین «{item.product_name}» را کامل کنید.")
        replaced_value = CalculateLineAmountService(item.unit_price_toman, replacement)
        if not 0 <= total <= min(replaced_value, int(item.amount_toman) - final_amount):
            raise ValidationError(f"بهای جایگزین «{item.product_name}» از ارزش مقدار جایگزین‌شده بیشتر است.")
    return ShortageLineModel(
        original_item=item, unavailable_quantity=unavailable, final_quantity=final_quantity,
        final_amount_toman=final_amount, replaced_quantity=replacement, substitute_name=name, substitute_unit=unit,
        substitute_quantity=quantity, substitute_total_toman=total or 0,
    )


def _retained_benefits(line, revision):
    """Use frozen portions, retaining the largest savings per unit first."""
    left = line.final_quantity
    retained_points = retained_offer = 0
    with localcontext() as context:
        context.prec = 48
        parts = sorted(line.original_item.portions.all(), key=lambda p: (-p.discount / p.quantity, p.pk))
        for part in parts:
            keep = min(left, part.quantity)
            left -= keep
            saving = int((part.discount * keep / part.quantity).to_integral_value(rounding=ROUND_HALF_UP))
            if part.source == "offer":
                _, sold = balances(part.events)
                if keep > sold:
                    raise ValidationError("سهمیه برگشت‌داده‌شده قابل مصرف مجدد در این سفارش نیست.")
                if sold > keep:
                    record_transition(part, f"shortage:{revision}", "reverse", sold - keep)
                retained_offer += saving
            elif part.source == "points":
                retained_points += saving
    line.discount_toman = min(int(line.final_amount_toman), retained_offer + retained_points)
    return min(retained_points, line.discount_toman)


@transaction.atomic
def ResolveShortageAction(order_id, actor, *, revision, return_revision, outcome, phone_agreement, lines):
    order, summary = _LockPaidOrder(order_id, actor, revision, return_revision)
    phone_agreement = phone_agreement.strip()
    if outcome not in ShortageResolutionModel.Outcome.values or not 0 < len(phone_agreement) <= 1000:
        raise ValidationError("انتخاب مشتری و نتیجهٔ تماس تلفنی را ثبت کنید.")
    items = list(order.items.all())
    if set(lines) != {item.pk for item in items}:
        raise ValidationError("اقلام سفارش تغییر کرده‌اند. صفحه را دوباره باز کنید.", code="stale")
    snapshots = [_BuildLine(item, lines[item.pk], outcome) for item in items]
    if not any(line.unavailable_quantity for line in snapshots):
        raise ValidationError("برای دست‌کم یک کالا مقدار کسری وارد کنید.")
    if outcome == ShortageResolutionModel.Outcome.SUBSTITUTED and not any(line.replaced_quantity for line in snapshots):
        raise ValidationError("دست‌کم یک کالای جایگزین ثبت کنید.")
    if outcome == ShortageResolutionModel.Outcome.PARTIAL and not any(line.final_quantity for line in snapshots):
        raise ValidationError("برای سفارش بدون اقلام نهایی، لغو کل سفارش را انتخاب کنید.")
    final_total = retained = 0
    for line in snapshots:
        original = line.original_item
        value = int(line.final_amount_toman) + int(line.substitute_total_toman)
        if order.offer_deadline:
            retained += _retained_benefits(line, revision)
        elif original.amount_toman:
            line.discount_toman = original.discount_toman * value // int(original.amount_toman)
            retained += line.discount_toman
        final_total += value - line.discount_toman
    if final_total > summary.paid:
        raise ValidationError("بهای اقلام نهایی نمی‌تواند از مبلغ پرداخت‌شده بیشتر باشد.")
    if summary.paid - final_total < summary.returned:
        raise ValidationError("بازپرداخت این توافق از مبلغی که قبلاً برگشت داده شده کمتر است.")
    resolution = ShortageResolutionModel.objects.create(
        order=order, outcome=outcome, fulfillment_status=order.status, phone_agreement=phone_agreement,
        final_total_toman=final_total, actor=actor,
    )
    for line in snapshots:
        line.resolution = resolution
    ShortageLineModel.objects.bulk_create(snapshots)
    if order.discount_toman:
        restore_points(order, retained)
    return resolution


@transaction.atomic
def ConfirmManualReturnAction(order_id, actor, *, revision, return_revision, amount_toman):
    order, summary = _LockPaidOrder(order_id, actor, revision, return_revision)
    if not summary.resolution or not 0 < amount_toman <= summary.outstanding:
        raise ValidationError("مبلغ انتقال باید بیشتر از صفر و حداکثر برابر ماندهٔ بازپرداخت باشد.")
    return ManualReturnModel.objects.create(
        order=order, resolution=summary.resolution, amount_toman=amount_toman, actor=actor,
    )

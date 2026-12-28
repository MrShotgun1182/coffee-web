from uuid import UUID

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from cart import repositories as cart_repositories
from cart import services as cart_services
from cart.models import CartLineModel, CartModel
from loyalty.checkout import apply_discount, reserve_quote
from loyalty.rewards import redeem
from orders.services.promotional_checkout import confirm_plan, freeze_plan, payment_window
from orders.models import OrderItemModel, OrderModel
from orders.repositories.checkout_repository import LockCheckoutInputsRepository
from orders.services.checkout_review_service import (
    CartFingerprintService,
    ReadCheckoutReviewService,
    SlotDetailsService,
)
from orders.services.delivery_service import GetDeliveryOptionsService
from orders.services.payment_service import GetBankSettings, PaymentPrerequisiteError


def _cart_changed() -> ValidationError:
    return ValidationError("سبد خرید تغییر کرده است. لطفاً آن را دوباره بررسی کنید.", code="cart_changed")


@transaction.atomic
def SubmitCheckoutAction(customer_id: UUID, token: str, slot_id: UUID, address: str, *,
                         use_rewards=False) -> OrderModel:
    review = ReadCheckoutReviewService(customer_id, token)
    try:
        cart = cart_repositories.LockCartRepository(customer_id)
    except CartModel.DoesNotExist as error:
        raise _cart_changed() from error

    order = OrderModel.objects.filter(customer_id=customer_id, checkout_attempt=review["attempt"]).first()
    if order is not None:
        return order

    address = address.strip()
    if not address or len(address) > 1000:
        raise ValidationError("نشانی معتبر وارد کنید.", code="invalid_address")

    slot_locked = LockCheckoutInputsRepository(cart.pk, slot_id)
    summary = cart_services.EvaluateCartReadinessService(
        cart_repositories.ListCartLinesRepository(customer_id),
        cart_repositories.GetMinimumOrderAmountRepository(),
    )
    if not summary.is_ready or review["cart"] != CartFingerprintService(summary):
        raise _cart_changed()

    options = GetDeliveryOptionsService(timezone.now())
    slot = next((slot for slot in options.slots if slot.pk == slot_id), None)
    if (
        not slot_locked or slot is None or options.date.isoformat() != review["date"]
        or SlotDetailsService(slot) != review["slots"].get(str(slot_id))
    ):
        raise ValidationError(
            "بازهٔ انتخاب‌شده دیگر برای تحویل فردا در دسترس نیست. گزینه‌های فعلی را بررسی کنید.",
            code="delivery_changed",
        )

    plan, hold = confirm_plan(customer_id, summary, review, use_rewards)
    if not plan and use_rewards:
        hold = reserve_quote(customer_id, review, summary)
    discount = plan["discount"] if plan else hold.discount if hold else 0
    promotional = plan and any(p["offer_id"] for p in plan["parts"])
    payable = int(summary.total_toman) - discount
    bank_settings = GetBankSettings()
    payment_error = PaymentPrerequisiteError(payable, bank_settings)
    if payment_error:
        raise ValidationError(payment_error, code="payment_unavailable")

    order = OrderModel.objects.create(
        customer_id=customer_id,
        offer_deadline=payment_window(options.date, timezone.now()) if promotional else None,
        checkout_attempt=review["attempt"],
        delivery_address=address,
        delivery_date=options.date,
        delivery_slot=slot,
        delivery_window_label=slot.label,
        delivery_window_start=slot.start_time,
        delivery_window_end=slot.end_time,
        total_toman=payable,
        discount_toman=discount,
        bank_destination=bank_settings.snapshot(),
    )
    items = []
    for row in summary.rows:
        product = row.line.product
        items.append(OrderItemModel(
            order=order,
            product=product,
            purchased_category=str(product.category_id),
            purchased_product=str(product.pk),
            product_name=product.name,
            sku=product.sku,
            unit=product.unit,
            unit_quantity=product.unit_quantity,
            quantity=row.line.quantity,
            unit_price_toman=product.sale_price_toman,
            amount_toman=row.amount_toman,
        ))
    if plan:
        for item in items:
            item.discount_toman = sum(p["discount"] for p in plan["parts"] if p["sku"] == item.sku)
    else:
        apply_discount(order, items)
    OrderItemModel.objects.bulk_create(items)
    if plan:
        try:
            freeze_plan(items, plan)
        except ValidationError as error:
            raise ValidationError("شرایط تخفیف تغییر کرده است. مبلغ جدید را بررسی کنید.",
                                  code="quote_changed") from error
    if hold:
        redeem(order.pk)
    CartLineModel.objects.filter(cart=cart).delete()
    return order

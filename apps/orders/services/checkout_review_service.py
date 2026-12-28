import hashlib
import json
from uuid import UUID, uuid4

from django.core import signing
from django.core.exceptions import ValidationError

from cart.services import CartSummary
from orders.models import DeliverySlotModel
from orders.services.delivery_service import DeliveryOptions


SALT = "orders.checkout-review"


def CartFingerprintService(cart: CartSummary) -> str:
    lines = sorted(
        (
            str(row.line.pk), str(row.line.product_id), str(row.line.quantity),
            str(row.line.confirmed_unit_price_toman), row.line.product.name,
            row.line.product.sku, row.line.product.unit, str(row.line.product.unit_quantity),
        )
        for row in cart.rows
    )
    return hashlib.sha256(json.dumps(lines).encode()).hexdigest()


def SlotDetailsService(slot: DeliverySlotModel) -> list[str]:
    return [slot.label, slot.start_time.isoformat(), slot.end_time.isoformat()]


def SignCheckoutReviewService(customer_id: UUID, cart: CartSummary, options: DeliveryOptions, *, reward=None, standard=None, with_points=None) -> str:
    return signing.dumps({
        "customer": str(customer_id),
        "reward": reward,
        "standard": standard,
        "with_points": with_points,
        "attempt": str(uuid4()),
        "cart": CartFingerprintService(cart),
        "date": options.date.isoformat(),
        "slots": {str(slot.pk): SlotDetailsService(slot) for slot in options.slots},
    }, salt=SALT, compress=True)


def ReadCheckoutReviewService(customer_id: UUID, token: str) -> dict:
    try:
        review = signing.loads(token, salt=SALT)
    except signing.BadSignature as error:
        raise ValidationError("فرم ثبت سفارش معتبر نیست. دوباره تلاش کنید.", code="invalid_review") from error
    if review["customer"] != str(customer_id):
        raise ValidationError("فرم ثبت سفارش معتبر نیست. دوباره تلاش کنید.", code="invalid_review")
    return review

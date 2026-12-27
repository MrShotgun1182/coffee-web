from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, localcontext

from cart.services.cart_amount_service import CalculateLineAmountService


@dataclass(frozen=True)
class PricePortion:
    quantity: Decimal
    gross_toman: int
    savings_toman: int = 0

    @property
    def payable_toman(self):
        return self.gross_toman - self.savings_toman


def quote_product_discount(product, quantity, *, percent, shared_remaining, personal_remaining=None):
    """Quote one line without reserving quota. Last portion absorbs rounding."""
    with localcontext() as context:
        context.prec = 48
        if not product.accepts_quantity(quantity) or not 1 <= percent <= 99:
            raise ValueError("Invalid sale quantity or promotion rate")
        gross = CalculateLineAmountService(product.sale_price_toman, quantity)
        eligible = min(quantity, shared_remaining)
        if personal_remaining is not None:
            eligible = min(eligible, personal_remaining)
        step = Decimal(product.quantity_step)
        eligible = max(Decimal(0), eligible // step * step)
        promoted = CalculateLineAmountService(product.sale_price_toman, eligible)
        savings = min(promoted, int((Decimal(promoted) * percent / 100).to_integral_value(
            rounding=ROUND_HALF_UP,
        )))
        if not savings:
            return (PricePortion(quantity, gross),)
        first = PricePortion(eligible, promoted, savings)
        if eligible == quantity:
            return (first,)
        return first, PricePortion(quantity - eligible, gross - promoted)

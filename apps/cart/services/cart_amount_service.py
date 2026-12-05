from decimal import ROUND_HALF_UP, Decimal, localcontext


def CalculateLineAmountService(unit_price_toman: Decimal, quantity: Decimal) -> int:
    with localcontext() as context:
        context.prec = 38  # Both model inputs support up to 18 digits.
        return int((unit_price_toman * quantity).to_integral_value(rounding=ROUND_HALF_UP))

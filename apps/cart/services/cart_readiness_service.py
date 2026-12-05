from dataclasses import dataclass

from cart import models as cart_models
from cart.services.cart_amount_service import CalculateLineAmountService


@dataclass(frozen=True)
class CartRow:
    line: cart_models.CartLineModel
    amount_toman: int | None
    product_visible: bool
    product_orderable: bool
    quantity_valid: bool
    price_difference_toman: int

    @property
    def price_changed(self) -> bool:
        return self.price_difference_toman != 0

    @property
    def can_confirm_price(self) -> bool:
        return self.amount_toman is not None and self.price_changed


@dataclass(frozen=True)
class CartSummary:
    rows: list[CartRow]
    total_toman: int
    minimum_order_toman: int
    shortfall_toman: int
    is_ready: bool


def EvaluateCartReadinessService(
    lines: list[cart_models.CartLineModel], minimum_order_toman: int,
) -> CartSummary:
    rows = []
    for line in lines:
        product = line.product
        category = product.category
        visible = category.is_active and (category.parent is None or category.parent.is_active)
        orderable = visible and product.can_order
        quantity_valid = product.accepts_quantity(line.quantity)
        amount = (
            CalculateLineAmountService(product.sale_price_toman, line.quantity)
            if orderable and quantity_valid else None
        )
        rows.append(CartRow(
            line=line,
            amount_toman=amount,
            product_visible=visible,
            product_orderable=orderable,
            quantity_valid=quantity_valid,
            price_difference_toman=int(product.sale_price_toman - line.confirmed_unit_price_toman),
        ))
    total = sum(row.amount_toman for row in rows if row.amount_toman is not None)
    shortfall = max(0, minimum_order_toman - total)
    ready = bool(rows) and shortfall == 0 and all(
        row.amount_toman is not None and not row.price_changed for row in rows
    )
    return CartSummary(rows, total, minimum_order_toman, shortfall, ready)

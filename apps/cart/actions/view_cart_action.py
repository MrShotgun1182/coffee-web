from dataclasses import dataclass
from uuid import UUID

from cart import models as cart_models
from cart import repositories as cart_repositories
from cart import services as cart_services


@dataclass(frozen=True)
class CartRow:
    line: cart_models.CartLineModel
    amount_toman: int
    product_visible: bool


@dataclass(frozen=True)
class CartSummary:
    rows: list[CartRow]
    total_toman: int


def ViewCartAction(customer_id: UUID) -> CartSummary:
    rows = []
    for line in cart_repositories.ListCartLinesRepository(customer_id):
        category = line.product.category
        visible = category.is_active and (category.parent is None or category.parent.is_active)
        rows.append(CartRow(
            line=line,
            amount_toman=cart_services.CalculateLineAmountService(line.product.sale_price_toman, line.quantity),
            product_visible=visible,
        ))
    return CartSummary(rows, sum(row.amount_toman for row in rows))

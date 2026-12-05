from uuid import UUID

from cart import repositories as cart_repositories
from cart import services as cart_services


def ViewCartAction(customer_id: UUID) -> cart_services.CartSummary:
    return cart_services.EvaluateCartReadinessService(
        cart_repositories.ListCartLinesRepository(customer_id),
        cart_repositories.GetMinimumOrderAmountRepository(),
    )

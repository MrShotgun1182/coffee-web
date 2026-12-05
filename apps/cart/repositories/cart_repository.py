from uuid import UUID

from cart import models as cart_models


def LockCartRepository(customer_id: UUID, *, create: bool = False) -> cart_models.CartModel:
    """Lock the owned cart in an atomic transaction. Missing carts raise DoesNotExist."""
    carts = cart_models.CartModel.objects.select_for_update()
    if create:
        cart, _ = carts.get_or_create(customer_id=customer_id)
        return cart
    return carts.get(customer_id=customer_id)


def ListCartLinesRepository(customer_id: UUID) -> list[cart_models.CartLineModel]:
    return list(
        cart_models.CartLineModel.objects.filter(cart__customer_id=customer_id)
        .select_related("product__category__parent")
    )


def GetLineForProductRepository(cart_id: UUID, product_id: UUID) -> cart_models.CartLineModel | None:
    return cart_models.CartLineModel.objects.filter(cart_id=cart_id, product_id=product_id).first()


def GetCartLineRepository(cart_id: UUID, line_id: UUID) -> cart_models.CartLineModel:
    """Find a line in this cart or raise DoesNotExist."""
    return cart_models.CartLineModel.objects.get(cart_id=cart_id, pk=line_id)


def SaveCartLineRepository(line: cart_models.CartLineModel) -> None:
    line.save()


def RemoveCartLineRepository(line: cart_models.CartLineModel) -> None:
    line.delete()


def GetMinimumOrderAmountRepository() -> int:
    amount = cart_models.CartSettingsModel.objects.filter(pk=1).values_list("minimum_order_amount", flat=True).first()
    return amount if amount is not None else 0

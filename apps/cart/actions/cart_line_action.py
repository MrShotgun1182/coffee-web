from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal
from uuid import UUID

from django.core.exceptions import ValidationError
from django.db import transaction

from cart import models as cart_models
from cart import repositories as cart_repositories
from cart import services as cart_services
from catalog import models as catalog_models
from catalog import repositories as catalog_repositories


def _get_orderable_product(product_id: UUID, *, for_update: bool = False) -> catalog_models.ProductModel:
    product = catalog_repositories.GetOrderableProductRepository(product_id, for_update=for_update)
    if product is None:
        raise ValidationError("این محصول در دسترس نیست.", code="product_unavailable")
    return product


@transaction.atomic
def AddCartLineAction(customer_id: UUID, product_id: UUID, quantity: Decimal | None) -> None:
    """A missing quantity requests one whole unit under the cart lock."""
    if quantity is not None and (not quantity.is_finite() or quantity <= 0):
        raise ValidationError("مقدار باید بیشتر از صفر باشد.", code="invalid_cart_quantity")
    cart = cart_repositories.LockCartRepository(customer_id, create=True)
    product = _get_orderable_product(product_id)
    line = cart_repositories.GetLineForProductRepository(cart.pk, product.pk)
    if quantity is None:
        quantity = product.storefront_minimum if line is None else Decimal(1)
    if line is None:
        line = cart_models.CartLineModel(
            cart=cart, product=product, quantity=quantity, confirmed_unit_price_toman=product.sale_price_toman,
        )
    else:
        # Move legacy fractional lines to the next whole count on a whole-unit add.
        if quantity == quantity.to_integral_value():
            line.quantity = line.quantity.to_integral_value(rounding=ROUND_FLOOR)
        line.quantity += quantity
    cart_services.ValidateCartQuantityService(product, line.quantity)
    cart_repositories.SaveCartLineRepository(line)


@transaction.atomic
def DecreaseCartLineAction(customer_id: UUID, product_id: UUID) -> None:
    try:
        cart = cart_repositories.LockCartRepository(customer_id)
    except cart_models.CartModel.DoesNotExist:
        return
    line = cart_repositories.GetLineForProductRepository(cart.pk, product_id)
    if line is None:
        return
    product = _get_orderable_product(product_id)
    if line.quantity <= product.storefront_minimum:
        cart_repositories.RemoveCartLineRepository(line)
        return
    line.quantity = line.quantity.to_integral_value(rounding=ROUND_CEILING) - 1
    cart_services.ValidateCartQuantityService(product, line.quantity)
    cart_repositories.SaveCartLineRepository(line)


@transaction.atomic
def UpdateCartLineAction(customer_id: UUID, line_id: UUID, quantity: Decimal) -> None:
    cart = cart_repositories.LockCartRepository(customer_id)
    line = cart_repositories.GetCartLineRepository(cart.pk, line_id)
    product = _get_orderable_product(line.product_id)
    cart_services.ValidateCartQuantityService(product, quantity)
    line.quantity = quantity
    cart_repositories.SaveCartLineRepository(line)


@transaction.atomic
def RemoveCartLineAction(customer_id: UUID, line_id: UUID) -> None:
    cart = cart_repositories.LockCartRepository(customer_id)
    line = cart_repositories.GetCartLineRepository(cart.pk, line_id)
    cart_repositories.RemoveCartLineRepository(line)


@transaction.atomic
def ConfirmCartLinePriceAction(customer_id: UUID, line_id: UUID, shown_price_toman: Decimal) -> None:
    cart = cart_repositories.LockCartRepository(customer_id)
    line = cart_repositories.GetCartLineRepository(cart.pk, line_id)
    product = _get_orderable_product(line.product_id, for_update=True)
    cart_services.ValidateCartQuantityService(product, line.quantity)
    if shown_price_toman != product.sale_price_toman:
        raise ValidationError("قیمت دوباره تغییر کرده است. قیمت جدید را بررسی کنید.", code="stale_cart_price")
    if line.confirmed_unit_price_toman != shown_price_toman:
        line.confirmed_unit_price_toman = product.sale_price_toman
        cart_repositories.SaveCartLineRepository(line)
